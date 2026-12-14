# 08 · Security and privacy

## Data flow

Camera frames are captured only after explicit **Start camera** and **Enable
processing** / **Enable hand tracking** actions. Frames exist transiently in
browser memory, the loopback WebSocket, the OpenCV worker and MediaPipe. No
frame, landmark stream or derived hand identity is persisted to MySQL, browser
storage, application storage or Git. There are no new database rows or
migrations in Phase 4.

## Local-only boundary

- The vision endpoint remains loopback-only with same-origin/host checks and a
  bounded two-connection limit.
- Hand tracking is exclusive across the workspace, so one stream cannot force
  another to share a temporal model.
- The model and runtime do not require network access after installation.
- No external analytics or AI provider receives frames.
- Model installation is an explicit developer action. Application startup is
  offline and never downloads weights.

## Model integrity

`hand_asset.py` pins the official source, size and SHA-256. The model must match
both size and digest before native creation. The file is excluded from Git and
is stored under `model_weights/mediapipe/` outside the database. A mismatch
produces `model_invalid`; absence produces `model_missing`. Neither path exposes
private filesystem paths in the API.

## Input and worker bounds

Existing limits remain: 512 KiB JPEG, 1280 × 720, 2 KiB control messages,
bounded input queue, rate limits, one in-flight frame, one worker slot and a
1.5 s worker timeout. Hand inference uses the same worker and cannot allocate a
second unbounded thread pool. On WebSocket disconnect the consumer submits
explicit stream disposal to the worker.

## Identity and biology

The feature detects 21 geometric landmarks and a coarse MediaPipe handedness
label. It does not perform face recognition, identity recognition, emotion
inference, gesture classification, handwriting recognition or biometric
authentication. Tracking IDs are temporary connection-local integers and are
never stored.

## Remaining risks

- Physical-camera acceptance is pending; tests use synthetic video and static
  licensed fixtures.
- MediaPipe is a native binary dependency and should be updated only with a
  new pinned lock, checksum and regression run.
- The original isolated Qwen DiskCache advisory remains unrelated to this
  phase.
