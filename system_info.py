"""Record the runtime and the exact input used."""

import hashlib
import json
import os
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

from config import DATASET, RESULTS, TIMING_ORDER_SEED


def record_system(repeats=None):
    cpu = platform.processor()
    cpuinfo = Path("/proc/cpuinfo")
    if not cpu and cpuinfo.is_file():
        with cpuinfo.open(encoding="utf-8") as stream:
            cpu = next((line.split(":", 1)[1].strip() for line in stream
                        if line.startswith("model name") and ":" in line), "")
    info = {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_model": cpu or None,
        "logical_cpu_count": os.cpu_count(),
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "perf_counter": vars(time.get_clock_info("perf_counter")),
        "dataset_sha256": hashlib.sha256(DATASET.read_bytes()).hexdigest(),
        "timing_repeats": repeats,
        "measurement_order_seed": TIMING_ORDER_SEED,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "system_info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    record_system()
