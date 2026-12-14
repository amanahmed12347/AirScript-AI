# Hand landmark schema

Schema version **1**. This document defines the optional hand payload embedded
in `vision.frame_result`. Coordinates are MediaPipe normalized image
coordinates: origin top-left, x right, y down, z relative depth. The frame is
unmirrored. The processed preview mirrors through CSS and the overlay maps X to 1 − X. Values are not clamped,
so a partially visible hand may have coordinates outside 0–1.

## Landmark indices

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

## Connections

```text
(0,1) (0,5) (5,9) (9,13) (13,17) (0,17)
(1,2) (2,3) (3,4)
(5,6) (6,7) (7,8)
(9,10) (10,11) (11,12)
(13,14) (14,15) (15,16)
(17,18) (18,19) (19,20)
```

## Hand payload

The arrays in the example are abbreviated.

```json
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
               "smoothed_x": 0.49, "smoothed_y": 0.3, "in_frame": true},
    "middle": {"raw_x": 0.55, "raw_y": 0.3, "raw_z": -0.1,
               "smoothed_x": 0.54, "smoothed_y": 0.3, "in_frame": true},
    "ring": {"raw_x": 0.6, "raw_y": 0.34, "raw_z": -0.1,
             "smoothed_x": 0.59, "smoothed_y": 0.34, "in_frame": true},
    "little": {"raw_x": 0.65, "raw_y": 0.4, "raw_z": -0.1,
               "smoothed_x": 0.64, "smoothed_y": 0.4, "in_frame": true}
  },
  "index_tip": {"raw_x": 0.5, "raw_y": 0.3, "raw_z": -0.1,
                 "smoothed_x": 0.49, "smoothed_y": 0.3, "in_frame": true},
  "thumb_tip": {"raw_x": 0.3, "raw_y": 0.5, "raw_z": -0.2,
                 "smoothed_x": 0.31, "smoothed_y": 0.5, "in_frame": true}
}
```

- `landmarks` and `world_landmarks` contain exactly 21 entries when present.
- `world_landmarks` may be `null` if MediaPipe does not supply them.
- `handedness` is `LEFT`, `RIGHT` or `UNKNOWN`; ambiguous labels keep score 0.
- `fingertips` covers thumb 4, index 8, middle 12, ring 16 and little 20.
- `raw_*` values are never altered by smoothing.
- `smoothed_*` values are present even at smoothing `OFF` (equal to raw).
- `in_frame` describes the raw coordinate, not the smoothed one.
- `tracking_id` is a temporary connection-local integer, not identity.

## Frame payload

```json
{
  "schema_version": 1,
  "status": "searching",
  "hands_detected": 0,
  "hands": [],
  "active_hand_id": null,
  "preferred_hand": "RIGHT",
  "preferred_hand_available": false,
  "error": null,
  "timestamp_ms": 14650,
  "initialization_ms": 31.4,
  "inference_ms": 13.8
}
```

| Field | Meaning |
| --- | --- |
| `schema_version` | Integer landmark schema version |
| `status` | `initializing`, `searching`, `tracking`, `lost`, `error` |
| `hands_detected` | Length of `hands` |
| `hands` | Zero or more hand payloads |
| `active_hand_id` | Selected tracking ID or `null` |
| `preferred_hand` | Configured `LEFT`, `RIGHT` or `AUTO` |
| `preferred_hand_available` | Whether the configured preference is visible |
| `error` | Stable code or `null` |
| `timestamp_ms` | Monotonic stream timestamp used by MediaPipe |
| `initialization_ms` | Last native creation time, if created |
| `inference_ms` | Current native call time |

`lost`, `searching`, `error` and `disabled` payloads never carry stale hands.
`active_hand_id` selects the preferred visible hand; other hands remain in
`hands` for two-hand rendering. See [05 · schema and smoothing](docs/phase-4/05-landmark-and-coordinate-schema.md)
for the smoothing equation and reset rules.
