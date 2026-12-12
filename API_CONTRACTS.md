# Phase 1 API contracts

| Method and path | Success | Alternate |
| --- | --- | --- |
| GET /api/v1/health/live/ | 200 and status available | Database-independent |
| GET /api/v1/health/ready/ | 200 and status available | 503 and status unavailable |
| GET /api/v1/system/status/ | 200 with version, phase, execution, and named service states | Reports individual dependency failures |
| GET /api/schema/ | OpenAPI schema | Select JSON or YAML through Accept |
| GET /api/docs/ | Swagger with local JavaScript and CSS | Served through the same origin as the API |
| WS /ws/system/status/ | One JSON system.status event with backend and version, then close 1000 | Unlisted or missing Origin rejected |

Named states are available, unavailable, not_configured, not_implemented and not_verified. The Qwen file probe validates the GGUF signature. Application inference status is separate from the isolated smoke result. The API omits model paths, credentials and database exception details. Planned APIs for capture, OCR, datasets, training and history are governed by the roadmap.
