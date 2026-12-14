# Phase 4 · MediaPipe hand tracking

Phase 4 adds optional 21-point hand landmark tracking to Air Writing. MediaPipe
runs locally on the existing single OpenCV worker after the browser explicitly
starts the camera and enables processing. No frames or landmarks are persisted.

| Report | Contents |
| --- | --- |
| [01](01-baseline-verification.md) | Phase 3 baseline and branch point |
| [02](02-dependency-compatibility.md) | Pinned MediaPipe/OpenCV/NumPy compatibility |
| [03](03-mediapipe-model-and-runtime.md) | Official model, checksum, installation and runtime |
| [04](04-hand-tracking-architecture.md) | Detector lifecycle and active-hand selection |
| [05](05-landmark-and-coordinate-schema.md) | Coordinates and the 21-point schema |
| [06](06-fingertip-tracking-and-smoothing.md) | Fingertips and measured filter response |
| [07](07-websocket-integration.md) | Protocol and frame pairing |
| [08](08-react-hand-tracking-workspace.md) | Controls and synchronized preview |
| [09](09-performance-benchmarks.md) | Observed model timings |
| [10](10-testing-and-offline-verification.md) | Automated tests and audits |
| [Offline and hardware](10-offline-and-hardware-verification.md) | Physical acceptance procedure |
| [Security and privacy](08-security-and-privacy.md) | Local data boundary and integrity |
| [11](11-github-and-ci-report.md) | Branch, commit and hosted CI evidence |
| [12](12-phase-4-completion-report.md) | Completion summary and blockers |

Permanent references: [hand tracking guide](../../HAND_TRACKING.md),
[landmark schema](../../LANDMARK_SCHEMA.md),
[vision pipeline](../../VISION_PIPELINE.md),
[WebSocket protocol](../../WEBSOCKET_PROTOCOL.md).
