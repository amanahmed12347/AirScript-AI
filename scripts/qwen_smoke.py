"""Measure one bounded synthetic completion in an isolated process."""

import argparse
import json
import os
import time
from pathlib import Path

import llama_cpp
import psutil

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--evidence", type=Path, help="Write a local evidence record.")
args = parser.parse_args()

ROOT = Path(__file__).resolve().parents[1]
path = Path(os.getenv("QWEN_MODEL_PATH") or "qwen2.5-1.5b-instruct-q4_k_m.gguf")
path = ROOT / path
process = psutil.Process()
memory_before = psutil.virtual_memory().available
start = time.perf_counter()
model = llama_cpp.Llama(
    model_path=str(path), n_ctx=2048, n_threads=2, n_gpu_layers=0, verbose=False,
)
load_time = time.perf_counter() - start
start = time.perf_counter()
response = model.create_chat_completion(
    messages=[
        {"role": "user", "content": "Correct the spelling without changing the meaning. "
         "Return only the corrected sentence: I AM LERNING PYTH0N"},
    ],
    max_tokens=32,
    temperature=0.1,
    seed=42,
)
inference_time = time.perf_counter() - start
memory = process.memory_info()
stat = path.stat()
report = json.dumps({
    "model_file": {"name": path.name, "size": stat.st_size, "modified_ns": stat.st_mtime_ns},
    "runtime": llama_cpp.__version__,
    "output": response["choices"][0]["message"]["content"],
    "load_seconds": round(load_time, 3),
    "inference_seconds": round(inference_time, 3),
    "system_available_before_bytes": memory_before,
    "process_peak_rss_bytes": memory.peak_wset if hasattr(memory, "peak_wset") else None,
    "process_rss_after_bytes": memory.rss,
    "usage": response["usage"],
    "metadata": {key: val for key, val in model.metadata.items()
                 if key in {"general.name", "general.architecture", "general.file_type",
                            "general.parameter_count", "general.quantization_version",
                            "qwen2.context_length", "qwen2.block_count", "general.license"}},
    "embedded_chat_template": bool(model.metadata.get("tokenizer.chat_template")),
}, indent=2)
print(report)
if args.evidence:
    args.evidence.parent.mkdir(parents=True, exist_ok=True)
    args.evidence.write_text(report + "\n", encoding="utf-8")
