# 08 · API and WebSocket verification

| Check | Observed result |
| --- | --- |
| /api/v1/health/live/ | HTTP 200 with MySQL running or stopped |
| /api/v1/health/ready/ | HTTP 200 on connection, HTTP 503 during genuine service outage |
| /api/v1/system/status/ | HTTP 200 with sanitized version, runtime and dependency states |
| /api/schema/ | Validated with drf-spectacular; readiness documents 200 and 503 |
| /api/docs/ | Chrome rendered Swagger and endpoint rows with local assets |
| /ws/system/status/ | Chrome connected through Vite, received the system.status event and close code 1000 |
| Origin validation | Automated ASGI tests rejected unknown host, wrong local port and absent origin |

See [API_CONTRACTS.md](../../API_CONTRACTS.md) for response shape and versioning.
