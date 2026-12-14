# 01 · Baseline verification

Phase 4 started from Phase 3 checkpoint `1b919d34aacb8d14ca8bbffc06e7ad46b61ec9f1` and
remote main `0920930c6346c0921bdd6cb034cb9e5d5c2247fe` (README-only commit). The
phase branch is `phase-4/mediapipe-hand-tracking`.

## Retained Phase 3 baseline

The Phase 3 completion report records 81 pytest, 16 Vitest and 9 Playwright
cases, six OpenCV modes, MySQL readiness, Qwen checksum preservation and a
successful production build. Before Phase 4 code was added, this session reran
the full verification suite against the Phase 3 checkpoint:

| Check | Observed |
| --- | --- |
| `python -m pytest -q` | 81 passed on MySQL |
| `npm test -- --run` | 16 passed |
| `npm run test:e2e` | 9 passed |
| Vite production build | passed |
| MySQL `127.0.0.1:3306` | reachable |
| Migrations | 26 existing migrations; `makemigrations --check --dry-run` reported no changes |
| Qwen GGUF | 1,117,320,736 bytes; SHA-256 preserved |
| Python runtime | CPython 3.12.16; OpenCV 5.1.0.95, NumPy 2.5.5, Pillow 13.0.0 |

The first baseline pytest invocation exposed a pre-existing command-line path
problem in `test_production_rejects_missing_secret` when run from the repository
root. Running the locked suite from `backend/` passed all 81 cases; the same
suite continued to pass from `backend/` after Phase 4 changes.

## Phase 4 environment additions

The pinned MediaPipe runtime and model are outside Git. MediaPipe 1.4.0 was
already importable in the project `.venv`; the official `hand_landmarker.task`
was placed at `model_weights/mediapipe/hand_landmarker.task` and verified before
implementation. The model is never downloaded by application startup. See
[03 · model and runtime](03-mediapipe-model-and-runtime.md).

## Baseline conclusion

Phase 1–3 behavior, the six OpenCV modes, loopback WebSocket bounds, MySQL
persistence and the original Qwen GGUF remained the baseline. Phase 4 adds
optional hand tracking without changing the existing database schema.
