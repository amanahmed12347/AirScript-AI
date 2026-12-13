# 10 · Testing and security

| Check | Result |
| --- | --- |
| Phase 1 baseline | 17 pytest, 7 Vitest and 3 Playwright cases passed before implementation |
| Phase 2 full regression | 62 passed (50 pytest, 7 Vitest and 5 Playwright) |
| Migrations and integrity | Existing and fresh MySQL schemas, selected isolated reversal, real checks, foreign keys, uniqueness, rollback and Unicode |
| Schema and static checks | Ruff, Django system check, migration drift, OpenAPI validation, TypeScript, ESLint and Vite production build |
| Persistence and outage | Live MySQL shutdown produced health liveness HTTP 200 and readiness, sessions and preferences HTTP 503; the exact synthetic Unicode session survived both MySQL and Django restarts. |
| Browser | Real preference persistence, session records and empty state; simulated database error surfaced with retry; loopback-only diagnostics, offline preference save and refresh, with all five cases repeated on production preview |
| Backend dependency audit | No known vulnerabilities |
| Frontend dependency audit | 0 vulnerabilities |
| Isolated Qwen dependency audit | One unique DiskCache advisory, PYSEC-2026-2447, reported twice with no fix version listed |

Representative performance was a median of 19.54 ms for count plus a 20-row ORM page across 25 warm trials with 75 synthetic rows added in a rolled-back transaction. Each trial used two SQL queries. This measurement describes the development machine and fixture.

Before the final rerun, frontend preference writes were rejected because the Vite shorthand rewrote the Host. Preserving the browser-facing Host fixed the origin validation while retaining CSRF. Backend test failures also exposed a stale training-job object and an expected delete error that needed its own transaction savepoint. The Qwen file was compared by SHA-256 without loading it. [DiskCache advisory](https://osv.dev/vulnerability/PYSEC-2026-2447)
