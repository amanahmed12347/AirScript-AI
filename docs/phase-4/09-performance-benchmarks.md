# 07 · Performance benchmarks

## Method

`scripts/benchmark-hand-tracking.py --frames 120` was run from the project
root on 14 December 2026. It used:

- Windows 11, CPython 3.12.16
- MediaPipe 1.4.0, CPU delegate, `VIDEO` mode
- Pinned float16 model (7,819,105 bytes, verified SHA-256)
- Licensed `right_hands.jpg` fixture (720 × 382)
- Full decode, hand inference, OpenCV original transform and JPEG encode
- One native warm-up frame per configuration, then 120 measured frames

The fixture contains two people/hands, so two-hand mode observes two hands on
every frame. CPU frequency and background load vary; these are observed values,
not guarantees.

## Observed results

| Configuration | Throughput | Inference mean | Inference p95 | Full frame mean | Full frame p95 |
| --- | --- | --- | --- | --- | --- |
| One hand, MEDIUM smoothing | 60.49 FPS | 13.414 ms | 15.233 ms | 16.531 ms | 18.785 ms |
| Two hands, HIGH smoothing | 18.81 FPS | 45.854 ms | 76.133 ms | 53.154 ms | 87.949 ms |

The one-hand result is well above the 10 FPS processing default. Two-hand CPU
inference is materially more expensive and remains the reason the UI defaults
to one hand and a 10 FPS request. Both stay inside the existing 1.5 s worker
timeout under normal conditions.

## Production-browser run

On 15 December 2026, Chromium's simulated camera supplied the public hand
fixture or a blank frame to the production frontend. The benchmark used the
real loopback Django WebSocket and measured roughly eight seconds per preset
after warmup. CPU is Daphne's share of host processor time during each
sample. Peak RSS was 196.5 MiB for the Daphne process.

| Resolution | Hand mode | Requested FPS | Achieved FPS | Inference mean / p95 | JPEG decode / encode mean | Server mean | Browser mean RTT | Skipped | Host CPU |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 640 × 480 | 1 hand, MEDIUM | 10 | 6.37 | 64.3 / 213.8 ms | 3.1 / 3.8 ms | 72.8 ms | 90.9 ms | 29 | 20.7% |
| 640 × 480 | 2 hands, HIGH | 10 | 4.75 | 113.5 / 354.5 ms | 3.5 / 3.2 ms | 122.7 ms | 172.6 ms | 42 | 18.6% |
| 640 × 480 | No hand, MEDIUM | 10 | 9.25 | 39.8 / 83.8 ms | 1.7 / 1.4 ms | 43.4 ms | 65.4 ms | 6 | 20.8% |
| 640 × 480 | 1 hand, OFF | 10 | 8.87 | 34.0 / 65.1 ms | 2.5 / 1.9 ms | 39.4 ms | 77.3 ms | 9 | 19.0% |
| 320 × 240 | 1 hand, MEDIUM | 10 | 6.25 | 83.0 / 173.2 ms | 1.3 / 1.3 ms | 86.9 ms | 89.7 ms | 32 | 13.8% |
| 1280 × 720 | 1 hand, MEDIUM | 10 | 8.10 | 24.7 / 47.1 ms | 6.9 / 3.7 ms | 37.9 ms | 107.2 ms | 12 | 19.8% |
| 640 × 480 | 1 hand, MEDIUM | 15 | 6.87 | 76.7 / 188.4 ms | 5.8 / 3.2 ms | 87.7 ms | 109.0 ms | 68 | 18.0% |


Warm detector creation varied from 89 to 317 ms. The first isolated cold
creation took 7.76 s, including native initialization under concurrent load.
The benchmark saw one hand on every one-hand-mode result and two hands on all
38 results in two-hand mode. Across five subsequent start/stop cycles,
Daphne's working set after stop was 71.9–73.4 MiB and Chromium's JS heap was
7.2–8.3 MiB. These are short measurements on a simulated camera and the
8-second windows show substantial run-to-run variation. The fixture's
loss and reacquisition are verified separately by the browser test.

Run the benchmark from `frontend/` while the production preview is running.

```powershell
$env:AIRSCRIPT_BASE_URL='http://127.0.0.1:4173'
$env:AIRSCRIPT_BENCHMARK_HANDS='1'
$env:AIRSCRIPT_BENCHMARK_SECONDS='8'
node scripts/benchmark-vision.mjs
```


## Five-second repeat with wire timing

The repeat also timed each JPEG from browser WebSocket send to binary response.
The browser mean includes capture encoding and response painting. The p95
column covers the WebSocket portion only.

| Resolution | Scenario | Requested FPS | Achieved FPS | Mean inference | Browser mean RTT | WebSocket p95 | Skipped | Host CPU |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 640 × 480 | 1 hand, MEDIUM | 10 | 9.58 | 38.6 ms | 87.8 ms | 78.0 ms | 8 | 31.0% |
| 640 × 480 | 2 hands, HIGH | 10 | 6.80 | 68.5 ms | 115.3 ms | 159.4 ms | 16 | 30.4% |
| 640 × 480 | No hand, MEDIUM | 10 | 8.99 | 51.2 ms | 95.1 ms | 91.4 ms | 6 | 30.4% |
| 640 × 480 | 1 hand, OFF | 10 | 9.80 | 27.1 ms | 74.0 ms | 63.6 ms | 3 | 17.8% |
| 320 × 240 | 1 hand, MEDIUM | 10 | 9.77 | 35.2 ms | 76.7 ms | 68.3 ms | 1 | 19.0% |
| 1280 × 720 | 1 hand, MEDIUM | 10 | 0.20 | 537.6 ms | 223.5 ms | 1108.1 ms | 51 | 18.9% |
| 640 × 480 | 1 hand, MEDIUM | 15 | 7.59 | 58.5 ms | 90.6 ms | 251.8 ms | 38 | 22.2% |
| 320 × 240 | 1 hand, MEDIUM | 5 | 5.19 | 37.0 ms | 59.3 ms | 84.6 ms | 0 | 9.0% |


At 640 × 480 with one hand and MEDIUM smoothing, the two samples achieved 6.37
and 9.58 FPS. Both mean latencies were below 150 ms, but throughput did not
sustain the proposed 10 FPS target in both samples. Asking for 15 FPS increased
skips. The 1280 × 720 repeat produced a single result under load, so its p95
is that one sample. At 320 × 240 and 5 requested FPS, the repeat skipped zero
frames and reported 59.3 ms mean browser RTT with 9.0% host CPU. This is the
most conservative verified setting for this machine. Keep one-hand mode for
ordinary use and use 320 × 240 when the 640 × 480 stream skips.
