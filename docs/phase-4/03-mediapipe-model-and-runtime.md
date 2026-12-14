# 03 · MediaPipe model and runtime

## Pinned asset

| Field | Value |
| --- | --- |
| Model | MediaPipe Hand Landmarker, float16, version 1 |
| Task path | `model_weights/mediapipe/hand_landmarker.task` |
| Official source | `https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task` |
| License | Apache-2.0 |
| Size | 7,819,105 bytes |
| SHA-256 | `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1` |

On 14 December 2026 the local file was verified against the size and SHA-256 before use. The model
directory is ignored by Git; only `.gitkeep` placeholders are tracked. The
application does not download the model at startup and does not contact the
source during normal operation.

## Explicit installation

A user with network access runs:

```powershell
.venv/Scripts/python.exe scripts/setup_hand_model.py
```

The script downloads the official object into a temporary file, verifies size
and SHA-256, and only then replaces the target. A failed check leaves no trusted
model. A machine may instead copy the same verified file manually. Set
`MEDIAPIPE_MODEL_PATH` to an alternate local path if needed; the server reports
only non-secret metadata.

Missing, unreadable or mismatched assets produce stable errors
(`model_missing`, `model_invalid`) in the frame payload. They do not crash the
OpenCV pipeline or the WebSocket consumer.

## Runtime configuration

```python
HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_buffer=verified_bytes, delegate=CPU),
    running_mode=RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5,
)
```

`VIDEO` mode is required for temporal tracking and timestamps. Each camera
WebSocket owns one `HandStream`; sharing a stateful detector between unrelated
streams would mix temporal history. Detector creation, `detect_for_video`, and
disposal run on the existing single bounded vision worker thread.

MediaPipe emits a `landmark_projection_calculator` warning about `NORM_RECT`
without `IMAGE_DIMENSIONS` for non-square input. Landmark coordinates remain
finite and usable; the warning is an upstream diagnostic, not a failed
inference. The real-inference test asserts the returned normalized points and
handedness rather than treating the warning as success.

## Runtime controls

- One or two hands.
- Detection, presence and tracking confidence bounds of 0–1, default 0.5.
- CPU delegate only; no GPU requirement.
- `HAND_TRACKING_ENABLED`, model path and confidence defaults are environment
  settings.
- Hand tracking is optional. OpenCV processing works when the model is absent.
