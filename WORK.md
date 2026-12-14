# Work log

## 2026-12-13 · Phase 1

1. Inspected the project directory, host, software and existing GGUF. Recorded its original hash.
2. Initialized Git and established the Phase 0 planning baseline. Created and verified the private GitHub main checkpoint.
3. Set up uv, Python 3.12.16, pinned foundation dependencies and an isolated MySQL installation with scoped credentials.
4. Copied the getdesign.md public Markdown preview locally and applied its design principles to the original AirScript design.
5. Implemented the Django service APIs, ASGI, offline Swagger, React workspace, test suites and CI configuration.
6. Ran a Qwen CPU smoke test and recorded the result and memory usage. Verified application and test-schema behavior independently.

7. Reproduced and fixed one hosted test failure caused by inherited local configuration. Verified both hosted CI jobs and the published phase checkpoint.
8. Reproduced a local status request pausing on a browser offline event, fixed the local query mode, and reran checks against the development and production builds.

The [Phase 1 verification index](docs/phase-1/README.md) records results and open items.

## 2026-12-13 · Phase 2

- Reverified the 27-case Phase 1 baseline and branched from verified main.
- Designed and implemented 17 metadata models in 11 apps, with 12 additive migrations.
- Integrated loopback-only session metadata and settings with local CSRF, bounded JSON, and React persistence.
- Verified fresh and existing MySQL schemas, preserved the Qwen file, and recorded results in the [Phase 2 reports](docs/phase-2/README.md).

The implementation checkpoint passed both hosted jobs. The five Playwright cases also passed on the production build. [Phase 2 CI](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49112304633)

## 2026-12-14 · Phase 3

Reverified Phase 2 and branched from its release. Added explicit camera resource ownership, locked headless OpenCV, and connected binary frame processing to the existing Air Writing workspace. The Windows integrated webcam was detected without opening it. Synthetic browser tests exercise the local pipeline. [Phase 3 reports](docs/phase-3/README.md)

Completed the five-minute synthetic benchmark and ran 106 local tests. All browser cases also passed on the production build. Published the Phase 3 branch and verified both hosted jobs. [CI run](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49239433273)

## 2026-12-14 - Phase 4

Reverified the Phase 3 baseline and branched as `phase-4/mediapipe-hand-tracking`. Added an optional per-stream MediaPipe Hand Landmarker on the existing vision worker, a versioned 21-point schema, connection-local tracking IDs, LEFT/RIGHT/AUTO preference, one or two hands and time-aware fingertip smoothing. Extended the existing WebSocket and added a canvas skeleton overlay with diagnostics.

Verified real inference against a licensed static fixture and added synthetic browser coverage. Ran 129 local cases, static checks, the production build, both package audits and the hand benchmark. MySQL stays at 17 models and 26 migrations, and the original Qwen GGUF checksum is unchanged. Physical webcam acceptance remains pending. [Phase 4 reports](docs/phase-4/README.md)
