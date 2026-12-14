from dataclasses import dataclass
from enum import StrEnum
from functools import cache
from io import BytesIO
from time import perf_counter

MAX_BYTES = 512 * 1024
MAX_WIDTH = 1280
MAX_HEIGHT = 720
RATES = (5, 10, 15)
RESOLUTIONS = ((320, 240), (640, 480), (1280, 720))
PROTOCOL_VERSION = 1


class Mode(StrEnum):
    ORIGINAL = "ORIGINAL"
    GRAYSCALE = "GRAYSCALE"
    GAUSSIAN_BLUR = "GAUSSIAN_BLUR"
    BINARY_THRESHOLD = "BINARY_THRESHOLD"
    EDGE_DETECTION = "EDGE_DETECTION"
    ADAPTIVE_THRESHOLD = "ADAPTIVE_THRESHOLD"


class HandChoice(StrEnum):
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    AUTO = "AUTO"


class SmoothingLevel(StrEnum):
    OFF = "OFF"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class FrameError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class ProcessingConfig:
    mode: Mode = Mode.ORIGINAL
    fps: int = 10
    threshold: int = 127
    blur_kernel: int = 5
    canny_low: int = 75
    canny_high: int = 150
    adaptive_block: int = 11
    hand_tracking_enabled: bool = False
    preferred_hand: HandChoice = HandChoice.RIGHT
    max_hands: int = 1
    smoothing_level: SmoothingLevel = SmoothingLevel.MEDIUM
    hand_detection_confidence: float = 0.5
    hand_presence_confidence: float = 0.5
    hand_tracking_confidence: float = 0.5

    @classmethod
    def from_message(cls, message):
        allowed = set(cls.__dataclass_fields__)
        if set(message) - allowed - {"type"}:
            raise FrameError("invalid_configuration")
        try:
            values = {key: message[key] for key in allowed & message.keys()}
            if "mode" in values:
                values["mode"] = Mode(values["mode"])
            if "preferred_hand" in values:
                values["preferred_hand"] = HandChoice(values["preferred_hand"])
            if "smoothing_level" in values:
                values["smoothing_level"] = SmoothingLevel(values["smoothing_level"])
            config = cls(**values)
        except (ValueError, TypeError) as error:
            raise FrameError("invalid_configuration") from error
        integers = ("fps", "threshold", "blur_kernel", "canny_low", "canny_high", "adaptive_block", "max_hands")
        if (
            any(type(getattr(config, key)) is not int for key in integers)
            or type(config.hand_tracking_enabled) is not bool
            or config.fps not in RATES
            or not 0 <= config.threshold <= 255
            or config.blur_kernel not in (3, 5, 7, 9)
            or not 0 <= config.canny_low < config.canny_high <= 255
            or config.adaptive_block not in range(3, 32, 2)
            or config.max_hands not in (1, 2)
            or any(
                type(getattr(config, key)) not in (int, float)
                for key in (
                    "hand_detection_confidence",
                    "hand_presence_confidence",
                    "hand_tracking_confidence",
                )
            )
            or not all(
                0.0 <= getattr(config, key) <= 1.0
                for key in (
                    "hand_detection_confidence",
                    "hand_presence_confidence",
                    "hand_tracking_confidence",
                )
            )
        ):
            raise FrameError("invalid_configuration")
        return config


@dataclass(frozen=True)
class FrameResult:
    jpeg: bytes
    width: int
    height: int
    decode_ms: float
    transform_ms: float
    encode_ms: float
    inference_ms: float = 0.0
    hand_tracking: dict | None = None
    tracking_ms: float = 0.0

    @property
    def processing_ms(self):
        return self.decode_ms + self.transform_ms + self.encode_ms + self.tracking_ms


@cache
def runtime():
    import cv2
    import numpy as np
    from PIL import Image

    cv2.setNumThreads(1)
    cv2.ocl.setUseOpenCL(False)
    return cv2, np, Image


def available():
    try:
        runtime()
    except (ImportError, OSError):
        return False
    return True


def decode_jpeg(data):
    if not data:
        raise FrameError("empty_frame")
    if len(data) > MAX_BYTES:
        raise FrameError("frame_too_large")
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        raise FrameError("invalid_jpeg")

    cv2, np, image = runtime()
    try:
        with image.open(BytesIO(data), formats=["JPEG"]) as header:
            width, height = header.size
            if not 1 <= width <= MAX_WIDTH or not 1 <= height <= MAX_HEIGHT:
                raise FrameError("invalid_dimensions")
            header.verify()
    except image.DecompressionBombError as error:
        raise FrameError("invalid_dimensions") from error
    except (OSError, SyntaxError) as error:
        raise FrameError("invalid_jpeg") from error
    try:
        frame = cv2.imdecode(
            np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION
        )
    except cv2.error as error:
        raise FrameError("invalid_jpeg") from error
    if frame is None or frame.shape[:2] != (height, width):
        raise FrameError("invalid_jpeg")
    return frame


def transform(frame, config):
    cv2, _, _ = runtime()
    mode = config.mode
    if mode == Mode.ORIGINAL:
        return frame
    if mode == Mode.GAUSSIAN_BLUR:
        return cv2.GaussianBlur(frame, (config.blur_kernel, config.blur_kernel), 0)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if mode == Mode.GRAYSCALE:
        return gray
    if mode == Mode.BINARY_THRESHOLD:
        return cv2.threshold(gray, config.threshold, 255, cv2.THRESH_BINARY)[1]
    if mode == Mode.EDGE_DETECTION:
        return cv2.Canny(gray, config.canny_low, config.canny_high)
    if mode == Mode.ADAPTIVE_THRESHOLD:
        return cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, config.adaptive_block, 2
        )
    raise FrameError("invalid_configuration")


def encode_jpeg(frame):
    cv2, _, _ = runtime()
    ok, jpeg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 78])
    if not ok or jpeg.nbytes > MAX_BYTES:
        raise FrameError("output_unavailable")
    return jpeg.tobytes()


def process_frame(data, config, stream_id=None):
    start = perf_counter()
    frame = decode_jpeg(data)
    decoded = perf_counter()
    hand_tracking = None
    inference_ms = 0.0
    if config.hand_tracking_enabled:
        from .hand_landmarker import HandStream

        ephemeral = stream_id is None
        stream = HandStream("direct") if ephemeral else get_stream(stream_id)
        try:
            hand_tracking = stream.process(frame, config)
            inference_ms = hand_tracking.get("inference_ms") or 0.0
        finally:
            if ephemeral:
                stream.close()
    elif stream_id in streams:
        release_stream(stream_id)
    inferred = perf_counter()
    output = transform(frame, config)
    transformed = perf_counter()
    jpeg = encode_jpeg(output)
    encoded = perf_counter()
    height, width = output.shape[:2]
    return FrameResult(
        jpeg,
        width,
        height,
        (decoded - start) * 1000,
        (transformed - inferred) * 1000,
        (encoded - transformed) * 1000,
        inference_ms,
        hand_tracking,
        (inferred - decoded) * 1000 if config.hand_tracking_enabled else 0.0,
    )


streams = {}


def get_stream(stream_id):
    """Return (creating if necessary) the tracker owned by one WebSocket."""
    from django.conf import settings

    from .hand_landmarker import HandStream

    stream = streams.get(stream_id)
    if stream is None:
        stream = HandStream(
            stream_id, settings.HAND_TRACKING_RESET_GAP_SECONDS,
            settings.HAND_TRACKING_LOST_SECONDS,
        )
        streams[stream_id] = stream
    return stream


def prepare_stream(stream_id, config):
    """Warm native initialization outside the ordinary frame timeout."""
    stream = get_stream(stream_id)
    stream.reset()
    stream.prepare(config)


def release_stream(stream_id):
    stream = streams.pop(stream_id, None)
    if stream is not None:
        stream.close()
    return True
