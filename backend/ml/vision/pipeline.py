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

    @classmethod
    def from_message(cls, message):
        allowed = set(cls.__dataclass_fields__)
        if set(message) - allowed - {"type"}:
            raise FrameError("invalid_configuration")
        try:
            values = {key: message[key] for key in allowed & message.keys()}
            if "mode" in values:
                values["mode"] = Mode(values["mode"])
            config = cls(**values)
        except (ValueError, TypeError) as error:
            raise FrameError("invalid_configuration") from error
        numbers = [getattr(config, key) for key in allowed - {"mode"}]
        if (
            any(type(value) is not int for value in numbers)
            or config.fps not in RATES
            or not 0 <= config.threshold <= 255
            or config.blur_kernel not in (3, 5, 7, 9)
            or not 0 <= config.canny_low < config.canny_high <= 255
            or config.adaptive_block not in range(3, 32, 2)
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

    @property
    def processing_ms(self):
        return self.decode_ms + self.transform_ms + self.encode_ms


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


def process_frame(data, config):
    start = perf_counter()
    frame = decode_jpeg(data)
    decoded = perf_counter()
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
        (transformed - decoded) * 1000,
        (encoded - transformed) * 1000,
    )
