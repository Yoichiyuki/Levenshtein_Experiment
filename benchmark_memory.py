"""Measure peak traced Python allocations for each individual call."""

import tracemalloc

from algorithms import VERSIONS
from benchmark_time import FIELDS, metadata, ordered_versions
from config import RESULTS, write_csv


def measure_peak(algorithm, a, b):
    if tracemalloc.is_tracing():
        raise RuntimeError("Memory measurement requires tracemalloc to start disabled.")
    tracemalloc.start()
    try:
        algorithm(a, b)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak


def benchmark_memory(pairs):
    rows = []
    for _, pair, version in ordered_versions(pairs, 1):
        peak = measure_peak(VERSIONS[version], pair.string_a, pair.string_b)
        rows.append(dict(metadata(pair, version), peak_bytes=peak))
    write_csv(RESULTS / "memory.csv", (*FIELDS, "peak_bytes"), rows)


if __name__ == "__main__":
    from correctness_test import check
    from validate_dataset import validate

    pairs = validate()
    check(pairs)
    benchmark_memory(pairs)
