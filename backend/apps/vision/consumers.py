import asyncio
import json
import logging
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore
from time import monotonic
from urllib.parse import urlsplit

from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings

from ml.vision.pipeline import (
    MAX_BYTES,
    PROTOCOL_VERSION,
    FrameError,
    ProcessingConfig,
    available,
    process_frame,
)

logger = logging.getLogger(__name__)
worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="vision")
worker_slot = BoundedSemaphore(1)
MAX_CONNECTIONS = 2
FRAME_TIMEOUT = 1.5
connections = set()


def local_scope(scope):
    client = scope.get("client")
    if not settings.LOCAL_PERSISTENCE_ENABLED or not client:
        return False
    if client[0] not in {"127.0.0.1", "::1", "::ffff:127.0.0.1"}:
        return False
    headers = dict(scope["headers"])
    host = headers.get(b"host", b"")
    try:
        hostname = urlsplit("//" + host.decode("ascii")).hostname
    except (ValueError, UnicodeError):
        return False
    if hostname not in {"127.0.0.1", "localhost", "::1"}:
        return False
    origin = headers.get(b"origin")
    return origin == b"http://" + host or origin == b"https://" + host


class VisionConsumer(AsyncWebsocketConsumer):
    async def __call__(self, scope, receive, send):
        try:
            await super().__call__(scope, receive, send)
        finally:
            connections.discard(self)
            task = getattr(self, "frame_task", None)
            if task and not task.done():
                task.cancel()

    async def connect(self):
        self.config = None
        self.sequence = 0
        self.frame_task = None
        self.closing = False
        self.messages = deque()
        self.last_frame = monotonic()
        self.tokens = 1.0
        if not local_scope(self.scope) or len(connections) >= MAX_CONNECTIONS:
            await self.close(code=1008)
            return
        connections.add(self)
        try:
            await self.accept()
            if not await asyncio.to_thread(available):
                await self.error("opencv_unavailable")
                await self.close(code=1011)
                return
            await self.send_json(type="vision.ready", version=PROTOCOL_VERSION, max_bytes=MAX_BYTES)
        except BaseException:
            connections.discard(self)
            raise

    async def send_json(self, **data):
        await self.send(text_data=json.dumps(data, separators=(",", ":")))

    async def error(self, code, sequence=None):
        await self.send_json(type="vision.error", code=code, sequence=sequence)

    async def receive(self, text_data=None, bytes_data=None):
        if self.closing:
            return
        now = monotonic()
        while self.messages and self.messages[0] <= now - 1:
            self.messages.popleft()
        if len(self.messages) >= 32 or (self.frame_task and not self.frame_task.done()):
            self.closing = True
            await self.error("message_limit" if len(self.messages) >= 32 else "frame_in_flight")
            await self.close(code=1008)
            return
        self.messages.append(now)
        if bytes_data is None:
            await self.control(text_data)
            return
        if self.config is None:
            await self.error("configuration_required")
            return
        self.sequence += 1
        sequence = self.sequence
        if len(bytes_data) > MAX_BYTES:
            await self.error("frame_too_large", sequence)
            return
        self.tokens = min(2.0, self.tokens + (now - self.last_frame) * self.config.fps)
        self.last_frame = now
        if self.tokens < 1:
            await self.error("rate_limit", sequence)
            return
        self.tokens -= 1
        if not worker_slot.acquire(blocking=False):
            await self.error("worker_busy", sequence)
            return
        try:
            future = worker.submit(process_frame, bytes_data, self.config)
        except RuntimeError:
            worker_slot.release()
            await self.error("worker_unavailable", sequence)
            return
        future.add_done_callback(lambda _: worker_slot.release())
        self.frame_task = asyncio.create_task(self.finish(future, sequence, self.config.mode))

    async def control(self, text):
        try:
            if not text or len(text.encode()) > 2048:
                raise FrameError("invalid_message")
            message = json.loads(text)
            if not isinstance(message, dict):
                raise FrameError("invalid_message")
            if message.get("type") == "vision.ping" and len(message) == 1:
                await self.send_json(type="vision.pong")
                return
            if message.get("type") != "vision.configure":
                raise FrameError("invalid_message")
            self.config = ProcessingConfig.from_message(message)
            await self.send_json(
                type="vision.configured", mode=self.config.mode, fps=self.config.fps
            )
        except (ValueError, RecursionError) as error:
            await self.error(error.code if isinstance(error, FrameError) else "invalid_message")

    async def finish(self, future, sequence, mode):
        try:
            result = await asyncio.wait_for(asyncio.wrap_future(future), FRAME_TIMEOUT)
            if self.closing:
                return
            await self.send_json(
                type="vision.frame_result",
                sequence=sequence,
                mode=mode,
                width=result.width,
                height=result.height,
                decode_ms=round(result.decode_ms, 3),
                transform_ms=round(result.transform_ms, 3),
                encode_ms=round(result.encode_ms, 3),
                processing_ms=round(result.processing_ms, 3),
            )
            await self.send(bytes_data=result.jpeg)
        except TimeoutError:
            self.closing = True
            await self.error("frame_timeout", sequence)
            await self.close(code=1011)
        except FrameError as error:
            if not self.closing:
                await self.error(error.code, sequence)
        except Exception as error:
            logger.warning("Vision worker failed (%s)", type(error).__name__)
            if not self.closing:
                await self.error("processing_failed", sequence)

    async def disconnect(self, close_code):
        self.closing = True
        connections.discard(self)
        if self.frame_task and not self.frame_task.done():
            self.frame_task.cancel()
            await asyncio.gather(self.frame_task, return_exceptions=True)
