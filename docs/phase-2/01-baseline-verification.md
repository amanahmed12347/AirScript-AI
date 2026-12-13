# 01 · Baseline verification

Local and remote main were at `70edaf8bd41b47255da0d2b5cac6be28bbe043b5`, with a clean working tree. Phase 2 branches from that exact main checkpoint. Windows x64 reported 8,462,028,800 bytes RAM. Python 3.12.16, Node 24.24.0 and npm 11.21.3 were present.

MySQL, Django and Vite were stopped at inspection. Restarted the existing services and verified loopback listeners on 3306, 8000 and 5174. MySQL reported 8.4.10, InnoDB and utf8mb4. All 14 prior migrations were applied and `migrate --check` succeeded. Phase 1 health, readiness, system status, schema, Swagger and frontend each returned HTTP 200.

The baseline passed 17 pytest cases, 7 Vitest cases, a production build and all 3 Playwright cases, including the proxied WebSocket handshake and offline refresh. Concurrent cold starts initially timed out on this host. The sequential rerun passed. The GGUF SHA-256 was `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`.
