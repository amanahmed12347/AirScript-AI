# 07 · Performance benchmarks

Measured on Windows 11 Pro with an Intel Core i7-7600U, 2 physical cores, 4 logical processors and about 8 GB of RAM. Chromium supplied synthetic camera video. React sampled JPEGs and sent them through Vite and Daphne to real OpenCV. These are development-host measurements with normal background load.

| Mode and size | Request FPS | Measured FPS | Frames | Skipped | Mean decode | Transform | Encode | Mean OpenCV | Mean round trip | Daphne CPU of host |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gaussian, 320 × 240 | 15 | 14.86 | 119 | 2 | 1.06 ms | 0.66 ms | 0.80 ms | 2.51 ms | 17.2 ms | 2.39% |
| Grayscale, 640 × 480 | 15 | 14.48 | 116 | 5 | 3.33 ms | 0.68 ms | 1.96 ms | 5.98 ms | 33.3 ms | 3.85% |
| Canny, 1280 × 720 | 15 | 11.37 | 91 | 28 | 7.90 ms | 7.08 ms | 4.02 ms | 19.00 ms | 56.1 ms | 7.37% |
| Sustained grayscale, 640 × 480 | 10 | 9.97 | 3,098 | 10 | 2.25 ms | 0.47 ms | 1.63 ms | 4.35 ms | 30.0 ms | 1.68% |

The first three windows ran about 8 seconds each. The sustained window ran 310.81 seconds including sampling overhead. Its preview displayed 20.0 FPS. Request FPS and delivered FPS were measured separately. Round-trip timing includes browser encoding and rendering. Daphne CPU is process CPU normalized by logical processor count.

Peak Daphne working set was 101.95 MiB. The sustained run started at 83.13 MiB. Roughly minute-spaced samples were 45.62, 46.20, 40.21, 39.90, and 39.60 MiB. After five additional start and stop cycles, working set was 41.26, 41.27, 39.44, 41.21, and 41.23 MiB. Browser JavaScript heap samples were 23.30, 22.58, 23.70, 24.07, and 24.74 MiB. JavaScript heap excludes native media buffers. These samples characterize the run and do not establish a long-term memory guarantee.

The default remains 640 × 480 at a requested 10 FPS. At 720p and 15 FPS, more samples were skipped while the prior frame was in flight.

Run `node scripts/benchmark-vision.mjs` from `frontend` with both servers live. Set `AIRSCRIPT_BENCHMARK_SECONDS` for a shorter sustained window. The runner uses a fake camera and prints measurements without saving images. [Benchmark runner](../../frontend/scripts/benchmark-vision.mjs)
