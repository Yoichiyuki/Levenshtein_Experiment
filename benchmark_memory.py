"""Measure peak traced Python allocations for each individual call."""

import tracemalloc

from algorithms import VERSIONS
from benchmark_time import FIELDS, metadata, ordered_versions
from config import RESULTS, write_csv


def benchmark_memory(pairs):
    if tracemalloc.is_tracing():
        raise RuntimeError("Memory measurement requires tracemalloc to start disabled.")
    rows = []
    for _, pair, version in ordered_versions(pairs, 1):
        algorithm = VERSIONS[version]
        a, b = pair.string_a, pair.string_b
        tracemalloc.start()
        try:
            algorithm(a, b)
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        rows.append(dict(metadata(pair, version), peak_bytes=peak))
    write_csv(RESULTS / "memory.csv", (*FIELDS, "peak_bytes"), rows)


if __name__ == "__main__":
    from correctness_test import check
    from validate_dataset import validate

    pairs = validate()
    check(pairs)
    benchmark_memory(pairs)
