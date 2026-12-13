# Model registry

| Model | Role | Status |
| --- | --- | --- |
| Qwen2.5-1.5B-Instruct Q4_K_M | Local text assistant and original baseline | CPU smoke passed. Application inference starts in Phase 16. |
| Gesture classifier | Gesture controls | Planned, untrained |
| CNN | Character recognition | Planned, untrained |
| BiLSTM | Trajectory recognition | Planned, untrained |
| CRNN or BiLSTM with CTC | Continuous word recognition | Planned, untrained |
| OCR candidates | Image-to-text | Planned, unselected |

The existing GGUF is `qwen2.5-1.5b-instruct-q4_k_m.gguf` and contains 1,117,320,736 bytes. Local SHA-256 is `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`. Metadata identifies architecture qwen2, file type 15 (Q4_K_M), quantization version 2, 28 blocks and 32,768 token context. The local SHA-256 matches the [official Qwen artifact](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/main/qwen2.5-1.5b-instruct-q4_k_m.gguf), listed under Apache-2.0. See the [local compatibility report](docs/phase-1/02-qwen-compatibility-report.md).

A Phase 2 data migration registers the Qwen baseline by basename and digest. Historical CPU smoke and verified metadata are separate from application integration, activation, evaluation and training flags. The checkpoint remains external to managed asset storage.
