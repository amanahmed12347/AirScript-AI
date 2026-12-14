# Vision pipeline

```mermaid
flowchart LR
    Camera[Browser camera stream] --> Video[Live video preview]
    Video --> Canvas[Unmirrored canvas sample]
    Canvas -->|binary JPEG| Socket[Loopback vision WebSocket]
    Socket --> Header[Pillow header bounds]
    Header --> CV[One OpenCV worker]
    CV --> Hands[Optional MediaPipe hand landmarks]
    Hands --> CV
    CV -->|Frame metadata and JPEG| Output[Browser output canvas]
    Hands -->|21-point JSON metadata| Overlay[Hand skeleton overlay]
    Output --> Overlay
```

The browser is the camera owner. Air Writing starts video after explicit user action with audio disabled. It tears down each track on Stop, device or resolution replacement, navigation and pagehide. Late permission responses have a generation check and their tracks are stopped. The raw video keeps working when the vision socket is unavailable. The existing workspace camera preference supplies a front/rear hint only when no specific device is selected. Device ID, preset, mirror toggle, mode and metrics are runtime state.

## Coordinates

- JPEG pixels are unmirrored. Top-left is the origin, x points right and y points down. An unscaled pixel uses x in 0 through width−1 and y in 0 through height−1. Normalize for downstream consumers with x divided by width and y divided by height.
- Browser sampling preserves the whole video frame and its aspect ratio, reducing dimensions when needed to fit 1280 × 720. Preview media are contained in the display area. The mirror switch affects the raw visual preview only.
- OpenCV decodes BGR with EXIF orientation ignored. Phase 4 converts BGR to RGB for MediaPipe and retains the same unmirrored pixel geometry. Normalized landmark coordinates map directly to the processed canvas dimensions.
- Connection-local sequence IDs correlate results. The client measures elapsed monotonic time from sample start through drawing the response. There is no cross-clock comparison or capture timestamp stored.

## Image handling

An encoded JPEG must fit 512 KiB. Pillow inspects the format and dimensions before OpenCV allocates a decoded array. OpenCV performs decode, a selected transformation, and JPEG encode. Its worker uses one Python worker thread and one OpenCV thread. The six modes are original, grayscale, Gaussian blur, binary threshold, edges and adaptive threshold. Optional hand inference sits between validated decoding and output encoding, using a per-WebSocket stateful tracker on the same worker.

## Hand tracking

When explicitly enabled, the worker creates one CPU MediaPipe Hand Landmarker per vision WebSocket. It runs in `VIDEO` mode on the unmirrored frame, returns 21 normalized and world landmarks, and never persists them. One or two hands are supported with LEFT, RIGHT or AUTO preference, connection-local tracking IDs and optional fingertip smoothing. `searching`, `tracking`, `lost` and `error` states are explicit; lost or missing hands do not reuse old coordinates. A missing or invalid pinned model produces a stable error while OpenCV continues. See [HAND_TRACKING.md](HAND_TRACKING.md), [LANDMARK_SCHEMA.md](LANDMARK_SCHEMA.md) and the [model report](docs/phase-4/03-mediapipe-model-and-runtime.md).

Frames and metrics stay in memory. The app does not open the physical camera from Django or persist frames into MySQL, asset storage or browser storage. [WebSocket protocol](WEBSOCKET_PROTOCOL.md) · [Performance report](docs/phase-4/09-performance-benchmarks.md)
