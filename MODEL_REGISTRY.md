# Model registry

| Model | Role | Status |
| --- | --- | --- |
| MediaPipe Hand Landmarker float16 v1 | Local 21-point hand landmarks | Verified locally; optional Phase 4 runtime. Asset excluded from Git. |
| Qwen2.5-1.5B-Instruct Q4_K_M | Local text assistant and original baseline | CPU smoke passed. Application inference starts in Phase 16. |
| Gesture classifier | Gesture controls | Planned, untrained |
| CNN | Character recognition | Planned, untrained |
| BiLSTM | Trajectory recognition | Planned, untrained |
| CRNN or BiLSTM with CTC | Continuous word recognition | Planned, untrained |
| OCR candidates | Image-to-text | Planned, unselected |

The existing GGUF is `qwen2.5-1.5b-instruct-q4_k_m.gguf` and contains 1,117,320,736 bytes. Local SHA-256 is `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`. Metadata identifies architecture qwen2, file type 15 (Q4_K_M), quantization version 2, 28 blocks and 32,768 token context. The local SHA-256 matches the [official Qwen artifact](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/main/qwen2.5-1.5b-instruct-q4_k_m.gguf), listed under Apache-2.0. See the [local compatibility report](docs/phase-1/02-qwen-compatibility-report.md).

The Phase 4 hand model is the official `hand_landmarker/float16/1/hand_landmarker.task` (Apache-2.0), 7,819,105 bytes, SHA-256 `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`. It is not registered in MySQL, is excluded from Git and is installed explicitly with `scripts/setup_hand_model.py`. See [the model report](docs/phase-4/03-mediapipe-model-and-runtime.md).

A Phase 2 data migration registers the Qwen baseline by basename and digest. Historical CPU smoke and verified metadata are separate from application integration, activation, evaluation and training flags. The checkpoint remains external to managed asset storage.
