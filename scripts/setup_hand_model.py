"""Explicitly install the pinned official CPU model. Startup stays offline."""

import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from ml.vision.hand_asset import MODEL_PATH, MODEL_SIZE, MODEL_URL, verified_model  # noqa: E402


def main():
    target = ROOT / MODEL_PATH
    try:
        verified_model(target)
    except (OSError, ValueError):
        target.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(MODEL_URL, timeout=30) as response:
            data = response.read(MODEL_SIZE + 1)
        with NamedTemporaryFile(dir=target.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write(data)
        try:
            verified_model(temporary)
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
    print(f"Verified {MODEL_PATH.as_posix()} ({MODEL_SIZE:,} bytes)")


if __name__ == "__main__":
    main()
