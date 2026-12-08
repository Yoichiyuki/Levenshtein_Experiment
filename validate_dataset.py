"""Validate the experimental design and export a diagnostic audit."""

import csv
from collections import Counter
from dataclasses import dataclass

from algorithms import common_prefix, common_suffix
from config import (
    CATEGORIES, DATASET, EXPECTED_PAIRS, LENGTHS, PAIRS_PER_CONDITION,
    RESULTS, SEED, write_csv,
)

COLUMNS = ("pair_id", "category", "length_a", "length_b", "string_a", "string_b", "seed")


@dataclass(frozen=True)
class Pair:
    pair_id: str
    category: str
    length_a: int
    length_b: int
    string_a: str
    string_b: str


def validate(path=DATASET, report=RESULTS / "dataset_validation.csv"):
    audit = []
    pairs = []
    ids = set()
    conditions = Counter()
    lengths = Counter()
    categories = Counter()

    def record(check, passed, **details):
        audit.append(dict(check=check, passed=passed, **details))

    try:
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            columns = reader.fieldnames or []
            valid_header = set(COLUMNS) <= set(columns) and len(columns) == len(set(columns))
            record("columns", valid_header, details=", ".join(columns))
            rows = list(reader) if valid_header else []
    except (OSError, UnicodeError, csv.Error) as error:
        record("read", False, details=str(error))
        rows = []

    record("total_pairs", len(rows) == EXPECTED_PAIRS,
           details=f"actual={len(rows)}, expected={EXPECTED_PAIRS}")
    for line, row in enumerate(rows, 2):
        errors = []
        pair_id = (row["pair_id"] or "").strip()
        category = row["category"]
        a, b = row["string_a"], row["string_b"]
        if None in row or any(row[column] is None or not row[column].strip() for column in COLUMNS):
            errors.append("missing, blank, or extra field")
        if pair_id in ids:
            errors.append("duplicate pair ID")
        ids.add(pair_id)
        try:
            length_a, length_b = int(row["length_a"]), int(row["length_b"])
        except (TypeError, ValueError):
            length_a = length_b = None
        if length_a not in LENGTHS or length_b != length_a:
            errors.append("unexpected recorded lengths")
        else:
            lengths[length_a] += 1
        if a is not None and b is not None and (len(a), len(b)) != (length_a, length_b):
            errors.append("actual lengths differ from recorded lengths")
        try:
            seed = int(row["seed"])
        except (TypeError, ValueError):
            seed = None
        if seed != SEED:
            errors.append("unexpected seed")
        if category not in CATEGORIES:
            errors.append("unknown category")
        else:
            categories[category] += 1
        if length_a in LENGTHS and length_a == length_b and category in CATEGORIES:
            conditions[length_a, category] += 1

        p = s = independent_suffix = detected = None
        if a is not None and b is not None:
            p = common_prefix(a, b)
            independent_suffix = common_suffix(a, b)
            s = common_suffix(a, b, p)
            detected = {
                (True, True): "Combined", (True, False): "Prefix",
                (False, True): "Suffix", (False, False): "None",
            }[bool(p), bool(s)]
            if detected != CATEGORIES.get(category):
                errors.append("category disagrees with actual match")
        record("pair", not errors, line=line, pair_id=pair_id, category=category,
               length_a=row["length_a"], length_b=row["length_b"], seed=row["seed"],
               prefix=p, suffix=independent_suffix, nonoverlapping_suffix=s,
               detected=detected, details=" | ".join(errors))
        if not errors:
            pairs.append(Pair(pair_id, category, length_a, length_b, a, b))

    for category in CATEGORIES:
        expected = len(LENGTHS) * PAIRS_PER_CONDITION
        count = categories[category]
        record("category_distribution", count == expected, category=category,
               details=f"actual={count}, expected={expected}")
    for length in LENGTHS:
        expected = len(CATEGORIES) * PAIRS_PER_CONDITION
        count = lengths[length]
        record("length_distribution", count == expected, length_a=length, length_b=length,
               details=f"actual={count}, expected={expected}")
        for category in CATEGORIES:
            count = conditions[length, category]
            record("condition", count == PAIRS_PER_CONDITION, length_a=length,
                   length_b=length, category=category,
                   details=f"actual={count}, expected={PAIRS_PER_CONDITION}")
    write_csv(report, ("check", "passed", "line", "pair_id", "category", "length_a",
                       "length_b", "seed", "prefix", "suffix", "nonoverlapping_suffix",
                       "detected", "details"), audit)
    failures = sum(not row["passed"] for row in audit)
    if failures:
        raise ValueError(f"Dataset validation failed ({failures} checks). See {report}")
    return pairs


if __name__ == "__main__":
    print(f"Validated {len(validate())} pairs.")
