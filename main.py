"""Validate the dataset, check correctness, benchmark, and analyze."""

import argparse

from analyze_results import analyze
from benchmark_memory import benchmark_memory
from benchmark_operations import benchmark_operations
from benchmark_time import DEFAULT_REPEATS, benchmark_time, positive_int
from correctness_test import check
from system_info import record_system
from validate_dataset import validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=positive_int, default=DEFAULT_REPEATS)
    args = parser.parse_args()

    pairs = validate()
    print(f"Validated {len(pairs)} pairs.", flush=True)
    check(pairs)
    record_system(args.repeats)
    print("Measuring time.", flush=True)
    benchmark_time(pairs, args.repeats)
    print("Measuring peak allocations.", flush=True)
    benchmark_memory(pairs)
    benchmark_operations(pairs)
    analyze()
    print("Wrote results/ and graphs/.", flush=True)


if __name__ == "__main__":
    main()
