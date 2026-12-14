import asyncio
import json
import logging
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import BoundedSemaphore
from time import monotonic
from urllib.parse import urlsplit
from uuid import uuid4

from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings

from ml.vision.pipeline import (
    MAX_BYTES,
    PROTOCOL_VERSION,
    FrameError,
    ProcessingConfig,
    available,
    prepare_stream,
    process_frame,
    release_stream,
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
            self.schedule_tracking_cleanup()

    def schedule_tracking_cleanup(self):
        if not getattr(self, "tracking_job_submitted", False):
            return
        self.tracking_job_submitted = False
        try:
            worker.submit(release_stream, self.stream_id)
        except RuntimeError:
            pass

    async def connect(self):
        self.config = None
        self.sequence = 0
        self.frame_task = None
        self.closing = False
        self.messages = deque()
        self.last_frame = monotonic()
        self.tokens = 1.0
        self.stream_id = uuid4().hex
        self.hand_tracking = False
        self.tracking_job_submitted = False
        self.prepared = False
        if not local_scope(self.scope) or len(connections) >= MAX_CONNECTIONS:
            await self.close(code=4008)
            return
        connections.add(self)
        try:
            await self.accept()
            if not await asyncio.to_thread(available):
                await self.error("opencv_unavailable")
                await self.close(code=4011)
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
            await self.close(code=4008)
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
            initializing = self.config.hand_tracking_enabled and not self.prepared
            if initializing:
                future = worker.submit(prepare_stream, self.stream_id, self.config)
            else:
                future = worker.submit(process_frame, bytes_data, self.config, self.stream_id)
        except RuntimeError:
            worker_slot.release()
            await self.error("worker_unavailable", sequence)
            return
        self.tracking_job_submitted |= self.config.hand_tracking_enabled
        future.add_done_callback(lambda _: worker_slot.release())
        if initializing:
            self.prepared = True
            await self.error("hand_tracking_initializing", sequence)
            return
        self.frame_task = asyncio.create_task(
            self.finish(future, sequence, self.config.mode)
        )

    def _tracking_slot_available(self):
        return not any(
            connection is not self
            and getattr(connection, "hand_tracking", False)
            for connection in connections
        )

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
            defaults = {
                "max_hands": settings.HAND_TRACKING_MAX_HANDS,
                "hand_detection_confidence": settings.HAND_MIN_DETECTION_CONFIDENCE,
                "hand_presence_confidence": settings.HAND_MIN_PRESENCE_CONFIDENCE,
                "hand_tracking_confidence": settings.HAND_MIN_TRACKING_CONFIDENCE,
            }
            config = ProcessingConfig.from_message(defaults | message)
            if (
                config.hand_tracking_enabled
                and not settings.HAND_TRACKING_ENABLED
            ):
                await self.error("hand_tracking_disabled")
                return
            if config.hand_tracking_enabled and not self._tracking_slot_available():
                await self.error("hand_tracking_busy")
                return
            if not config.hand_tracking_enabled:
                self.schedule_tracking_cleanup()
            if self.config is None or replace(
                self.config, mode=config.mode, fps=config.fps,
                preferred_hand=config.preferred_hand, smoothing_level=config.smoothing_level,
            ) != config:
                self.prepared = False
            self.config = config
            self.hand_tracking = config.hand_tracking_enabled
            await self.send_json(
                type="vision.configured",
                mode=self.config.mode,
                fps=self.config.fps,
                hand_tracking_enabled=self.config.hand_tracking_enabled,
                preferred_hand=self.config.preferred_hand,
                max_hands=self.config.max_hands,
                smoothing_level=self.config.smoothing_level,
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
                inference_ms=round(result.inference_ms, 3),
                processing_ms=round(result.processing_ms, 3),
                hand_tracking=result.hand_tracking,
            )
            await self.send(bytes_data=result.jpeg)
        except TimeoutError:
            self.closing = True
            await self.error("frame_timeout", sequence)
            await self.close(code=4011)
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
        self.hand_tracking = False
        if self.frame_task and not self.frame_task.done():
            self.frame_task.cancel()
            await asyncio.gather(self.frame_task, return_exceptions=True)
