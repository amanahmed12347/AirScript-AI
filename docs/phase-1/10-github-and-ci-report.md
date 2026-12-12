# 10 · GitHub and CI

The GitHub account and private repository were verified. No prior repository or history existed in the workspace. The repository is [AirScript-AI](https://github.com/amanahmed12347/AirScript-AI).

| Checkpoint | Git SHA | Verification |
| --- | --- | --- |
| Planning baseline | `9caa948f8279b8edf4c94a26287eb1034455c1a0` | Pushed to main and confirmed with ls-remote |
| Django/MySQL/ASGI foundation | `f80e49dc1548a7fdd2a49d822d2583711c5b14c6` | Included in the published phase branch history |
| React workspace and browser evidence | `46fb434d211e1fba1fe3621348c86e24b7189193` | Pushed to phase-1/foundation and confirmed with ls-remote |
| Production-settings test isolation | `4b6043d0225d7e650952f511ce80bd23d00c5b33` | Pushed and confirmed; both CI jobs passed |

[Foundation workflow](../../.github/workflows/foundation.yml) performs locked Linux installations, Django and schema checks, Ruff, real MySQL tests using a dedicated service container, TypeScript, ESLint, Vitest and Vite production build. It uses synthetic credentials for its ephemeral database. The first hosted backend run exposed a test that inherited local production settings. The follow-up made the test supply its own hosts, origins and database-password fixture. Backend and frontend then passed. The final browser regression also verified local refresh after an offline event. [Verified workflow run](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49030535755)
