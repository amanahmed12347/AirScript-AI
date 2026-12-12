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
