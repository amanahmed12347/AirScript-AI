# Vision WebSocket protocol

Endpoint `/ws/vision/frames/`. Use the same loopback browser origin and host, through Vite or directly on Django. The development listener uses Daphne with frame and message ceilings of 524,288 bytes. A per-connection input guard closes bursts that exceed three pending messages before they queue. The application accepts at most two vision sockets and uses one shared worker slot without a backlog. Production disables the unauthenticated workspace route.

| Direction | Type | Content |
| --- | --- | --- |
| Server | vision.ready | Protocol version and max_bytes |
| Client | vision.configure | mode and fps, optional bounded OpenCV and hand parameters |
| Server | vision.configured | Committed mode, fps, hand enablement, preferred hand, max hands and smoothing |
| Client | Binary message | One JPEG |
| Server | vision.frame_result then binary | Sequence, mode, dimensions, timings, optional hand_tracking payload, followed by its JPEG |
| Either direction | vision.ping / vision.pong | Ping has no other fields; server pong acknowledges |
| Server | vision.error | Stable code and nullable sequence |

Example configuration is `{"type":"vision.configure","mode":"GRAYSCALE","fps":10}`. Rates are 5, 10 or 15. Optional grayscale threshold is 0–255, Gaussian kernel is 3, 5, 7 or 9, Canny thresholds are ordered in 0–255, adaptive window is odd in 3–31. The decoder accepts a JPEG up to 1280 × 720. Control messages are limited to 2 KiB.

Optional hand fields are `hand_tracking_enabled` (boolean, default false), `preferred_hand` (`LEFT`, `RIGHT`, `AUTO`), `max_hands` (1 or 2), `smoothing_level` (`OFF`, `LOW`, `MEDIUM`, `HIGH`) and bounded detection/presence/tracking confidences. Existing clients that omit them remain valid. Hand tracking is exclusive to one vision connection so temporal state and worker capacity stay bounded. A client changes hand settings by sending another `vision.configure` on the same socket. When enabled, `vision.frame_result` carries `hand_tracking` with schema version, state, hands, active ID, preference availability, timestamps, initialization time and inference time. See [LANDMARK_SCHEMA.md](LANDMARK_SCHEMA.md).

A connection starts sequencing at 1 for the first configured binary message. Each request returns one error or one metadata/image pair. Unexpected in-flight traffic or control floods close with 4008, and oversize transport payloads can terminate without a JSON message. Worker overload returns `worker_busy`; rate-limit violations return `rate_limit`; a second hand-tracking client returns `hand_tracking_busy`. The server times out a worker reply after 1.5 s, returns `frame_timeout` and closes with 4011. A running native call retains its single worker slot until it actually finishes. No extra jobs wait behind it. Missing or invalid model assets return `model_missing` or `model_invalid` without stopping OpenCV.

The browser skips samples while encoding, processing, sending or hidden. It closes a timed-out frame at 2.2 s, discards stale events from old sockets, and retries at 0.5, 1 and 2 s only while processing is enabled. Camera stop and navigation close the socket. `/ws/system/status/` retains its existing one-message behavior.
