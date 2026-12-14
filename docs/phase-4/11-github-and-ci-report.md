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
