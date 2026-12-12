# 05 · Django backend

Django 5.2.20 starts through Daphne with separate development, testing and production settings. REST responses use namespace versioning. Settings read ignored environment configuration, set explicit origins and hosts, use UTC timestamps, configure CSRF middleware and prevent public URLs for the private filesystem storage backend. Production requires an explicit strong secret, a database password, hosts and WebSocket origins.

Diagnostics use structured logs with a sanitized database failure class. Liveness has no external dependencies. Readiness runs a bounded MySQL query. The schema and Swagger assets are provided by drf-spectacular and sidecar. ASGI accepts only configured WebSocket origins and sends one diagnostic message before normal closure.
