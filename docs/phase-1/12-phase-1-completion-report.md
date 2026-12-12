# 12 · Phase 1 completion

## Executive summary

**Phase 1 is complete.** AirScript AI 0.1.0 is a working local React and Django workspace. Django uses the verified MySQL instance for readiness and stores private assets on the local filesystem. React exposes all ten approved routes and reads real runtime status from Django. Phase 0 planning received a minimal baseline. The 25-phase roadmap is unchanged and Phase 2 awaits explicit approval.

## Verified results

| Area | Result |
| --- | --- |
| Host | Windows 11 Pro x64, Intel i7-7600U with 2 cores and 4 threads, about 8 GB RAM and 162 GB free at inspection. CPU-first. |
| Core environment | Python 3.12.16, uv 0.13.15, Django 5.2.20, Channels 4.3.2, Daphne 4.2.3, DRF 3.18.3, mysqlclient 2.3.2, Node 24.24.0, npm 11.21.3, React 19.3.1, Vite 8.4.2 and Tailwind 4.3.5. |
| Design | Original AirScript DESIGN.md, based on the publisher's public Linear Markdown preview. Direct download required sign-in. Licensed reference stays local. |
| MySQL | MySQL 8.4.10, 14 migrations, Unicode storage, InnoDB and utf8mb4, rollback, service failure and persistence after restart. |
| APIs | REST health and status endpoints, locally served Swagger and ASGI status through the Vite proxy. |
| Tests | 17 backend + 7 frontend + 3 Playwright cases passed. The same browser suite passed on the Vite production preview and a real Django outage was also verified in Chrome. |
| Quality | Ruff, Django system and schema checks, TypeScript, ESLint and production build passed. Backend pip-audit and npm audit reported zero known vulnerabilities. |
| Offline | Browser accepted only loopback, and the live dashboard, WebSocket and Swagger made zero external HTTP requests. A browser offline event preserved successful local refresh. |
| Qwen | The existing 1,117,320,736-byte GGUF matches Qwen's published SHA-256 and its local hash remained unchanged. The CPU smoke returned “I AM LEARNING PYTHON” in 8.254 s of inference and used a peak working set of 1,779,687,424 bytes. |
| Qwen audit | The isolated smoke environment reported one unique DiskCache advisory, without a fixed version listed. The smoke test used no persistent cache; the backend does not install the Qwen environment. |
| GitHub | Private AirScript-AI repository and phase branch verified. Baseline `9caa948`, backend `f80e49d`, frontend `46fb434`, CI verification `4b6043d`. Both hosted jobs passed. [Successful CI](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49030535755) |

Sources for the license, hashes, commands, package versions and verification evidence are in the [twelve-report index](README.md). See the [frontend screenshots](07-react-frontend-report.md). The Qwen audit finding is [PYSEC-2026-2447](https://osv.dev/vulnerability/PYSEC-2026-2447).

## Startup on the verified host

From the repository root, run each listener in a separate PowerShell terminal. Use the database and migration commands only if those steps are required. The phase verification preserved the existing process on port 5173.

```powershell
pwsh -NoProfile -File scripts/Start-MySql.ps1
pwsh -NoProfile -File scripts/Migrate.ps1
pwsh -NoProfile -File scripts/Start-Backend.ps1
pwsh -NoProfile -File scripts/Start-Frontend.ps1 -Port 5174
```

Open [AirScript AI](http://127.0.0.1:5174) or [Swagger](http://127.0.0.1:8000/api/docs/). The [README](../../README.md) provides fresh setup instructions.

## File inventory

- `backend/` contains Django settings, ASGI, APIs, private storage, locks and backend tests.
- `frontend/` contains the workspace, diagnostics, themes, local styling, lockfile and test suites.
- `scripts/` contains Windows setup, startup, migrations, audits and the optional smoke script.
- `.github/workflows/foundation.yml` runs foundation CI with an isolated MySQL service.
- `docs/design/`, `docs/phase-0/`, `docs/phase-1/` and the permanent root Markdown files contain the design system, roadmap, documentation, screenshots and evidence.
- `data/`, `model_weights/`, `storage/` and `reports/` establish controlled locations. The index excludes private configuration, local database files, datasets, the GGUF and the restricted design reference.

## Open items and phase readiness

The dedicated getdesign.md download requires sign-in. The saved reference is the complete public preview. The optional DiskCache advisory applies to the separate Qwen test environment. Re-evaluate inference dependencies before Phase 16. Feature-level vision, OCR, training and language integration remain scheduled on the roadmap.
