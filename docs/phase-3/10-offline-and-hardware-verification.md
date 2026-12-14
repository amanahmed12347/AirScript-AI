# 10 · Offline and hardware verification

Playwright intentionally used Chromium fake media devices and synthetic video. The end-to-end test blocked non-loopback HTTP requests, signaled the browser offline, and exercised real image processing with local Django. It verified resource cleanup. It did not grant access to, open, photograph or record the physical laptop camera.

Windows detected an Integrated Webcam with PnP status OK. **Physical acceptance is pending manual permission.** Start the normal backend and frontend from the README. Open Air Writing at http://127.0.0.1:5174/air-writing, click Start camera, and allow video in Chrome. Select the Integrated Webcam if offered. Confirm the live image, click Enable processing, and check the output and diagnostics. Click Stop camera, restart it once, then navigate away and confirm the camera indicator turns off. No screenshot or export is required.
