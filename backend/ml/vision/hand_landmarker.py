"""MediaPipe Tasks Hand Landmarker lifecycle and per-stream inference.

One stateful detector belongs to one camera/WebSocket stream.  MediaPipe VIDEO
mode keeps temporal state, so sharing it between unrelated streams would mix
tracking history.  Native creation, inference and disposal all happen on the
single bounded vision worker thread.
"""

import importlib.util
import os
from dataclasses import dataclass
from time import monotonic, perf_counter

from . import hand_asset
from .hand_selector import HandSelector
from .landmark_schema import SCHEMA_VERSION, extract_detections, serialize_hand
from .landmark_smoothing import FingertipSmoother, smooth_hands
from .tracking_state import TrackingState, TrackingStatus

os.environ.setdefault("GLOG_minloglevel", "2")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

DEFAULT_MAX_HANDS = 1
MAX_SUPPORTED_HANDS = 2
DEFAULT_CONFIDENCE = 0.5
STREAM_GAP_SECONDS = 2.0
PREFERENCES = ("LEFT", "RIGHT", "AUTO")
SMOOTHING = ("OFF", "LOW", "MEDIUM", "HIGH")
verified_model_path = None


class HandTrackingError(RuntimeError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def runtime_available():
    """Cheap package probe; never initializes MediaPipe or reads the model."""
    try:
        return importlib.util.find_spec("mediapipe") is not None
    except (ImportError, ValueError):
        return False


def model_status():
    return hand_asset.metadata()


def capabilities():
    package = runtime_available()
    model = model_status()
    return {
        "hand_tracking_supported": package,
        "mediapipe_available": package,
        "model_present": model["present"],
        "model_verified": model["verified"],
        "runtime_verified": package and model["verified"] and _inference_verified(),
        "max_hands": MAX_SUPPORTED_HANDS,
        "preferred_hands": list(PREFERENCES),
        "smoothing_levels": list(SMOOTHING),
        "landmark_schema_version": SCHEMA_VERSION,
        "landmark_count": 21,
        "inference_verified": model["verified"] and _inference_verified(),
    }


def _inference_verified():
    return verified_model_path == hand_asset.model_path()


@dataclass(frozen=True)
class DetectorOptions:
    max_hands: int
    detection_confidence: float
    presence_confidence: float
    tracking_confidence: float

    @classmethod
    def from_config(cls, config):
        return cls(
            max_hands=int(config.max_hands),
            detection_confidence=float(config.hand_detection_confidence),
            presence_confidence=float(config.hand_presence_confidence),
            tracking_confidence=float(config.hand_tracking_confidence),
        )


def _imports():
    try:
        import cv2
        import mediapipe as mp
        import numpy as np
    except (ImportError, OSError) as error:
        raise HandTrackingError("mediapipe_unavailable") from error
    return cv2, mp, np


def prepare_rgb(frame):
    """Convert a decoded BGR frame to contiguous RGB for MediaPipe."""
    cv2, _, np = _imports()
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    return np.ascontiguousarray(rgb, dtype=np.uint8)


def create_detector(options):
    """Create a CPU Hand Landmarker, validating the local model first."""
    try:
        model_bytes = hand_asset.verified_model()
    except ValueError as error:
        raise HandTrackingError(str(error)) from error
    _, mp, _ = _imports()
    vision = mp.tasks.vision
    try:
        return vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(
                    model_asset_buffer=model_bytes,
                    delegate=mp.tasks.BaseOptions.Delegate.CPU,
                ),
                running_mode=vision.RunningMode.VIDEO,
                num_hands=options.max_hands,
                min_hand_detection_confidence=options.detection_confidence,
                min_hand_presence_confidence=options.presence_confidence,
                min_tracking_confidence=options.tracking_confidence,
            )
        )
    except HandTrackingError:
        raise
    except Exception as error:
        raise HandTrackingError("initialization_failed") from error


class HandStream:
    """Independent tracking context for one camera stream."""

    def __init__(self, stream_id, gap_seconds=STREAM_GAP_SECONDS, lost_seconds=0.75):
        self.stream_id = stream_id
        self.selector = HandSelector()
        self.smoother = FingertipSmoother("MEDIUM")
        self.state = TrackingState(lost_seconds)
        self.gap_seconds = gap_seconds
        self.detector = None
        self.options = None
        self.smoothing_level = "MEDIUM"
        self.preferred_hand = "RIGHT"
        self.last_timestamp_ms = -1
        self.active_id = None
        self.failure = None
        self.retry_after = 0.0
        self.initialization_ms = None
        self.frame_shape = None
        self.last_frame_at = None
        self._closed = False

    def _dispose(self):
        detector, self.detector = self.detector, None
        self.options = None
        self.last_timestamp_ms = -1
        if detector is not None:
            try:
                detector.close()
            except Exception:
                pass

    def reset(self):
        self._dispose()
        self.selector.reset()
        self.smoother.reset()
        self.state.reset()
        self.active_id = None
        self.failure = None
        self.retry_after = 0.0
        self.initialization_ms = None

    def close(self):
        self._closed = True
        self._dispose()
        self.selector.reset()
        self.smoother.reset()

    def _ensure_detector(self, options):
        if self.detector is not None and self.options == options:
            return
        self._dispose()
        started = perf_counter()
        self.detector = create_detector(options)
        self.options = options
        self.initialization_ms = round((perf_counter() - started) * 1000, 3)
        self.state.status = TrackingStatus.INITIALIZING

    def _update_settings(self, config):
        level = getattr(config, "smoothing_level", "MEDIUM")
        preference = getattr(config, "preferred_hand", "RIGHT")
        if level != self.smoothing_level:
            self.smoothing_level = level
            self.smoother = FingertipSmoother(level)
        if preference != self.preferred_hand:
            self.preferred_hand = preference
            self.selector.reset()
            self.smoother.reset()
            self.active_id = None

    def prepare(self, config):
        self.frame_shape = None
        self.last_frame_at = None
        try:
            self._ensure_detector(DetectorOptions.from_config(config))
        except HandTrackingError as error:
            self._inference_failed(error.code, monotonic())

    def process(self, frame, config):
        """Run inference on an unmirrored BGR frame and return metadata."""
        global verified_model_path
        if self._closed:
            raise HandTrackingError("stream_closed")
        options = DetectorOptions.from_config(config)
        now = monotonic()
        shape = getattr(frame, "shape", None)
        if self.last_frame_at is not None and (
            shape != self.frame_shape
            or now - self.last_frame_at >= self.gap_seconds
            or self.options is not None and self.options != options
        ):
            self.reset()
        self.frame_shape = shape
        self.last_frame_at = now
        self._update_settings(config)
        if self.failure and now < self.retry_after:
            return self._error_payload(self.failure)
        try:
            self._ensure_detector(options)
            rgb = prepare_rgb(frame)
            timestamp_ms = max(int(now * 1000), self.last_timestamp_ms + 1)
            self.last_timestamp_ms = timestamp_ms
            started = perf_counter()
            result = self.detector.detect_for_video(
                _image(rgb), timestamp_ms
            )
            inference_ms = round((perf_counter() - started) * 1000, 3)
            verified_model_path = hand_asset.model_path()
        except HandTrackingError as error:
            self._inference_failed(error.code, now)
            return self._error_payload(error.code)
        except ValueError as error:
            if str(error) in {"model_missing", "model_invalid"}:
                self._inference_failed(str(error), now)
                return self._error_payload(str(error))
            self._inference_failed("inference_failed", now)
            return self._error_payload("inference_failed")
        except Exception:
            self._inference_failed("inference_failed", now)
            return self._error_payload("inference_failed")

        self.failure = None
        detections = extract_detections(result)
        hands = self.selector.assign(detections, now)
        active, preferred_available = self.selector.active(
            hands, self.preferred_hand, self.active_id
        )
        self.active_id = active["tracking_id"] if active else None
        if hands:
            smoothed = smooth_hands(hands, self.smoother, now)
        else:
            smoothed = {}
            self.smoother.reset()
        status = self.state.observe(hands, active)
        return self._payload(
            status,
            hands,
            smoothed,
            active,
            preferred_available,
            inference_ms,
        )

    def _inference_failed(self, code, now):
        self.failure = code
        self.retry_after = now + 2.0
        self.state.fail(code)
        self._dispose()
        self.selector.reset()
        self.smoother.reset()
        self.active_id = None

    def _base_payload(self, status):
        return {
            "schema_version": SCHEMA_VERSION,
            "status": status.value,
            "hands_detected": 0,
            "hands": [],
            "active_hand_id": None,
            "preferred_hand": self.preferred_hand,
            "preferred_hand_available": False,
            "error": None,
            "timestamp_ms": max(0, self.last_timestamp_ms),
            "initialization_ms": self.initialization_ms,
        }

    def _error_payload(self, code):
        payload = self._base_payload(TrackingStatus.ERROR)
        payload["error"] = code
        return payload

    def _payload(
        self,
        status,
        hands,
        smoothed,
        active,
        preferred_available,
        inference_ms,
    ):
        payload = self._base_payload(status)
        payload.update(
            {
                "hands_detected": len(hands),
                "hands": [
                    serialize_hand(hand, smoothed.get(hand["tracking_id"]))
                    for hand in hands
                ],
                "active_hand_id": active["tracking_id"] if active else None,
                "preferred_hand_available": bool(preferred_available),
                "inference_ms": inference_ms,
                "timestamp_ms": self.last_timestamp_ms,
            }
        )
        return payload


_image = None


def _make_image(rgb):
    _, mp, _ = _imports()
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)


# Wrapped so tests can patch image creation without importing MediaPipe first.
def _image_factory(rgb):
    return _make_image(rgb)


_image = _image_factory
