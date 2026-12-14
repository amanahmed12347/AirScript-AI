# 04 · Hand Landmarker integration

## Pipeline placement

```text
WebSocket binary JPEG
  -> Pillow header validation
  -> OpenCV BGR decode
  -> optional MediaPipe hand inference (unmirrored frame)
  -> selected OpenCV mode
  -> JPEG encode
  -> JSON frame metadata + binary JPEG
```

Hand inference runs before the display transform so it always sees the original
unmirrored frame. The six existing OpenCV modes and their parameters are
unchanged. The optional `hand_tracking` metadata is attached to the existing
`vision.frame_result` event; the binary JPEG remains a separate message.

## Lifecycle

`backend/ml/vision/hand_landmarker.py` defines the per-stream `HandStream`:

- Validates the local model before creating a native detector.
- Lazily initializes a CPU `HandLandmarker` on the vision worker.
- Recreates the detector when confidence or `max_hands` changes.
- Keeps timestamps strictly increasing for `VIDEO` mode.
- Disposes the detector on stream reset, WebSocket disconnect, server stop or
  inference failure.
- Resets selector and smoother state when the stream is lost or settings that
  change temporal identity are reconfigured.

`backend/ml/vision/pipeline.py` owns the connection-keyed stream registry.
`process_frame(..., stream_id)` reuses a WebSocket's tracker; a direct call
without an id creates and closes an ephemeral tracker for tests and tooling.
The consumer releases the stream on disconnect via the same worker.

## State machine

| State | Meaning |
| --- | --- |
| `initializing` | Detector is being created |
| `searching` | No current hand and no recent loss |
| `tracking` | At least one valid 21-point hand is present |
| `lost` | A hand was tracked, then disappeared; no stale landmarks are emitted |
| `error` | Stable failure such as `model_missing`, `model_invalid`, `inference_failed` |

After a failure the tracker waits two seconds and retries creation. `LOST` and
`SEARCHING` payloads carry an empty hand list, never the previous coordinates.

## Selection and tracking IDs

Tracking IDs are connection-local integers, not biometric identities. The
selector prefers nearest index-fingertip continuity and matching handedness
within a bounded distance, expires tracks after one second, and keeps the
active ID stable while the preferred hand remains visible. `LEFT`, `RIGHT` and
`AUTO` preferences are supported; `AUTO` keeps the previous active hand when
possible. Inactive hands are still serialized when two-hand mode is enabled.

## Failure handling

- Missing model: `model_missing`, no native creation.
- Hash/size mismatch: `model_invalid`, no native creation.
- MediaPipe import failure: `mediapipe_unavailable`.
- Native inference failure: `inference_failed`, detector disposed, bounded retry.
- Worker timeout: existing `frame_timeout` path closes the socket; the native
  call retains the single worker slot until it returns.

The loss status remains visible for 750 ms by default, after which the next
frame reports searching. The overlay clears on the first empty result.
A resolution change or frame gap of two seconds resets temporal state.
`HAND_TRACKING_LOST_SECONDS` and `HAND_TRACKING_RESET_GAP_SECONDS` set these
thresholds. The optional feature loads after the browser explicitly enables
tracking.
