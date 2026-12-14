"""Measure local MediaPipe hand inference and full frame processing.

The benchmark uses the licensed MediaPipe fixture and the pinned local model.
It never downloads anything. Run from the repository root:

    .venv/Scripts/python.exe scripts/benchmark-hand-tracking.py --frames 120
"""

import argparse
import json
import platform
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from ml.vision import hand_asset, pipeline  # noqa: E402


def percentile(values, fraction):
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round((len(ordered) - 1) * fraction)))
    return round(ordered[index], 3)


def measure(frames, max_hands, smoothing):
    fixture = ROOT / "backend/tests/fixtures/right_hands.jpg"
    data = fixture.read_bytes()
    config = pipeline.ProcessingConfig(
        mode=pipeline.Mode.ORIGINAL,
        fps=10,
        hand_tracking_enabled=True,
        preferred_hand=pipeline.HandChoice.AUTO,
        max_hands=max_hands,
        smoothing_level=pipeline.SmoothingLevel(smoothing),
    )
    stream_id = f"benchmark-{max_hands}-{smoothing}"
    pipeline.release_stream(stream_id)
    # Warm up native initialization and the per-stream temporal model.
    pipeline.process_frame(data, config, stream_id)
    inference = []
    processing = []
    hand_counts = []
    started = perf_counter()
    for _ in range(frames):
        frame_started = perf_counter()
        result = pipeline.process_frame(data, config, stream_id)
        processing.append((perf_counter() - frame_started) * 1000)
        inference.append(result.inference_ms)
        if result.hand_tracking is not None:
            hand_counts.append(result.hand_tracking["hands_detected"])
    elapsed = perf_counter() - started
    pipeline.release_stream(stream_id)
    return {
        "frames": frames,
        "elapsed_seconds": round(elapsed, 3),
        "throughput_fps": round(frames / elapsed, 2),
        "inference_ms": {
            "mean": round(sum(inference) / len(inference), 3),
            "p50": percentile(inference, 0.5),
            "p95": percentile(inference, 0.95),
        },
        "full_frame_ms": {
            "mean": round(sum(processing) / len(processing), 3),
            "p95": percentile(processing, 0.95),
        },
        "hands_detected": {
            "min": min(hand_counts),
            "max": max(hand_counts),
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, default=120)
    arguments = parser.parse_args()
    if not hand_asset.model_path().is_file():
        raise SystemExit("pinned model is missing; run scripts/setup_hand_model.py")
    report = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "model": hand_asset.metadata(),
        "results": [
            {
                "max_hands": hands,
                "smoothing": smoothing,
                **measure(arguments.frames, hands, smoothing),
            }
            for hands, smoothing in ((1, "MEDIUM"), (2, "HIGH"))
        ],
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
