# 01 · Environment and hardware

Inspected on 2026-12-13. The workspace directory originally contained one GGUF and no app source, Git metadata or Phase 0 records.

| Item | Observed |
| --- | --- |
| OS | Windows 11 Pro, 10.0.26200, x64 |
| CPU | Intel Core i7-7600U, 2 physical cores and 4 logical processors |
| RAM | 8,462,028,800 bytes installed, 705,392 KiB available at initial snapshot |
| Graphics | Intel HD Graphics 620, WMI AdapterRAM 1 GiB reported on integrated graphics; dedicated VRAM not confirmed |
| CUDA | NVIDIA tooling and hardware not detected; CPU path used |
| Disk | Approximately 162 GB free on C: at initial snapshot |
| Python | Initial PATH contained only a Store alias and no py launcher; uv installed isolated CPython 3.12.16 |
| Node and npm | 24.24.0 and 11.21.3 |
| Git | 2.56.0.windows.4; GitHub CLI absent; existing Git credentials verified against the authenticated GitHub account |
| MySQL | No service or 3306 listener initially; installed official MySQL Community 8.4.10 ZIP, bound on loopback |
| Tesseract | Command unavailable |
| OpenCV, MediaPipe and PyTorch | Not installed in the Phase 1 environment |
| llama-cpp-python | Not available initially; official 0.3.19 CPU wheel verified in an isolated environment |
| Qwen | Existing Q4_K_M GGUF detected in the project directory |

Commands included Get-CimInstance, Get-PSDrive, Get-NetTCPConnection, Get-Command, Node/npm/Git versions and Get-FileHash.
