# 05 · Landmark schema and smoothing

## Versioned schema

`SCHEMA_VERSION = 1`. Coordinates are normalized image coordinates from
MediaPipe: origin at the top-left, x to the right, y downward. They are not
mirrored and are not clamped, so a partially visible hand can fall outside
0–1. `z` is MediaPipe's relative depth. Values are rounded to five decimals and
non-finite model output is rejected.

The 21 landmarks follow MediaPipe's documented topology:

| Index | Name | Index | Name |
| --- | --- | --- | --- |
| 0 | wrist | 11 | middle_dip |
| 1 | thumb_cmc | 12 | middle_tip |
| 2 | thumb_mcp | 13 | ring_mcp |
| 3 | thumb_ip | 14 | ring_pip |
| 4 | thumb_tip | 15 | ring_dip |
| 5 | index_mcp | 16 | ring_tip |
| 6 | index_pip | 17 | little_mcp |
| 7 | index_dip | 18 | little_pip |
| 8 | index_tip | 19 | little_dip |
| 9 | middle_mcp | 20 | little_tip |
| 10 | middle_pip | | |

The skeleton uses the standard MediaPipe hand connections (21 edges), served to
the browser from `frontend/src/features/airwriting/handLandmarks.ts`. The
backend and browser tests assert the topology.

## Frame payload

```json
{
  "schema_version": 1,
  "status": "tracking",
  "hands_detected": 1,
  "hands": [
    {
      "tracking_id": 1,
      "handedness": "RIGHT",
      "handedness_score": 0.98,
      "landmarks": [{"index": 0, "x": 0.42, "y": 0.81, "z": -0.04}],
      "world_landmarks": [{"index": 0, "x": 0.01, "y": 0.0, "z": 0.0}],
      "fingertips": {
        "thumb": {"raw_x": 0.3, "raw_y": 0.5, "raw_z": -0.2,
                   "smoothed_x": 0.31, "smoothed_y": 0.5, "in_frame": true},
        "index": {"raw_x": 0.5, "raw_y": 0.3, "raw_z": -0.1,
                   "smoothed_x": 0.49, "smoothed_y": 0.3, "in_frame": true}
      },
      "index_tip": {"raw_x": 0.5, "raw_y": 0.3, "raw_z": -0.1,
                     "smoothed_x": 0.49, "smoothed_y": 0.3, "in_frame": true},
      "thumb_tip": {"raw_x": 0.3, "raw_y": 0.5, "raw_z": -0.2,
                     "smoothed_x": 0.31, "smoothed_y": 0.5, "in_frame": true}
    }
  ],
  "active_hand_id": 1,
  "preferred_hand": "RIGHT",
  "preferred_hand_available": true,
  "error": null,
  "timestamp_ms": 1797243000000,
  "initialization_ms": 31.4,
  "inference_ms": 13.8
}
```

`fingertips` includes thumb (4), index (8), middle (12), ring (16) and little
(20). `index_tip` and `thumb_tip` are duplicated as stable top-level aliases for
later handwriting and gesture phases. Raw coordinates always survive smoothing.

## Smoothing

Only fingertips are filtered; the full skeleton remains raw for diagnostics.
The filter is a first-order exponential smoother:

```text
alpha = 1 - exp(-dt / tau)
value = previous + alpha * (current - previous)
```

| Level | Time constant `tau` |
| --- | --- |
| OFF | no filtering |
| LOW | 50 ms |
| MEDIUM | 100 ms default |
| HIGH | 200 ms |

`dt` is clamped to 1/240–0.5 s so timestamp jitter cannot produce unstable
weights. State is keyed by tracking ID and landmark index, and is discarded when
a track disappears or the preferred hand changes. Raw coordinates are always
available for later trajectory work.
