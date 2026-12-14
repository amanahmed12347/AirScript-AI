# Vision WebSocket protocol

Endpoint `/ws/vision/frames/`. Use the same loopback browser origin and host, through Vite or directly on Django. The development listener uses Daphne with frame and message ceilings of 524,288 bytes. A per-connection input guard closes bursts that exceed three pending messages before they queue. The application accepts at most two vision sockets and uses one shared worker slot without a backlog. Production disables the unauthenticated workspace route.

| Direction | Type | Content |
| --- | --- | --- |
| Server | vision.ready | Protocol version and max_bytes |
| Client | vision.configure | mode and fps, optional bounded parameters |
| Server | vision.configured | Committed mode and fps |
| Client | Binary message | One JPEG |
| Server | vision.frame_result then binary | Sequence, mode, width, height, decode_ms, transform_ms, encode_ms, processing_ms, followed by its JPEG |
| Either direction | vision.ping / vision.pong | Ping has no other fields; server pong acknowledges |
| Server | vision.error | Stable code and nullable sequence |

Example configuration is `{"type":"vision.configure","mode":"GRAYSCALE","fps":10}`. Rates are 5, 10 or 15. Optional grayscale threshold is 0–255, Gaussian kernel is 3, 5, 7 or 9, Canny thresholds are ordered in 0–255, adaptive window is odd in 3–31. The decoder accepts a JPEG up to 1280 × 720. Control messages are limited to 2 KiB.

A connection starts sequencing at 1 for the first configured binary message. Each request returns one error or one metadata/image pair. Unexpected in-flight traffic or control floods close with 1008, and oversize transport payloads can terminate without a JSON message. Worker overload returns `worker_busy`; rate-limit violations return `rate_limit`. The server times out a worker reply after 1.5 s, returns `frame_timeout` and closes. A running native call retains its single worker slot until it actually finishes. No extra jobs wait behind it.

The browser skips samples while encoding, processing, sending or hidden. It closes a timed-out frame at 2.2 s, discards stale events from old sockets, and retries at 0.5, 1 and 2 s only while processing is enabled. Camera stop and navigation close the socket. `/ws/system/status/` retains its existing one-message behavior.
