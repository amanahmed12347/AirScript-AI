# Vision pipeline

```mermaid
flowchart LR
    Camera[Browser camera stream] --> Video[Live video preview]
    Video --> Canvas[Unmirrored canvas sample]
    Canvas -->|binary JPEG| Socket[Loopback vision WebSocket]
    Socket --> Header[Pillow header bounds]
    Header --> CV[One OpenCV worker]
    CV -->|Frame metadata and JPEG| Output[Browser output canvas]
```

The browser is the camera owner. Air Writing starts video after explicit user action with audio disabled. It tears down each track on Stop, device or resolution replacement, navigation and pagehide. Late permission responses have a generation check and their tracks are stopped. The raw video keeps working when the vision socket is unavailable. The existing workspace camera preference supplies a front/rear hint only when no specific device is selected. Device ID, preset, mirror toggle, mode and metrics are runtime state.

## Coordinates

- JPEG pixels are unmirrored. Top-left is the origin, x points right and y points down. An unscaled pixel uses x in 0 through width−1 and y in 0 through height−1. Normalize for downstream consumers with x divided by width and y divided by height.
- Browser sampling preserves the whole video frame and its aspect ratio, reducing dimensions when needed to fit 1280 × 720. Preview media are contained in the display area. The mirror switch affects the raw visual preview only.
- OpenCV decodes BGR with EXIF orientation ignored. Phase 4 should convert BGR to RGB before invoking MediaPipe and retain the same unmirrored pixel geometry.
- Connection-local sequence IDs correlate results. The client measures elapsed monotonic time from sample start through drawing the response. There is no cross-clock comparison or capture timestamp stored.

## Image handling

An encoded JPEG must fit 512 KiB. Pillow inspects the format and dimensions before OpenCV allocates a decoded array. OpenCV performs decode, a selected transformation, and JPEG encode. Its worker uses one Python worker thread and one OpenCV thread. The six modes are original, grayscale, Gaussian blur, binary threshold, edges and adaptive threshold. A new Phase 4 transform can sit between validated decoding and output encoding.

Frames and metrics stay in memory. The app does not open the physical camera from Django or persist frames into MySQL, asset storage or browser storage. [WebSocket protocol](WEBSOCKET_PROTOCOL.md) · [Performance report](docs/phase-3/07-performance-benchmarks.md)
