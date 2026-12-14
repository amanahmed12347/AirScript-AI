# 02 · Dependency compatibility

## Pinned runtime

| Component | Version | Purpose | License |
| --- | --- | --- | --- |
| CPython | 3.12.16 | Backend runtime | PSF-2.0 |
| MediaPipe | 1.4.0 | Tasks Hand Landmarker runtime | Apache-2.0 |
| opencv-contrib-python | 5.1.0.95 | Image decode, transforms and encode | Apache-2.0 |
| NumPy | 2.5.5 | Frame arrays | BSD-3-Clause |
| Pillow | 13.0.0 | JPEG header validation | MIT-CMU |

The `vision.in` group now pins `opencv-contrib-python==5.1.0.95` and
`mediapipe==1.4.0` alongside NumPy and Pillow. `core.lock` and `dev.lock` were
regenerated with hashes. MediaPipe adds its own pinned transitive versions,
including `absl-py`, `flatbuffers` and `sounddevice`; the lock files remain
authoritative.

MediaPipe 1.4.0 requires the OpenCV contrib distribution rather than the
headless distribution, so the environment uses one cv2 namespace. The previous
Phase 3 lock used `opencv-python-headless`; that package is removed from the
environment to avoid two distributions owning `cv2`. The resulting import was
verified directly:

```text
mp 1.4.0 cv2 5.1.0 numpy 2.5.5 PIL 13.0.0
```

## Compatibility evidence

- Official PyPI wheels exist for Windows x64 and Linux CPython 3.12.
- Native creation of a CPU `HandLandmarker` in `VIDEO` mode succeeded on this
  Windows 11 host.
- A real fixture image returned 21 landmarks and a handedness category.
- The full locked backend suite runs in the same environment as OpenCV and the
  existing Django/Channels stack.
- `pip-audit --strict` reports no known vulnerabilities after the addition.
- No PyTorch, TensorFlow, SciPy, OCR or training dependency was added.

## Official references

- <https://pypi.org/project/mediapipe/>
- <https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker>
- <https://pypi.org/project/opencv-contrib-python/>
- <https://pypi.org/project/numpy/>
- <https://pypi.org/project/pillow/>

The model itself is not a Python dependency and is not committed. Its pinned
source and hash are documented in [03](03-mediapipe-model-and-runtime.md).
