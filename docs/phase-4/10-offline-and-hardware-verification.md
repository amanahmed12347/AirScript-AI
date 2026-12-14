# 10 · Offline and hardware verification

## Offline behavior verified

- Playwright blocks non-loopback requests while streaming the hand fixture
  through Django, running MediaPipe and checking loss and reacquisition.
- Chromium's offline emulation also disables browser networking to the local
  service. A separate check verifies that the raw camera stays visible and
  that Stop camera still works in that state.
- The pinned hand model is read from local disk. The application has no startup
  download path.
- MediaPipe, OpenCV, NumPy and Pillow operate without a network connection once
  installed.
- The new hand configuration and frame metadata stay on the loopback WebSocket.
- The production bundle is self-contained; no CDN is required.

To verify manually:

1. Disconnect the network adapter or block external traffic.
2. Start MySQL, Django and Vite locally.
3. Open Air Writing on `http://127.0.0.1:5174`.
4. Enable processing only. The six OpenCV modes must continue to work.
5. Enable hand tracking. The status must move from searching to tracking when a
   hand is visible, with local inference latency in diagnostics.

## Physical camera acceptance — pending

Windows reported the Integrated Webcam present and healthy on 15 December 2026. No physical camera frame was used for Phase 4 test evidence. The Chromium test
uses a simulated media stream generated from the same public fixtures as the
real-inference backend tests. Therefore this report does not claim
user-perceived latency, overlay alignment on the integrated webcam, or stable
lighting behavior.

To perform physical acceptance, a user must explicitly grant Chrome camera
permission:

1. Start the local stack and open Air Writing.
2. Click **Start camera**, choose the integrated webcam, and grant permission.
3. Enable processing and hand tracking.
4. Verify 21-point skeleton alignment in the mirrored processed preview.
5. Check index fingertip #8 and thumb #4 markers.
6. Switch LEFT/RIGHT/AUTO and one/two hands.
7. Cycle OFF/LOW/MEDIUM/HIGH smoothing.
8. Cover or remove the hand and verify lost/empty payloads, then reappear and
   verify reacquisition without stale landmarks.
9. Stop camera and confirm the device indicator turns off and the WebSocket
   closes.

Until that run is recorded, physical acceptance remains an explicit blocker and
Phase 5 should not depend on it as verified.
