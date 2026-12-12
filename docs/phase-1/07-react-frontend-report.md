# 07 · React frontend and screenshots

The workspace uses React 19.3.1, Vite 8.4.2, TypeScript 6.0.3, Tailwind 4.3.5, a local shadcn-style Button, Lucide, React Router, TanStack Query and Axios. It includes the ten approved routes. Overview and Diagnostics read the API, Settings persists theme, and later capabilities identify their planned phase.

Playwright exercised a 1440×900 desktop, 1024×768 laptop and 390×844 narrow viewport. Reviewed the compact shell, local Inter font, navigation disclosure, semantic statuses, both themes, loading announcement and backend unavailable feedback. Desktop port 5174 was used because 5173 was occupied.

| Screenshot | View |
| --- | --- |
| [Desktop dark](screenshots/desktop-dark.png) | Live React, Django, MySQL and Qwen file status |
| [Desktop light](screenshots/desktop-light.png) | Theme toggle and live response |
| [Laptop](screenshots/laptop-dark.png) | Compact desktop workspace |
| [Narrow](screenshots/narrow-dark.png) | Stacked content and mobile navigation |
| [Loading](screenshots/loading.png) | Browser test held the request until capture |
| [Unavailable](screenshots/backend-unavailable.png) | Proxy-style HTTP 502 and a live Django shutdown produced the same screenshot |

The version and live states came from the backend. The same browser suite passed against Vite's built preview on port 4173. The loading and unavailable fixtures only controlled the request timing and failure.
