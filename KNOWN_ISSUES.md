# Known issues

- Port 5173 was in use on this host. AirScript has a verified alternate port configuration on 5174.
- getdesign.md's dedicated download action requires account sign-in. The local reference was copied from the publisher's public Markdown preview and excluded from Git under the publisher's terms.
- The isolated Qwen smoke environment includes DiskCache 5.6.3 with a known advisory. The smoke test uses no persistent cache. Review the dependency before Phase 16. [DiskCache advisory](https://osv.dev/vulnerability/PYSEC-2026-2447)
- Qwen inference in Django begins in Phase 16. The Phase 1 smoke inference ran in an isolated process.
- Compatibility of future vision, OCR and training stacks requires isolated feature-phase testing.

Phase 2 retains the single-user loopback boundary. Upload content inspection, physical asset cleanup, authentication for shared use and feature-specific APIs await their respective phases. The isolated DiskCache advisory remains open. No Phase 2 inference was run.

## Phase 3

The integrated camera is detected by Windows. Physical browser acceptance requires a manual camera grant. The browser integration and benchmarks used synthetic Chromium video. The isolated Qwen advisory still applies. [Hardware acceptance steps](docs/phase-3/10-offline-and-hardware-verification.md)
