from pathlib import Path
from types import SimpleNamespace

import pytest

from ml.vision import hand_asset, hand_landmarker
from ml.vision.hand_selector import HandSelector
from ml.vision.landmark_schema import (
    CONNECTIONS,
    FINGERTIPS,
    LANDMARKS,
    extract_detections,
    serialize_hand,
)
from ml.vision.landmark_smoothing import FingertipSmoother, smooth_hands
from ml.vision.tracking_state import TrackingState, TrackingStatus

FIXTURES = Path(__file__).parent / "fixtures"


def point(x=0.5, y=0.5, z=-0.1):
    return SimpleNamespace(x=x, y=y, z=z)


def landmarks(offset=0.0):
    values = [point(0.4 + offset, 0.7) for _ in range(21)]
    values[4] = point(0.3 + offset, 0.5)
    values[8] = point(0.5 + offset, 0.3)
    return values


def result(hands=1, label="Right", score=0.95, offset=0.0):
    return SimpleNamespace(
        hand_landmarks=[landmarks(offset + index * 0.1) for index in range(hands)],
        handedness=[
            [SimpleNamespace(category_name=label, score=score)] for _ in range(hands)
        ],
        hand_world_landmarks=[
            [point(0.0, 0.0, 0.0) for _ in range(21)] for _ in range(hands)
        ],
    )


def detection(label="RIGHT", score=0.95, x=0.5, y=0.3):
    points = landmarks()
    points[8] = point(x, y)
    return {
        "handedness": label,
        "handedness_score": score,
        "landmarks": [
            {"index": index, "x": item.x, "y": item.y, "z": item.z}
            for index, item in enumerate(points)
        ],
        "world_landmarks": None,
    }


def test_documented_landmark_topology_and_fingertips():
    assert len(LANDMARKS) == len(FINGERTIPS) + 16
    assert LANDMARKS[0] == (0, "wrist")
    assert LANDMARKS[4] == (4, "thumb_tip")
    assert LANDMARKS[8] == (8, "index_tip")
    assert len(CONNECTIONS) == 21
    assert all(0 <= a < 21 and 0 <= b < 21 for a, b in CONNECTIONS)


def test_extract_detections_preserves_coordinates_and_fingertips():
    detections = extract_detections(result())
    assert len(detections) == 1
    hand = serialize_hand({**detections[0], "tracking_id": 7})
    assert hand["tracking_id"] == 7 and hand["handedness"] == "RIGHT"
    assert hand["handedness_score"] == 0.95
    assert len(hand["landmarks"]) == 21
    assert hand["index_tip"]["raw_x"] == 0.5
    assert hand["index_tip"]["smoothed_x"] == 0.5
    assert hand["thumb_tip"]["raw_x"] == 0.3
    assert hand["landmarks"][8]["z"] == -0.1


def test_extract_rejects_malformed_and_non_finite_values():
    malformed = result()
    malformed.hand_landmarks[0] = malformed.hand_landmarks[0][:20]
    assert extract_detections(malformed) == []
    infinite = result()
    infinite.hand_landmarks[0][8] = point(float("inf"), 0.3)
    assert extract_detections(infinite) == []
    unknown = result(label="Both")
    detection = extract_detections(unknown)[0]
    assert detection["handedness"] == "UNKNOWN"
    assert detection["handedness_score"] == 0.0


def test_smoothing_is_time_aware_and_reset_on_loss():
    smoother = FingertipSmoother("LOW")
    first = landmarks()
    smoothed = smoother.update_hand(1, [
        {"index": index, "x": item.x, "y": item.y, "z": item.z}
        for index, item in enumerate(first)
    ], 0.0)
    assert smoothed[8]["x"] == pytest.approx(0.5)
    moved = [
        {"index": index, "x": item.x + 0.2, "y": item.y, "z": item.z}
        for index, item in enumerate(first)
    ]
    smoothed = smoother.update_hand(1, moved, 0.05)
    assert 0.5 < smoothed[8]["x"] < 0.7
    smoother.keep([])
    assert smoother.states == {}
    off = FingertipSmoother("OFF")
    assert off.update_hand(1, moved, 0.0)[8]["x"] == pytest.approx(0.7)
    with pytest.raises(ValueError, match="invalid_smoothing_level"):
        FingertipSmoother("EXTREME")


def test_smooth_hands_keeps_hands_independent():
    smoother = FingertipSmoother("MEDIUM")
    hands = [
        {**detection("RIGHT", x=0.3), "tracking_id": 1},
        {**detection("LEFT", x=0.7), "tracking_id": 2},
    ]
    values = smooth_hands(hands, smoother, 1.0)
    assert set(values) == {1, 2}
    assert values[1][8]["x"] != values[2][8]["x"]


def test_selector_continuity_preference_and_expiry():
    selector = HandSelector()
    first = selector.assign([detection("RIGHT", x=0.4)], 10.0)
    second = selector.assign([detection("RIGHT", x=0.41)], 10.1)
    assert first[0]["tracking_id"] == second[0]["tracking_id"]
    active, available = selector.active(second, "RIGHT", None)
    assert active["tracking_id"] == second[0]["tracking_id"] and available
    active, available = selector.active(second, "LEFT", None)
    assert active is None and not available
    swapped = selector.assign([detection("LEFT", x=0.8)], 10.2)
    active, available = selector.active(swapped, "LEFT", None)
    assert active["tracking_id"] == swapped[0]["tracking_id"] and available
    expired = selector.assign([detection("RIGHT", x=0.9)], 12.0)
    assert expired[0]["tracking_id"] not in {
        first[0]["tracking_id"], swapped[0]["tracking_id"]
    }


def test_tracking_state_never_emits_stale_tracking():
    state = TrackingState()
    assert state.status == TrackingStatus.SEARCHING
    assert state.observe([], None) == TrackingStatus.SEARCHING
    assert state.observe([detection()], None) == TrackingStatus.TRACKING
    assert state.observe([], None) == TrackingStatus.LOST
    assert state.observe([detection()], None) == TrackingStatus.TRACKING
    assert state.fail("inference_failed") == TrackingStatus.ERROR
    assert state.error == "inference_failed"


def test_model_metadata_and_verification_are_pinned(monkeypatch, tmp_path):
    missing = hand_asset.metadata(tmp_path / "absent.task")
    assert missing["present"] is False and missing["verified"] is False
    model = tmp_path / "hand.task"
    model.write_bytes(b"synthetic-model")
    monkeypatch.setattr(hand_asset, "MODEL_SIZE", len(b"synthetic-model"))
    monkeypatch.setattr(
        hand_asset, "MODEL_SHA256", hand_asset.sha256(b"synthetic-model").hexdigest()
    )
    assert hand_asset.metadata(model)["verified"] is True
    assert hand_asset.verified_model(model) == b"synthetic-model"
    model.write_bytes(b"tampered")
    with pytest.raises(ValueError, match="model_invalid"):
        hand_asset.verified_model(model)
    with pytest.raises(ValueError, match="model_missing"):
        hand_asset.verified_model(tmp_path / "missing.task")


def test_capabilities_do_not_initialize_mediapipe(monkeypatch):
    monkeypatch.setattr(hand_landmarker, "runtime_available", lambda: True)
    monkeypatch.setattr(
        hand_landmarker,
        "model_status",
        lambda: {"present": True, "verified": True},
    )
    monkeypatch.setattr(hand_landmarker, "_inference_verified", lambda: False)
    values = hand_landmarker.capabilities()
    assert values["hand_tracking_supported"] is True
    assert values["model_verified"] is True
    assert values["runtime_verified"] is False
    assert values["landmark_count"] == 21


class FakeDetector:
    def __init__(self, results):
        self.results = list(results)
        self.timestamps = []
        self.closed = False

    def detect_for_video(self, image, timestamp_ms):
        self.timestamps.append(timestamp_ms)
        return self.results.pop(0)

    def close(self):
        self.closed = True


def test_hand_stream_tracks_loss_reacquisition_and_disposal(monkeypatch):
    frames = [
        result(),
        result(offset=0.01),
        SimpleNamespace(hand_landmarks=[], handedness=[], hand_world_landmarks=[]),
        result(),
    ]
    detector = FakeDetector(frames)
    monkeypatch.setattr(hand_landmarker, "create_detector", lambda options: detector)
    monkeypatch.setattr(hand_landmarker, "prepare_rgb", lambda frame: frame)
    monkeypatch.setattr(hand_landmarker, "_image", lambda rgb: rgb)
    stream = hand_landmarker.HandStream("test")
    config = SimpleNamespace(
        max_hands=1,
        hand_detection_confidence=0.5,
        hand_presence_confidence=0.5,
        hand_tracking_confidence=0.5,
        smoothing_level="OFF",
        preferred_hand="RIGHT",
    )
    first = stream.process(object(), config)
    second = stream.process(object(), config)
    lost = stream.process(object(), config)
    regained = stream.process(object(), config)
    assert first["status"] == "tracking" and first["hands_detected"] == 1
    assert second["active_hand_id"] == first["active_hand_id"]
    assert lost["status"] == "lost" and lost["hands"] == []
    assert regained["status"] == "tracking"
    assert detector.timestamps == sorted(set(detector.timestamps))
    stream.close()
    assert detector.closed is True


def test_hand_stream_reports_missing_model_without_leaking(monkeypatch):
    def missing(options):
        raise hand_landmarker.HandTrackingError("model_missing")

    monkeypatch.setattr(hand_landmarker, "create_detector", missing)
    stream = hand_landmarker.HandStream("test")
    config = SimpleNamespace(
        max_hands=1,
        hand_detection_confidence=0.5,
        hand_presence_confidence=0.5,
        hand_tracking_confidence=0.5,
        smoothing_level="MEDIUM",
        preferred_hand="RIGHT",
    )
    payload = stream.process(object(), config)
    assert payload["status"] == "error" and payload["error"] == "model_missing"
    assert payload["hands"] == []
    stream.close()


def test_real_mediapipe_inference_if_model_and_fixture_are_available():
    model = hand_asset.model_path()
    if not model.is_file():
        pytest.skip("pinned model is not available")
    import cv2
    import numpy as np

    for label in ("LEFT", "RIGHT"):
        frame = cv2.imread(str(FIXTURES / f"{label.lower()}_hands.jpg"))
        assert frame is not None
        frame = cv2.resize(frame, (640, 480) if label == "RIGHT" else (320, 240))
        blank = np.zeros_like(frame)
        config = SimpleNamespace(
            max_hands=2,
            hand_detection_confidence=0.5,
            hand_presence_confidence=0.5,
            hand_tracking_confidence=0.5,
            smoothing_level="MEDIUM",
            preferred_hand=label,
        )
        stream = hand_landmarker.HandStream(label)
        try:
            first = stream.process(blank, config)
            observed = stream.process(frame, config)
            repeat = stream.process(frame, config)
            empty = stream.process(blank, config)
        finally:
            stream.close()
        assert first["status"] == "searching" and first["hands"] == []
        assert observed["status"] == "tracking"
        assert observed["preferred_hand_available"]
        assert observed["hands_detected"] >= 1
        assert all(len(hand["landmarks"]) == 21 for hand in observed["hands"])
        assert all(
            [point["index"] for point in hand["landmarks"]] == list(range(21))
            for hand in observed["hands"]
        )
        assert observed["inference_ms"] > 0
        assert first["timestamp_ms"] < observed["timestamp_ms"] < repeat["timestamp_ms"]
        assert empty["status"] == "lost" and empty["hands"] == []
