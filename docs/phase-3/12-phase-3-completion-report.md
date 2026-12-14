# 12 · Phase 3 completion

AirScript AI 0.3.0 adds an explicit browser camera preview and six local OpenCV diagnostics modes. Air Writing offers device selection, three capture presets, visual mirroring, 5/10/15 FPS processing and real measurements. Sessions and preferences are preserved. There are no new database migrations.

| Area | Verified outcome |
| --- | --- |
| Dependencies | OpenCV Python headless 5.1.0.95, NumPy 2.5.5 and Pillow 13.0.0 are pinned and installed. Existing npm dependencies are unchanged. |
| Transport | Binary JPEG in, sequenced JSON and JPEG out. Size, decoded dimensions, worker capacity, rate and input queue are bounded. |
| Synthetic end to end | Chromium fake video reached real OpenCV over localhost. Device, preset, mirroring, filter changes, teardown, backpressure and reconnection exercised. |
| Sustained benchmark | 3,098 frames in 310.81 seconds at 640 × 480. 9.97 processed FPS, 4.35 ms mean server time, 30.0 ms mean round trip and 10 skipped samples. |
| Short 15 FPS request | 14.48 processed FPS at 640 × 480 grayscale. Peak Daphne working set was 101.95 MiB across the benchmark. |
| Offline | The browser test blocked external requests and processed frames while reporting offline. |
| Verification | 81 backend, 16 Vitest and 9 Playwright cases. Production build and static checks passed. |
| Hardware | The Integrated Webcam was detected by Windows. Physical acceptance is pending an explicit Chrome camera grant. |
| Privacy | Frames stay transient and local. Qwen's original checksum is unchanged and the isolated DiskCache advisory remains open. |
| GitHub | See the [publication report](11-github-and-ci-report.md) for verified commit and workflow status. |

See [all Phase 3 reports](README.md), the [synthetic screenshot](screenshots/synthetic-camera.png), [benchmark details](07-performance-benchmarks.md) and [physical camera acceptance steps](10-offline-and-hardware-verification.md). Workshop use of the camera requires explicit Start and Enable processing actions. MediaPipe hand tracking remains Phase 4 work and requires explicit approval.
