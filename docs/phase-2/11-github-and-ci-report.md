# 11 · GitHub and CI

The Phase 2 branch starts at the verified main checkpoint `70edaf8bd41b47255da0d2b5cac6be28bbe043b5`. The existing private repository and foundation workflow cover Ruff, Django system and schema checks, MySQL-backed pytest, ESLint, TypeScript, Vitest and the production build.

Keep secrets, data, the existing Qwen file and restricted design reference outside Git. The final stable promotion uses a regular fast-forward only after the same commit passes CI. [Private repository](https://github.com/amanahmed12347/AirScript-AI) · [Phase 2 branch](https://github.com/amanahmed12347/AirScript-AI/tree/phase-2/database-architecture)

| Checkpoint | SHA |
| --- | --- |
| Schema design | 8e429d7a542b6af31f28a2fee0e270e064baf221 |
| MySQL domain and REST implementation | 87ed92e2e547f82fe35af19546812ad9f524e138 |
| React persistence and browser tests | 297afe44e2c555a8218ddc28800c61feec55c2b5 |

GitHub advertised `bcb03bfc194bc1f38f1f88c71c41f8de26795396` on `phase-2/database-architecture` after the push. Both backend and frontend Foundation jobs passed on that exact implementation checkpoint. [CI run](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49112304633)
