# Hand tracking

AirScript AI can track one or two hands with MediaPipe's local Hand Landmarker
and draw a 21-point skeleton over the processed camera preview. It is optional,
CPU-only and runs beside the existing OpenCV diagnostics. Phase 4 produces
landmarks only; it does not recognize gestures, handwriting or identity.

## Prepare the local model

The model is not committed. With network access, install the pinned official
asset from the repository root:

```powershell
.venv/Scripts/python.exe scripts/setup_hand_model.py
```

Expected path and identity:

```text
model_weights/mediapipe/hand_landmarker.task
SHA-256 fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1
size    7,819,105 bytes
```

The script verifies the download before replacing the target. Startup never
downloads it. Set `MEDIAPIPE_MODEL_PATH` for an alternate verified location.

## Use Air Writing

1. Start the local stack and open Air Writing.
2. Select **Start camera** and grant browser permission.
3. Enable processing; verify the existing OpenCV preview works.
4. Enable **Hand tracking**.
5. Choose LEFT, RIGHT or Automatic, one or two hands, and a smoothing level.
6. Watch the status: starting model → searching → tracked, or lost when the hand
   leaves frame.

The overlay marks the thumb tip (#4), index tip (#8), all 21 points and the
standard hand connections. Active and inactive hands use different colors.
Mirroring applies to the raw preview, processed preview and overlay together so
they stay aligned.

## Protocol summary

Hand settings are optional fields on `vision.configure`:

```json
{
  "type": "vision.configure",
  "mode": "ORIGINAL",
  "fps": 10,
  "hand_tracking_enabled": true,
  "preferred_hand": "RIGHT",
  "max_hands": 1,
  "smoothing_level": "MEDIUM"
}
```

Frame results include an optional `hand_tracking` object with status, hands,
normalized/world landmarks, fingertips, active hand ID, timestamps and inference
time. See [WEBSOCKET_PROTOCOL.md](WEBSOCKET_PROTOCOL.md) and
[LANDMARK_SCHEMA.md](LANDMARK_SCHEMA.md).

## Capabilities and system status

`GET /api/v1/vision/capabilities/` reports whether MediaPipe, the model and
runtime are available. `/api/v1/system/status/` adds `hand_tracking`,
`hand_tracking_model`, `hand_tracking_inference` and
`hand_tracking_landmark_schema`.

## Failure behavior

| Error | Meaning |
| --- | --- |
| `model_missing` | Verified model file is absent |
| `model_invalid` | Size or SHA-256 does not match |
| `mediapipe_unavailable` | Package cannot be imported |
| `hand_tracking_disabled` | Server configuration disables the feature |
| `hand_tracking_busy` | Another loopback vision connection owns tracking |
| `inference_failed` | Native call failed; disposed and retried after two seconds |

A failure leaves the camera preview and OpenCV modes usable. Frames and
landmarks stay in memory. No audio is requested and no video is recorded.

## Verification

```powershell
# Real static inference when the model and licensed fixtures exist
.venv/Scripts/python.exe -m pytest -q backend/tests/test_hand_tracking.py

# Observed local benchmark
.venv/Scripts/python.exe scripts/benchmark-hand-tracking.py --frames 120
```

The browser tests use synthetic media and the real local backend. Physical
webcam acceptance requires an explicit user camera grant; follow the
[acceptance procedure](docs/phase-4/10-offline-and-hardware-verification.md).
