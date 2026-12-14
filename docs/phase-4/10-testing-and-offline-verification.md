# 09 · Testing report

## Final local counts

| Suite | Cases | Result |
| --- | --- | --- |
| pytest (real MySQL and OpenCV) | 100 | 100 passed |
| Vitest | 19 | 19 passed |
| Playwright Chromium | 11 | 11 passed |
| Total | 130 | 130 passed |

The Phase 3 baseline was 81 pytest, 16 Vitest and 9 Playwright cases, so Phase 4
adds 19 backend, 3 Vitest and 2 browser cases without removing coverage.

## Backend coverage

`backend/tests/test_hand_tracking.py` covers:

- 21-point topology, fingertip indices and 21 skeleton connections.
- Coordinate preservation, malformed and non-finite rejection.
- Ambiguous handedness handling.
- Exponential smoothing, reset and per-hand isolation.
- Tracking-ID continuity, expiry, preference and availability.
- Searching → tracking → lost → tracking/error state transitions.
- Model metadata, hash verification, missing and tampered assets.
- Capabilities without eager MediaPipe initialization.
- Mocked inference state, loss and reacquisition, timestamp monotonicity and
  native disposal.
- **Real MediaPipe inference** against the licensed `right_hands.jpg` fixture
  and its left-hand counterpart. Tests check sidedness at two resolutions,
  finite 21-point output, blank frames, loss and increasing timestamps.

Existing `test_vision.py` still covers all six OpenCV modes, invalid data,
configuration bounds, binary framing, correlate/timeout behavior, connection
and rate limits, exclusive hand configuration, cleanup and OpenAPI. System
tests cover the extended status payload.

## Frontend coverage

Vitest adds overlay topology, drawing, labels, fingertip markers, clearing and
non-finite guards. Playwright draws the public hand image into a simulated
camera stream. Actual JPEG transport and MediaPipe inference paint the overlay.
The test changes settings, removes and restores the hand, verifies the overlay
clears and repaints, disables tracking while OpenCV remains active, and stops
camera capture.

The existing Playwright cases continue to verify fake-camera lifecycle,
six-mode OpenCV output, offline operation, one-frame-in-flight backpressure,
bounded reconnect, navigation cleanup and loopback-only requests.

## Static checks and audits

| Check | Result |
| --- | --- |
| Ruff | passed |
| Django `check` | no issues |
| `makemigrations --check --dry-run` | no changes |
| `migrate --check` | current |
| OpenAPI `spectacular --validate --fail-on-warn` | passed |
| ESLint | passed |
| TypeScript | passed |
| Vite production build | passed |
| `pip-audit --strict` | no known vulnerabilities |
| `npm audit` | 0 vulnerabilities |

## Explicit distinctions

- Real inference was executed against a licensed static fixture and the pinned
  model.
- Synthetic landmark payloads test serialization/smoothing/state logic.
- Chromium's simulated hand feed verifies actual inference, model metadata and
  overlay pixels. The Phase 3 fake device continues covering camera lifecycle.
- Physical webcam hand tracking and user-perceived FPS remain pending an
  explicit browser camera grant. No fake-camera result is presented as physical
  acceptance.

An additional local pipeline check pointed `MEDIAPIPE_MODEL_PATH` at an absent path. The hand section returned `model_missing` with an empty hand list, and the response still contained a valid OpenCV JPEG. Both model checksums, 26 applied migrations, and the locked dependency consistency check were verified on the local Windows stack.
