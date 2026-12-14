# 08 · React hand tracking workspace

## Controls and layout

Air Writing adds:

- **Enable hand tracking** (disabled unless a verified model is available).
- **Preferred hand** (`LEFT`, `RIGHT`, `AUTO`).
- **Maximum hands** (one or two).
- **Landmark smoothing** (`OFF`, `LOW`, `MEDIUM`, `HIGH`).
- A canvas overlay over the processed preview, with hand skeletons, handedness
  labels, a thumb-tip ring (#4), an index-tip ring (#8), and active-hand color.
- Status text for initializing, searching, tracking, lost and error.
- Diagnostics for hand status, count, active ID, inference time, schema version
  and whether the preferred hand is visible.

The existing camera selector, resolution, mirror toggle, OpenCV mode, rate,
stop/start, pause on hidden, timeout and reconnect behavior remain.

## Overlay geometry

The processed JPEG and overlay canvas use the same bitmap dimensions. Normalized
landmarks multiply by the canvas backing width and height, so aspect ratio,
letterboxing and CSS containing are aligned without estimating device pixel
ratio. `Mirror preview` flips the raw video and processed canvas. The overlay maps normalized X to
1 − X and keeps handedness text readable. The overlay is cleared when hand
tracking is disabled, the socket closes, or a processed frame fails.

## Cleanup

Changing mode, fps, camera or enabling processing tears down the socket and
overlay state. Hand-setting changes reconfigure the current connection without
reloading the stream. Stop camera clears processing and hand tracking, closes
the socket and stops the media tracks. Navigation/pagehide follows the same
cleanup path.

[Processed overlay with the public MediaPipe fixture](screenshots/fixture-hand-tracking.png)
