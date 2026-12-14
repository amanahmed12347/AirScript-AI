# 11 · GitHub and CI

The Phase 3 branch starts from the Phase 2 stable checkpoint `9144a24019a736ac0397a0358d46e1926349f709`. Foundation CI retains the isolated MySQL service and runs synthetic JPEG and Channels tests from the backend suite. Frontend checks use mocks and require no physical camera. The Windows browser suite separately verifies the complete local transport and rendering path. [Repository](https://github.com/amanahmed12347/AirScript-AI)

| Checkpoint | Verified SHA |
| --- | --- |
| Bounded OpenCV and binary transport | `b91e2a0` |
| Camera controls and diagnostics | `d24b712` |
| Published implementation and verification | `d9029fc1c13a519644c686582f62118e7aeebf2c` |

GitHub advertised the published implementation SHA on `phase-3/webcam-opencv`. Both hosted jobs passed. [Implementation CI](https://github.com/amanahmed12347/AirScript-AI/actions/runs/49239433273)
