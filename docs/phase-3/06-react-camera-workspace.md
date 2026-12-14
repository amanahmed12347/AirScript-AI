# 06 · React camera workspace

Air Writing has a live preview, camera selector, capture presets, visual mirroring, and a separate processed canvas with six mode choices and 5/10/15 FPS controls. It reports measured preview, sent and processed rates, server and round-trip latency, processed and skipped counts, and connection state. It stacks the panels on narrow screens and follows the original dark and light tokens. The writing session panel and preferences remain available.

A camera request starts only after pressing Start camera. Processing starts only after pressing Enable processing. The workspace handles permission and device errors, and reconnects only while processing remains enabled. [Camera architecture](03-camera-architecture.md)
