import asyncio
from io import BytesIO
from time import sleep
from unittest.mock import Mock

import pytest
from channels.testing import WebsocketCommunicator
from django.urls import reverse

from apps.vision import consumers
from apps.vision.transport import VisionInbox
from config.asgi import application
from ml.vision import pipeline

Mode = pipeline.Mode
ORIGIN = b"http://127.0.0.1:5173"


@pytest.fixture
def jpeg():
    cv2, np, _ = pipeline.runtime()
    frame = np.zeros((40, 60, 3), dtype=np.uint8)
    frame[:, :30] = (0, 0, 210)
    frame[:, 30:] = (220, 240, 255)
    return pipeline.encode_jpeg(frame)


def socket(*, origin=ORIGIN, host=b"127.0.0.1:5173", client="127.0.0.1"):
    headers = [(b"host", host)] + ([(b"origin", origin)] if origin else [])
    ws = WebsocketCommunicator(application, "/ws/vision/frames/", headers=headers)
    ws.scope["client"] = (client, 12345)
    return ws


async def configured(ws, mode="GRAYSCALE"):
    assert (await ws.connect())[0]
    assert (await ws.receive_json_from())["type"] == "vision.ready"
    await ws.send_json_to({"type": "vision.configure", "mode": mode, "fps": 10})
    reply = await ws.receive_json_from()
    assert reply["type"] == "vision.configured"
    assert reply["mode"] == mode and reply["fps"] == 10
    assert reply["hand_tracking_enabled"] is False


@pytest.mark.parametrize("mode", list(Mode))
def test_processing_modes(mode, jpeg):
    cv2, np, _ = pipeline.runtime()
    source = pipeline.decode_jpeg(jpeg)
    options = pipeline.ProcessingConfig(mode=mode)
    transformed = pipeline.transform(source, options)
    result = pipeline.process_frame(jpeg, options)
    assert (result.width, result.height) == (60, 40)
    assert result.processing_ms >= 0 and result.jpeg.startswith(b"\xff\xd8")
    assert cv2.imdecode(np.frombuffer(result.jpeg, np.uint8), -1).shape == transformed.shape
    if mode == Mode.ORIGINAL:
        assert np.array_equal(transformed, source)
    elif mode == Mode.GAUSSIAN_BLUR:
        assert transformed.shape == source.shape and not np.array_equal(transformed, source)
    elif mode in (Mode.EDGE_DETECTION, Mode.BINARY_THRESHOLD, Mode.ADAPTIVE_THRESHOLD):
        assert transformed.ndim == 2 and set(np.unique(transformed)) == {0, 255}
    else:
        assert np.array_equal(transformed, cv2.cvtColor(source, cv2.COLOR_BGR2GRAY))


@pytest.mark.parametrize(
    "data,code",
    [
        (b"", "empty_frame"),
        (b"\x00" * (pipeline.MAX_BYTES + 1), "frame_too_large"),
        (b"not a JPEG", "invalid_jpeg"),
        (b"\xff\xd8junk\xff\xd9", "invalid_jpeg"),
        (b"\xff\xd8truncated", "invalid_jpeg"),
    ],
)
def test_invalid_data(data, code):
    with pytest.raises(pipeline.FrameError, match=code):
        pipeline.decode_jpeg(data)


def test_dimensions_checked_before_native_decode(monkeypatch):
    cv2, _, image = pipeline.runtime()
    memory = BytesIO()
    image.new("RGB", (1281, 3)).save(memory, "JPEG")

    def forbidden(*args, **kwargs):
        pytest.fail("Native decode was reached for oversized dimensions")

    monkeypatch.setattr(cv2, "imdecode", forbidden)
    with pytest.raises(pipeline.FrameError, match="invalid_dimensions"):
        pipeline.decode_jpeg(memory.getvalue())


@pytest.mark.parametrize(
    "values",
    [
        {"mode": "unknown"},
        {"fps": 200},
        {"fps": True},
        {"blur_kernel": 4},
        {"canny_low": 200, "canny_high": 100},
        {"threshold": -1},
        {"adaptive_block": 32},
        {"function": "unrestricted"},
        {"hand_tracking_enabled": "yes"},
        {"preferred_hand": "BOTH"},
        {"max_hands": 3},
        {"smoothing_level": "EXTREME"},
        {"hand_detection_confidence": 1.5},
    ],
)
def test_invalid_config(values):
    with pytest.raises(pipeline.FrameError, match="invalid_configuration"):
        pipeline.ProcessingConfig.from_message(values)


def test_hand_tracking_configuration_is_bounded():
    config = pipeline.ProcessingConfig.from_message(
        {
            "hand_tracking_enabled": True,
            "preferred_hand": "AUTO",
            "max_hands": 2,
            "smoothing_level": "HIGH",
            "hand_detection_confidence": 0.6,
        }
    )
    assert config.hand_tracking_enabled and config.max_hands == 2
    assert config.preferred_hand == pipeline.HandChoice.AUTO
    assert config.smoothing_level == pipeline.SmoothingLevel.HIGH
    assert config.hand_detection_confidence == 0.6


@pytest.mark.asyncio
async def test_binary_protocol_and_cleanup(jpeg):
    ws = socket()
    await configured(ws)
    await ws.send_to(bytes_data=jpeg)
    metadata = await ws.receive_json_from()
    data = await ws.receive_from()
    assert metadata["type"] == "vision.frame_result" and metadata["sequence"] == 1
    assert metadata["mode"] == "GRAYSCALE"
    assert metadata["width"] == 60 and metadata["height"] == 40
    assert metadata["processing_ms"] >= 0
    assert isinstance(data, bytes) and data.startswith(b"\xff\xd8")
    await ws.disconnect()
    assert not consumers.connections


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "options",
    [
        {"origin": None},
        {"origin": b"http://example.org"},
        {"client": "192.0.2.1"},
        {"host": b"127.0.0.1:8000"},
    ],
)
async def test_ws_rejects_unauthorized_origins(options):
    ws = socket(**options)
    assert not (await ws.connect())[0]
    await ws.disconnect()


@pytest.mark.asyncio
async def test_configuration_ping_and_correlated_rejection():
    ws = socket()
    assert (await ws.connect())[0]
    await ws.receive_json_from()
    await ws.send_to(text_data="{")
    assert (await ws.receive_json_from())["code"] == "invalid_message"
    await ws.send_json_to({"type": "vision.configure", "threshold": 300})
    assert (await ws.receive_json_from())["code"] == "invalid_configuration"
    await ws.send_input({"type": "websocket.receive", "bytes": b""})
    assert (await ws.receive_json_from())["code"] == "configuration_required"
    await ws.send_json_to({"type": "vision.ping"})
    assert (await ws.receive_json_from())["type"] == "vision.pong"
    await ws.send_json_to({"type": "vision.configure"})
    assert (await ws.receive_json_from())["mode"] == "ORIGINAL"
    await ws.send_input({"type": "websocket.receive", "bytes": b""})
    assert await ws.receive_json_from() == {
        "type": "vision.error",
        "code": "empty_frame",
        "sequence": 1,
    }
    await ws.disconnect()


@pytest.mark.asyncio
async def test_hand_tracking_configuration_is_exclusive():
    ws, second = socket(), socket()
    await configured(ws)
    await configured(second)
    message = {
        "type": "vision.configure",
        "mode": "ORIGINAL",
        "fps": 5,
        "hand_tracking_enabled": True,
        "preferred_hand": "AUTO",
        "max_hands": 2,
        "smoothing_level": "HIGH",
    }
    await ws.send_json_to(message)
    reply = await ws.receive_json_from()
    assert reply["type"] == "vision.configured"
    assert reply["hand_tracking_enabled"] is True
    assert reply["preferred_hand"] == "AUTO" and reply["max_hands"] == 2
    await second.send_json_to(message)
    assert (await second.receive_json_from())["code"] == "hand_tracking_busy"
    await ws.send_json_to({"type": "vision.configure", "mode": "ORIGINAL"})
    assert (await ws.receive_json_from())["hand_tracking_enabled"] is False
    await second.send_json_to(message)
    assert (await second.receive_json_from())["type"] == "vision.configured"
    await ws.disconnect()
    await second.disconnect()


@pytest.mark.asyncio
async def test_rate_limit_and_connection_limit(monkeypatch, jpeg):
    monkeypatch.setattr(consumers, "monotonic", lambda: 1.0)
    ws, second, third = socket(), socket(), socket()
    await configured(ws)
    await configured(second)
    assert not (await third.connect())[0]
    await third.disconnect()
    await ws.send_to(bytes_data=jpeg)
    await ws.receive_json_from()
    await ws.receive_from()
    await ws.send_to(bytes_data=jpeg)
    assert (await ws.receive_json_from())["code"] == "rate_limit"
    await ws.disconnect()
    await second.disconnect()
    assert not consumers.connections


@pytest.mark.asyncio
@pytest.mark.parametrize("parallel", [False, True])
async def test_timeout_or_unexpected_second_frame(monkeypatch, jpeg, parallel):
    def slow(*args):
        sleep(0.10)
        return pipeline.process_frame(*args)

    monkeypatch.setattr(consumers, "process_frame", slow)
    monkeypatch.setattr(consumers, "FRAME_TIMEOUT", 0.03 if not parallel else 1)
    ws = socket()
    await configured(ws)
    await ws.send_to(bytes_data=jpeg)
    if parallel:
        await ws.send_to(bytes_data=jpeg)
    message = await ws.receive_json_from()
    assert message["code"] == ("frame_in_flight" if parallel else "frame_timeout")
    closed = await ws.receive_output()
    assert closed["type"] == "websocket.close"
    await ws.disconnect()
    await asyncio.sleep(0.12)
    assert consumers.worker_slot.acquire(blocking=False)
    consumers.worker_slot.release()


def test_capabilities_and_existing_schema(client):
    response = client.get(reverse("v1:vision-capabilities"))
    assert response.status_code == 200
    assert response.json()["opencv_available"] is True
    assert response.json()["modes"] == list(Mode)
    assert response.json()["protocol_version"] == 1
    result = client.get(reverse("schema"), HTTP_ACCEPT="application/vnd.oai.openapi+json")
    assert "/api/v1/vision/capabilities/" in result.json()["paths"]
    assert "/api/v1/preferences/" in result.json()["paths"]


def test_daphne_vision_inbox_caps_transport_bursts():
    native_queue = asyncio.Queue()
    protocol = Mock()
    inbox = VisionInbox(native_queue, protocol)
    for _ in range(25):
        inbox.put_nowait({"type": "websocket.receive", "bytes": b"x"})
    assert native_queue.qsize() == 3
    protocol.serverClose.assert_called_once_with(code=4008)
    inbox.put_nowait({"type": "websocket.disconnect"})
    for _ in range(3):
        assert native_queue.get_nowait()["type"] == "websocket.receive"
    assert native_queue.get_nowait()["type"] == "websocket.disconnect"
