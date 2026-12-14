# 11 · GitHub and CI

The Phase 4 branch is `phase-4/mediapipe-hand-tracking`. It builds on
`0920930c6346c0921bdd6cb034cb9e5d5c2247fe`, which includes the verified Phase 3
checkpoint and a subsequent README update.

The Foundation workflow installs the hashed Python locks, checks package
consistency, explicitly retrieves and verifies the official model, and runs
MySQL and real MediaPipe inference tests on Ubuntu. It builds and tests the
production frontend with Chromium against the local Django and MySQL stack.
The frontend job also runs lint, type checks, Vitest and the production build.

[Phase 4 branch](https://github.com/amanahmed12347/AirScript-AI/tree/phase-4/mediapipe-hand-tracking)

The [initial hosted run](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49396605042) passed the frontend job and flagged two script imports under Ruff when launched from `backend/`. Commit `af6457705ea5892e9bf345644213733b836da4d7` applies the targeted import-order annotation.

The [second hosted run](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49396964451) confirmed the lint fix and exposed a MySQL settings collision. Commit `bae658c121512d9c3fb752f96372a1ae557d8894` scopes the disposable browser database settings to the browser step. The hosted pytest step keeps its test schema in the ephemeral service container for browser verification.

The [third hosted run](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49397330664) reached real inference on Ubuntu. The follow-up adds the EGL and GLES native libraries referenced by the Linux MediaPipe wheel and an explicit native CPU smoke test that reports import and initialization errors directly.

Commit `6a422882239cf46c69a4260d7d8a3185049f3b6c` passed both Foundation jobs. The backend job verified CPU initialization and a blank frame, passed all 100 pytest cases, and passed the 11 browser cases against the production build. The frontend job passed TypeScript, ESLint, 19 Vitest cases and the Vite build. [Passing Foundation run](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49397882400)
