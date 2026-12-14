# API contracts

## Service diagnostics

| Method and path | Success | Alternate |
| --- | --- | --- |
| GET /api/v1/health/live/ | 200 and status available | Database-independent |
| GET /api/v1/health/ready/ | 200 and status available | 503 and status unavailable |
| GET /api/v1/system/status/ | 200 with version, phase, execution, and named service states | Reports individual dependency failures |
| GET /api/schema/ | OpenAPI schema | Select JSON or YAML through Accept |
| GET /api/docs/ | Swagger with local JavaScript and CSS | Served through the same origin as the API |
| WS /ws/system/status/ | One JSON system.status event with backend and version, then close 1000 | Unlisted or missing Origin rejected |

Named states are available, unavailable, not_configured, not_implemented and not_verified. The Qwen file probe validates the GGUF signature. Application inference status is separate from the isolated smoke result. The API omits model paths, credentials and database exception details. Planned APIs for capture, OCR, datasets, training and history are governed by the roadmap.

## Phase 2 persistence

| Method | Path | Success |
| --- | --- | --- |
| GET | /api/v1/sessions/ | 200 with count, next, previous and a list of 20 or fewer session metadata objects |
| POST | /api/v1/sessions/ | 201 for a title of 1–160 characters |
| GET | /api/v1/sessions/{public_id}/ | 200 with public_id, title, status and lifecycle timestamps |
| GET | /api/v1/preferences/ | 200 with local preferences |
| PATCH | /api/v1/preferences/ | 200 with saved preferences. Theme, hand, camera preference, thickness, recognition mode, correction toggle and retention are writable. Provider and AI mode are read-only in this phase. |

Successful GET requests set a SameSite CSRF cookie. Same-origin writes require X-CSRFToken and an Origin equal to the request origin. Clients get 400 for bad data, 403 for access/CSRF denial, 404 for absent IDs, 413 for oversized JSON, and 503 for a database outage. No persistence API uses a public asset key or returns raw recognized text.

## Planned resource routes

| Planned resource | Proposed contract |
| --- | --- |
| `/api/v1/gestures/` | GET paged gesture events for an authorized session UUID. Include label, timing and applied action. |
| `/api/v1/recognition/` | GET paged results for an authorized session UUID. Future acceptance records a decision while retaining original output. |
| `/api/v1/ocr/` | POST an authorized image UUID for processing. GET a scoped OCR result and job state. |
| `/api/v1/datasets/` | GET and POST authorized dataset metadata. Use a separate publish operation for validated split assignments and version manifests. |
| `/api/v1/training/` | GET scoped jobs and paged metrics. POST a job against a published dataset version; cancel through an explicit action. |
| `/api/v1/models/` | GET sanitized model version metadata. Use a separate authorized activation action once supported. |
| `/api/v1/ai/` | POST a correction for a recognized result or document. Require per-request consent before online processing. |
| `/api/v1/documents/` | GET, POST and PATCH scoped document text and metadata. Use an expected revision for updates. |

Each planned route requires a verified workspace scope before reading or mutating data. Mutable resources should expose public UUIDs and paginated lists. Phase 2 implements none of these planned routes.

## Phase 3 vision

GET `/api/v1/vision/capabilities/` reports loaded OpenCV availability, supported modes, resolutions, rates, byte limit and protocol version. System status includes `opencv`, `camera_processing` and `mediapipe`. The older `computer_vision` field remains and reports the current vision runtime. The independent `/ws/vision/frames/` endpoint uses binary JPEGs. [WebSocket protocol](WEBSOCKET_PROTOCOL.md)

## Phase 4 hand tracking

GET `/api/v1/vision/capabilities/` adds a `hand_tracking` object: `enabled`, `supported`, `mediapipe_available`, `model_present`, `model_verified`, `runtime_verified`, `inference_verified`, `max_hands`, `preferred_hands`, `smoothing_levels`, `landmark_count` and `landmark_schema_version`. System status adds `hand_tracking`, `hand_tracking_model`, `hand_tracking_inference` and `hand_tracking_landmark_schema`. No new REST write route or database row was added. Hand settings and landmarks travel only over the existing loopback WebSocket. [Hand tracking](HAND_TRACKING.md), [landmark schema](LANDMARK_SCHEMA.md)
