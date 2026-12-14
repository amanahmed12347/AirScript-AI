# 06 · Fingertip tracking and smoothing

The thumb, index, middle, ring and little fingertips use the standard
MediaPipe indices 4, 8, 12, 16 and 20. Filtering runs per connection, hand ID
and fingertip. The raw values are retained. Disappearance clears output
immediately and drops the associated smoothing state.

The time-aware exponential moving average uses time constants of 50, 100 and
200 ms for LOW, MEDIUM and HIGH. OFF passes through the current observation.
A deterministic 10 FPS sequence alternated ±0.01 normalized X about its
center for 100 samples. RMS uses the final 80 samples. A separate 0.10 step
measured time from the first changed sample to 90% of the step.

| Level | RMS jitter | Time to 90% |
| --- | ---: | ---: |
| OFF | 0.01000 | 0 ms |
| LOW | 0.00762 | 100 ms |
| MEDIUM | 0.00462 | 200 ms |
| HIGH | 0.00245 | 400 ms |

The first MEDIUM sample moves approximately 63% of the step. At 640 pixels
wide, its synthetic RMS jitter is about 3.0 pixels versus 6.4 pixels with
filtering off. The fixture benchmark exercises the same filter with actual
MediaPipe output. Physical-camera jitter varies with motion and lighting.
