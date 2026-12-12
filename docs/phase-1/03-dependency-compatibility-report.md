# 03 · Dependency compatibility

Python 3.12.16 and Node 24.24.0 were selected. Django 5.2.20 is an LTS security patch and the installed services/tests validated the Windows drivers and the React toolchain. Python discovery found no usable preinstalled interpreter. A workspace-local uv installed CPython and created `.venv`. Compiled hashes in core.lock and dev.lock were generated using `uv pip compile --universal --generate-hashes`. Setup uses `uv pip sync --require-hashes --only-binary :all:` on Windows and `npm ci` with package-lock.json. Linux CI installs mysqlclient native build libraries.

The [official MediaPipe Windows setup](https://developers.google.com/edge/mediapipe/solutions/setup_python), [OpenCV distributions](https://pypi.org/project/opencv-python/) and [PyTorch CPU selector](https://pytorch.org/get-started/locally/) support evaluating Windows x64 and Python 3.12. Shared package constraints and actual camera, CUDA and OCR workloads remain feature-phase checks. Qwen was verified with the pinned CPU wheel in its own environment.

See [TECH_STACK.md](../../TECH_STACK.md), the [Python group guide](../../backend/requirements/README.md) and [frontend lockfile](../../frontend/package-lock.json) for dependencies, official references and exact versions. Future groups remain uninstalled.
