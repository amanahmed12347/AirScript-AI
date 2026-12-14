# Technology stack

| Package | Role | Licensing and compatibility reference |
| --- | --- | --- |
| CPython 3.12.16 and uv 0.13.15 | Dedicated backend environment and lock generation | [Python](https://docs.python.org/3/license.html), [uv](https://github.com/astral-sh/uv) |
| Django 5.2.20 and Django REST Framework 3.18.3 | LTS backend and versioned JSON REST | BSD family. [Django 5.2](https://docs.djangoproject.com/en/5.2/), [DRF](https://www.django-rest-framework.org/) |
| Channels 4.3.2 and Daphne 4.2.3 | ASGI WebSocket and development server | BSD family. [Channels](https://channels.readthedocs.io/en/stable/installation.html), [Daphne](https://github.com/django/daphne) |
| django-environ 0.14.0 and django-cors-headers 4.9.0 | Environment parsing and explicit CORS | [django-environ](https://pypi.org/project/django-environ/), [django-cors-headers](https://pypi.org/project/django-cors-headers/) |
| drf-spectacular 0.30.0 and sidecar 2026.10.1 | OpenAPI and offline Swagger | [OpenAPI and sidecar](https://drf-spectacular.readthedocs.io/en/latest/readme.html) |
| MySQL 8.4.10 and mysqlclient 2.3.2 | MySQL ORM driver with Windows wheel and Linux source build | GPL family. [MySQL](https://dev.mysql.com/doc/refman/8.4/en/windows-install-archive.html), [mysqlclient](https://pypi.org/project/mysqlclient/) |
| HTTPX 0.29.0 | Future provider transport | BSD. [HTTPX](https://pypi.org/project/httpx/) |
| React, React Router, Vite, TypeScript | Client workspace, routing, build and typing | MIT or Apache-2.0. [React](https://react.dev/), [Router](https://reactrouter.com/start/declarative/installation), [Vite](https://vite.dev/guide/), [TypeScript](https://www.typescriptlang.org/) |
| Tailwind, shadcn/ui, Lucide, Inter Variable | Semantic theme, local Button source, icons and font | MIT, ISC or OFL-1.1. [Tailwind](https://tailwindcss.com/docs/installation/using-vite), [shadcn/ui](https://ui.shadcn.com/docs/installation/vite), [Lucide](https://lucide.dev/guide/packages/lucide-react), [Inter](https://fontsource.org/fonts/inter) |
| TanStack Query, Axios, CVA, clsx, tailwind-merge | Cache, API transport and shadcn styling utilities | [Query](https://tanstack.com/query/latest/docs/framework/react/installation), [Axios](https://axios-http.com/docs/intro), [CVA](https://cva.style/docs), [clsx](https://github.com/lukeed/clsx), [tailwind-merge](https://github.com/dcastil/tailwind-merge) |
| pytest, pytest-django, pytest-asyncio, Ruff, pip-audit | Unit/integration tests, lint and audit | [pytest](https://docs.pytest.org/), [pytest-django](https://pytest-django.readthedocs.io/), [Ruff](https://docs.astral.sh/ruff/), [pip-audit](https://pypi.org/project/pip-audit/) |
| Vitest, React Testing Library, Playwright, ESLint, Prettier | Frontend tests, browser evidence, lint and formatting | [Vitest](https://vitest.dev/guide/), [Testing Library](https://testing-library.com/docs/react-testing-library/intro/), [Playwright](https://playwright.dev/docs/intro), [ESLint](https://eslint.org/docs/latest/use/getting-started), [Prettier](https://prettier.io/docs/install) |
| llama-cpp-python 0.3.19 | Isolated local CPU inference compatibility | [llama-cpp-python](https://llama-cpp-python.readthedocs.io/en/latest/) |

Python and npm lockfiles are authoritative for exact versions, artifacts and transitive resolution. Frontend uses Node 24 LTS. The compatibility report distinguishes installed components from later candidates. Django Filter, Zustand, React Hook Form, Zod, Sonner, Recharts, react-webcam, React Konva, TanStack Table, react-dropzone, date-fns and react-resizable-panels enter with their features.

CV and ML groups reserve OpenCV, MediaPipe, NumPy, SciPy, Pillow, PyTorch, Torchvision, Scikit-learn, Pandas, Albumentations, TensorBoard, Matplotlib and Datasets. Evaluate Tesseract/Pytesseract, PaddleOCR and TrOCR in separate OCR environments. Evaluate PEFT, Transformers, Accelerate, Safetensors, bitsandbytes and dictionary methods in their phases. External free providers are planned. Redis, Celery and Docker remain candidates.

## Phase 2 library decisions

Reused the locked Django, DRF, Channels, mysqlclient, drf-spectacular and pytest stack. No dependency versions changed. Static list paging needed no django-filter integration. Lightweight pytest fixtures were enough for the relational fixtures, so factory-boy and Faker were deferred. No ML or OCR runtime was installed.

## Phase 3 dependencies

The Python locks add opencv-python-headless 5.1.0.95, NumPy 2.5.5 and Pillow 13.0.0. Vite and React use native browser camera, canvas and WebSocket APIs, so npm lockfiles are unchanged. [Dependency decisions](docs/phase-3/02-dependency-compatibility.md)

## Phase 4 dependencies

The locked Python environment replaces headless OpenCV with opencv-contrib-python 5.1.0.95 and adds MediaPipe 1.4.0 (Apache-2.0) with its pinned transitive dependencies. NumPy 2.5.5 and Pillow 13.0.0 remain. Hand Landmarker uses the MediaPipe Tasks API, the official float16 model and CPU `VIDEO` mode. No JavaScript dependency was added; the overlay uses the existing Canvas 2D API. [Dependency decisions](docs/phase-4/02-dependency-compatibility.md)
