# 11 · Offline verification

The Playwright test intercepted every browser HTTP request and blocked any host other than 127.0.0.1. It opened the live dashboard, checked MySQL readiness and the WebSocket through the proxy, switched themes and opened Swagger to confirm the OpenAPI endpoints rendered. It also simulated the browser reporting offline and verified that Refresh status still received HTTP 200 from loopback. The browser attempted zero external HTTP requests on both the development server and production preview.

Inter is bundled locally as WOFF2. Icons are rendered by the bundled Lucide package. Swagger script and CSS came from the installed sidecar, and the schema came from Django over loopback. Node installation, dependency setup and vulnerability audits used the internet. Offline testing isolated browser traffic without changing the host network. Qwen generated the synthetic response in an isolated CPU process using the original on-disk file.
