# Hand inference fixtures

`right_hands.jpg` and `left_hands.jpg` are official MediaPipe Tasks test assets:

- Source: <https://storage.googleapis.com/mediapipe-assets/right_hands.jpg> and
  <https://storage.googleapis.com/mediapipe-assets/left_hands.jpg>
- Project: <https://github.com/google-ai-edge/mediapipe>
- License: [Apache-2.0](LICENSE-APACHE-2.0.txt)
- SHA-256:
  - `right_hands.jpg`: `4b5134daa4cb60465535239535f9f74c2842aba3aa5fd30bf04ef5678f93d87f`
  - `left_hands.jpg`: `240c082e80128ff1ca8a83ce645e2ba4d8bc30f0967b7991cf5fa375bab489e1`

The inference suite uses these official task images for left- and right-hand
checks and supplies their pixels to Chromium as a simulated camera stream.
The tests also generate blank frames in memory. No privately captured media is
used. Install the separate pinned model with `python scripts/setup_hand_model.py`.
