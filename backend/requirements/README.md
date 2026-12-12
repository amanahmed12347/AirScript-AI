# Dependency groups

- `core.in` and `core.lock` cover the application. `dev.in` and `dev.lock` add test and audit tools.
- `cv.in`, `ml.in`, `ocr.in`, `local-ai.in`, and `llm-training.in` are candidates for separate environments. Resolve and lock a group for its target platform when its phase begins.
- `qwen-smoke.in` is the Windows x64 CPython 3.12 compatibility test environment.
