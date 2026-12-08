"""Derive DP recurrence evaluations and allocated matrix cells."""

from algorithms import VERSIONS, common_prefix, common_suffix, detect
from benchmark_time import FIELDS, metadata
from config import RESULTS, write_csv


def benchmark_operations(pairs):
    rows = []
    for pair in pairs:
        a, b = pair.string_a, pair.string_b
        p, s, category = detect(a, b)
        trims = {
            "V1": (0, 0), "V2": (common_prefix(a, b), 0),
            "V3": (0, common_suffix(a, b)), "V4": (p, s), "V5": (p, s),
        }
        for version in VERSIONS:
            prefix, suffix = trims[version]
            m, n = len(a) - prefix - suffix, len(b) - prefix - suffix
            matrix_cells = (m + 1) * (n + 1) if (m and n) or version == "V1" else 0
            rows.append(dict(metadata(pair, version), prefix_trimmed=prefix,
                             suffix_trimmed=suffix, residual_a=m, residual_b=n,
                             dp_cells=m * n, matrix_cells=matrix_cells,
                             detected=category if version == "V5" else ""))
    write_csv(RESULTS / "operations.csv",
              (*FIELDS, "prefix_trimmed", "suffix_trimmed", "residual_a", "residual_b",
               "dp_cells", "matrix_cells", "detected"), rows)


if __name__ == "__main__":
    from correctness_test import check
    from validate_dataset import validate

    pairs = validate()
    check(pairs)
    benchmark_operations(pairs)
