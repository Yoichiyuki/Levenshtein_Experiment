"""Measure individual calls without allocation tracing or CSV I/O."""

import argparse
from random import Random
from time import perf_counter_ns

from algorithms import VERSIONS
from config import RESULTS, TIMING_ORDER_SEED, write_csv

FIELDS = ("pair_id", "category", "length_a", "length_b", "version")
DEFAULT_REPEATS = 3


def ordered_versions(pairs, repeats):
    rng = Random(TIMING_ORDER_SEED)
    for repeat in range(1, repeats + 1):
        for pair in pairs:
            versions = list(VERSIONS)
            rng.shuffle(versions)
            for version in versions:
                yield repeat, pair, version


def metadata(pair, version):
    return dict(pair_id=pair.pair_id, category=pair.category, length_a=pair.length_a,
                length_b=pair.length_b, version=version)


def benchmark_time(pairs, repeats=DEFAULT_REPEATS):
    if repeats < 1:
        raise ValueError("repeats must be positive")
    for algorithm in VERSIONS.values():
        algorithm("abc", "axc")
    rows = []
    for repeat, pair, version in ordered_versions(pairs, repeats):
        algorithm = VERSIONS[version]
        a, b = pair.string_a, pair.string_b
        start = perf_counter_ns()
        algorithm(a, b)
        elapsed = perf_counter_ns() - start
        rows.append(dict(metadata(pair, version), repeat=repeat, elapsed_ns=elapsed))
    write_csv(RESULTS / "time.csv", (*FIELDS, "repeat", "elapsed_ns"), rows)


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


if __name__ == "__main__":
    from correctness_test import check
    from validate_dataset import validate

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=positive_int, default=DEFAULT_REPEATS)
    args = parser.parse_args()
    pairs = validate()
    check(pairs)
    benchmark_time(pairs, args.repeats)
