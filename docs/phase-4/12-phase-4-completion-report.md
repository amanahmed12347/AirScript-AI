# 12 · Phase 4 completion report

**Phase 4 is implemented and verified with real static inference and synthetic
browser media. Physical webcam acceptance is still pending.** AirScript AI
0.4.0 adds optional MediaPipe Hand Landmarker tracking to the existing
loopback OpenCV workspace.

| Area | Verified outcome |
| --- | --- |
| Runtime | MediaPipe 1.4.0, OpenCV contrib 5.1.0.95, NumPy 2.5.5, Pillow 13.0.0, CPython 3.12.16 |
| Model | Official float16 task, 7,819,105 bytes, SHA-256 `fbc2a300…07cde1`, verified locally and never committed |
| Landmarks | 21 normalized points, world landmarks, fingertips for thumb/index/middle/ring/little, schema v1 |
| Tracking | LEFT/RIGHT/AUTO preference, stable connection-local IDs, one/two hands, searching/tracking/lost/error states, reacquisition |
| Smoothing | OFF/LOW/MEDIUM/HIGH time-aware fingertip filtering; raw coordinates preserved |
| Frontend | Enable toggle, controls, canvas skeleton overlay, fingertips #4/#8, status and diagnostics, mirrored alignment |
| Transport | Existing binary WebSocket, backward-compatible optional metadata, one shared worker and one-frame-in-flight unchanged |
| Persistence | No new rows and no new migrations; 17 domain models and 26 migrations preserved |
| Performance | 640 × 480 one-hand browser loop measured 6.37–9.58 FPS, 38.64–64.27 ms inference and 87.8–90.9 ms mean round trip. Peak Daphne working set was 196.5 MiB. |
| Verification | 100 pytest, 19 Vitest, 11 Playwright; static checks, build and both package audits passed |
| Privacy | No persisted frames, no external upload, model integrity checked, no identity recognition |
| Qwen | Original 1,117,320,736-byte GGUF and SHA-256 `6a1a2eb6…e9407e` unchanged |
| Hosted verification | Both Foundation jobs passed at `6a42288`. [Hosted CI evidence](11-github-and-ci-report.md) |
| Hardware | Physical webcam acceptance pending explicit user-granted camera permission |

## Scope boundary

Phase 4 stops at hand landmarks. Gesture recognition, air handwriting
trajectories, character recognition, OCR, training and Qwen application
inference remain future phases. No Phase 5 work was started.

See the [report index](README.md), [landmark schema](../../LANDMARK_SCHEMA.md) and
[hand tracking guide](../../HAND_TRACKING.md).
