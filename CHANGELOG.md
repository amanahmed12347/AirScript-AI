# Changelog

## 0.4.0 - Phase 4 - 2026-12-14

- Add optional local MediaPipe Hand Landmarker tracking to Air Writing with 21 landmarks, world landmarks and fingertips.
- Add LEFT/RIGHT/AUTO preference, one or two hands, tracking states and OFF/LOW/MEDIUM/HIGH fingertip smoothing.
- Add a canvas skeleton overlay, fingertip markers, diagnostics and graceful missing or invalid model handling.
- Extend the existing vision WebSocket with backward-compatible hand configuration and optional frame metadata. Preserve MySQL schema, the six OpenCV modes and the original Qwen GGUF.

## 0.3.0 · Phase 3 · 2026-12-14

- Add explicit webcam capture and lifetime controls on Air Writing.
- Add a bounded local OpenCV WebSocket pipeline and live diagnostics.
- Preserve workspace sessions and preferences. Add synthetic tests and benchmarks.

## 0.2.0 · Phase 2 · 2026-12-13

- Add 17 MySQL domain models with schema constraints, snapshot publication and lifecycle services.
- Add local session and preference persistence APIs, and integrate them with Air Writing and Settings.
- Seed the local workspace and historical Qwen registry metadata. Preserve Phase 1 diagnostics and the original checkpoint.

## 0.1.0 · Phase 1 · 2026-12-13

- Add an offline-first foundation with Django REST, Daphne, Channels and MySQL.
- Add the React workspace, service panels, theme preferences and planned feature pages.
- Add host and Qwen compatibility reports, the AirScript design system, local setup scripts, tests and CI.
