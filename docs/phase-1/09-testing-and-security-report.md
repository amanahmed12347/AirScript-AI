# 09 · Testing and security

| Command or check | Result |
| --- | --- |
| `python -m ruff check backend scripts` | Passed |
| `python backend/manage.py check` | No issues |
| `python backend/manage.py spectacular --validate --fail-on-warn --file .local/schema.yaml` | Passed after defining the shared service state enum |
| `pwsh -NoProfile -File scripts/Test-Backend.ps1` | 17 passed, including three real MySQL tests |
| `npm run typecheck`, `npm run lint` | Passed |
| `npm test` | 7 passed |
| `npm run test:e2e` with base URL on port 5174 | 3 passed |
| `npm run build` | Production build passed |
| `python -m pip_audit --strict` | No known vulnerabilities reported |
| `npm audit` | 0 vulnerabilities reported |
| `pip-audit --strict --path .local/qwen-venv/Lib/site-packages` | One unique advisory, PYSEC-2026-2447, for DiskCache 5.6.3, reported twice by the auditor. No fix version listed. |
| Git staged file and secret review | Reviewed tracked paths and secret patterns. Local configuration, model and design reference excluded. |

Count is 27 automated cases across the three distinct suites. A browser timing test initially timed out while simulating a request failure. It passed after the browser fixture explicitly gated the first response and returned HTTP 502. The three browser cases also passed on the production preview. Actual Django and MySQL outages and the Qwen run were exercised separately. The isolated Qwen smoke script used no disk cache. [DiskCache advisory](https://osv.dev/vulnerability/PYSEC-2026-2447)
