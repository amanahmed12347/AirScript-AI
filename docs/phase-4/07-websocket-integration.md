# 07 · WebSocket integration

## Protocol extension

The endpoint remains `/ws/vision/frames/` at protocol version 1. Existing
clients that send only `mode` and `fps` remain valid because every hand field is
optional and defaults to disabled.

`vision.configure` accepts:

| Field | Values | Default |
| --- | --- | --- |
| `hand_tracking_enabled` | boolean | `false` |
| `preferred_hand` | `LEFT`, `RIGHT`, `AUTO` | `RIGHT` |
| `max_hands` | `1`, `2` | `1` |
| `smoothing_level` | `OFF`, `LOW`, `MEDIUM`, `HIGH` | `MEDIUM` |
| `hand_detection_confidence` | 0–1 | `0.5` |
| `hand_presence_confidence` | 0–1 | `0.5` |
| `hand_tracking_confidence` | 0–1 | `0.5` |

`vision.configured` echoes the committed mode, fps and hand settings. The
optional `hand_tracking` object on `vision.frame_result` carries the schema
described in [05](05-landmark-and-coordinate-schema.md). Errors such as
`hand_tracking_disabled`, `hand_tracking_busy` and `model_missing` use the
existing stable error shape.

Hand tracking is exclusive across the loopback workspace: one connection may
enable it at a time, preventing two cameras from competing for the same
MediaPipe stream and keeping the single worker slot bounded. The browser
changes hand settings by sending a new `vision.configure` on the same socket,
not by reconnecting.

Before the first tracked frame, the server uses the shared executor to prepare the local model. The triggering sequence receives a correlated `hand_tracking_initializing` response. Other frames can receive `worker_busy` while initialization occupies the single slot. Ordinary frame jobs retain the 1.5-second timeout.
