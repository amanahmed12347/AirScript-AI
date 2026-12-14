# AirScript AI

AirScript AI is a local-first workspace for air handwriting and OCR. Phase 1 ships the React workspace, Django REST and Channels, MySQL readiness, offline Swagger and an isolated Qwen compatibility test. Phase 2 adds MySQL workspace persistence, session metadata and workspace settings. See [Architecture](ARCHITECTURE.md) and the [roadmap](PROJECT_TRACKER.md).

## Project at a glance

- **Purpose:** Build a local-first workspace for air handwriting and optical character recognition (OCR).
- **Implemented in this repository:** A React workspace, Django REST APIs and Channels, MySQL persistence for session metadata and settings, and a camera workspace that sends selected frames to local OpenCV when processing is enabled.
- **Verification:** The repository includes setup and verification scripts, offline API documentation, and an isolated local Qwen compatibility test. See the [vision pipeline](VISION_PIPELINE.md), [verification guide](#verification), and [roadmap](PROJECT_TRACKER.md) for recognition milestones.

## Windows setup

Use PowerShell 7, Node.js 24 LTS, uv, Python 3.12.16, and MySQL 8.4. Run from the repository root.

```powershell
pwsh -NoProfile -File scripts/Setup.ps1
```

Set up the MySQL application and test schemas with [the SQL template](scripts/mysql/bootstrap.example.sql) as an administrator. Replace the indicated example passwords with unique local passwords. Put the application connection values in the ignored `.env` file. For tests, set `MYSQL_TEST_PASSWORD` in your terminal or in `.env`, with the optional `MYSQL_TEST_USER` if your restricted test account uses a different name.

The verified Windows workspace uses an isolated MySQL ZIP installation and a separate data directory under `.local`. Run `pwsh -NoProfile -File scripts/Start-MySql.ps1` if its project database is stopped. For a fresh ZIP setup follow [MySQL's installation guide](https://dev.mysql.com/doc/refman/8.4/en/windows-install-archive.html) and use `.local/mysql-data` as the initialized data directory. A preexisting compatible MySQL service can be used through the same environment settings.

```powershell
pwsh -NoProfile -File scripts/Migrate.ps1
pwsh -NoProfile -File scripts/Start-Backend.ps1
# In a second terminal
pwsh -NoProfile -File scripts/Start-Frontend.ps1
```

Open [AirScript](http://127.0.0.1:5173) or [Swagger](http://127.0.0.1:8000/api/docs/). Use `Start-Frontend.ps1 -Port 5174` if needed and allow the matching origin in `DJANGO_WEBSOCKET_ORIGINS`. This workspace was verified on 5174 because another process already used 5173.

Set `QWEN_MODEL_PATH` to the original GGUF in `.env` if available. The Qwen dependency audit and smoke test scope are documented in the [Qwen report](docs/phase-1/02-qwen-compatibility-report.md). The optional smoke test uses a separate CPU-only environment. The Windows wheel lock applies to CPython 3.12 x64.

```powershell
pwsh -NoProfile -File scripts/Test-Qwen.ps1 -Install -RecordEvidence
```

For alternate file locations pass `-ModelPath`. The workspace reads local smoke results when `QWEN_SMOKE_EVIDENCE=.local/qwen-smoke-verified.json` is set.

## Verification

Run `pwsh -NoProfile -File scripts/Verify-Foundation.ps1`. Add `-Audit` with network access. Add `-Browser` while both servers run and Chrome is installed. If you use 5174, set `$env:AIRSCRIPT_BASE_URL='http://127.0.0.1:5174'` before the browser run.

On Linux, install MySQL development headers for mysqlclient, create a Python 3.12.16 venv, and use `uv pip sync --require-hashes backend/requirements/dev.lock`. Run `python backend/manage.py migrate`, then `python backend/manage.py runserver 127.0.0.1:8000`. In `frontend` run `npm ci` and `npm run dev`. See the [Phase 1 report](docs/phase-1/12-phase-1-completion-report.md).

## Phase 2 persistence

Apply migrations before opening Air Writing or Settings. Use Air Writing to create and review session metadata, and Settings to save writing preferences. The application has a single loopback workspace. See the [Phase 2 reports](docs/phase-2/README.md), [schema](DATABASE_SCHEMA.md) and [storage policy](STORAGE_POLICY.md).

## Phase 3 camera workspace

Run the usual MySQL, backend and frontend commands above after updating the Python environment with the locked requirements. Open Air Writing and click **Start camera**. Grant browser camera permission, then choose a device or preset. **Enable processing** sends selected frames to local OpenCV. **Stop camera** releases the device. The workspace never records audio or video.

See the [Phase 3 reports](docs/phase-3/README.md), [vision pipeline](VISION_PIPELINE.md) and [WebSocket protocol](WEBSOCKET_PROTOCOL.md). For optional physical acceptance, follow the [hardware steps](docs/phase-3/10-offline-and-hardware-verification.md).

## Phase 4 hand tracking

Hand tracking is optional and CPU-only. Install the pinned MediaPipe model once with `.venv/Scripts/python.exe scripts/setup_hand_model.py`, then enable **Hand tracking** in Air Writing after starting the camera and processing. A 21-point skeleton, index tip (#4) and thumb tip (#8) draw over the processed preview with LEFT/RIGHT/AUTO preference, one or two hands and OFF/LOW/MEDIUM/HIGH smoothing. Startup never downloads weights and no landmarks are persisted.

See the [Phase 4 reports](docs/phase-4/README.md), [hand tracking guide](HAND_TRACKING.md) and [landmark schema](LANDMARK_SCHEMA.md). Physical webcam acceptance remains pending.
