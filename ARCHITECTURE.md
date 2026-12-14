# Architecture

```mermaid
flowchart LR
    Browser[React workspace] --> Proxy[Vite local proxy]
    Proxy -->|REST and ASGI WebSocket| Django[Django REST and Channels]
    Django -->|mysqlclient| MySQL[(MySQL and InnoDB)]
    Django -->|availability probe| GGUF[Local GGUF file]
    Django -->|filesystem storage backend| Storage[Private filesystem]
    Smoke[Isolated CPU smoke process] --> GGUF
```

Django starts without vision, OCR or Qwen. Liveness uses process availability. Readiness executes a MySQL query. The WebSocket sends one diagnostic message; production does not configure a process-local channel layer. Production static files should be served by the deployment at /static/ after collectstatic. Bind development listeners to loopback.

```mermaid
flowchart LR
    Camera[Camera] --> Vision[OpenCV and MediaPipe]
    Vision --> Trajectories[Trajectories and gestures]
    Trajectories --> Torch[Custom PyTorch recognition]
    Image[Camera or upload] --> OCR[OCR benchmark winner]
    Torch --> Text[Recognized text]
    OCR --> Text
    Text --> Router[Consent-aware provider router]
    Router --> Qwen[Local Qwen]
    Router --> External[Explicitly enabled free online provider]
    Router --> Fallback[Local dictionary or raw text]
```

The second diagram describes later phases. Core recognition operates independently of correction. Future modes are automatic, online-only and offline-only. Automatic can use an explicitly enabled free provider with consent, then fall back to Qwen and dictionary or raw text. Never upload camera frames or training samples automatically. Store large private assets under controlled filesystem roots with MySQL metadata. Run long jobs in a separate worker. Evaluate Windows-compatible worker approaches before selecting any broker.

## Phase 2 persistence

MySQL stores ownership, session data, snapshots, provenance, document text and local settings. Transactional domain services enforce session and job lifecycles and snapshot publication. Local REST endpoints expose session metadata and non-sensitive preferences. Media and model bytes stay in private storage. See the [database schema](DATABASE_SCHEMA.md), [entity diagram](docs/phase-2/03-entity-relationship-diagram.md) and [storage policy](STORAGE_POLICY.md).

## Phase 3 vision

The browser owns the webcam and forwards bounded JPEG samples to local Django. Pillow checks headers, OpenCV processes frames on one worker, and React draws the JPEG response. The diagnostic pipeline is transient and independent of MySQL persistence. [Vision pipeline](VISION_PIPELINE.md)

## Phase 4 hand tracking

The same worker optionally runs one stateful MediaPipe Hand Landmarker per vision WebSocket on the unmirrored decoded frame. The browser receives a versioned 21-point payload after the JPEG and draws a separate aligned canvas overlay. Tracking is exclusive across loopback connections, CPU-only and transient; no landmark data enters MySQL. A verified pinned model is required and loaded lazily. [Hand tracking](HAND_TRACKING.md), [landmark schema](LANDMARK_SCHEMA.md)
