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

## Interpretation

- These are native model and full-frame timings, not browser round-trip values.
- The earlier Phase 3 full-pipeline benchmark remains the reference for network
  and browser latency; hand tracking adds `inference_ms` to the same bounded
  request path.
- The transparent browser E2E suite exercises real inference on synthetic video
  but no hand is guaranteed in Chromium's fake stream, so the benchmark uses a
  licensed static fixture.
- A physical webcam acceptance run is still required before claiming a
  user-perceived frame rate on the integrated camera.

Raw output is retained locally for audit and can be regenerated with the
command above.
