# 08 · Security and privacy

Camera access requests video only. The app has no recorder, file upload, frame persistence or external provider request for vision. JPEG samples and processed images occupy bounded memory and only travel over the local socket. The browser uses a canvas and releases ImageBitmap objects. Private camera footage and real-camera screenshots must stay outside Git.

Daphne limits frame and message sizes. Vision bounds ingress messages, connection count, client rate, worker capacity, control size and decoded dimensions. Unsupported or malformed inputs receive sanitized error codes. Phase 2 CSRF, scoped MySQL settings and persistence remain intact. The optional isolated Qwen DiskCache advisory remains separate. [DiskCache advisory](https://osv.dev/vulnerability/PYSEC-2026-2447)
