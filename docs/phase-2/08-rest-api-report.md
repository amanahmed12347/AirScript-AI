# 08 · REST API

| Method | Path | Capability |
| --- | --- | --- |
| GET | /api/v1/sessions/ | Local session metadata, newest first, 20 per page |
| POST | /api/v1/sessions/ | Create a titled metadata record |
| GET | /api/v1/sessions/{public_id}/ | Get metadata by UUID |
| GET | /api/v1/preferences/ | Read local workspace preferences and issue CSRF cookie |
| PATCH | /api/v1/preferences/ | Update supported non-sensitive fields |

Both GET resources set the CSRF cookie. Writes require a same-origin Origin header and correct X-CSRFToken. Django rejects remote clients and cross-origin access, and production settings disable the unauthenticated workspace surface. JSON is limited to 16 KiB. Database unavailability produces a generic 503. Session serialization omits raw text, assets, workspace keys and numeric identifiers.

OpenAPI validation includes these operations and preserves Phase 1 endpoints. Remaining resource routes are planned in [API_CONTRACTS.md](../../API_CONTRACTS.md).
