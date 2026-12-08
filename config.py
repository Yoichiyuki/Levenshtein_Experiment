"""Experiment paths, design constants, and CSV output."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "dataset" / "test_pairs.csv"
RESULTS = ROOT / "results"
GRAPHS = ROOT / "graphs"
LENGTHS = (10, 50, 100, 500, 1000)
CATEGORIES = {
    "Prefix-only": "Prefix",
    "Suffix-only": "Suffix",
    "Both-end": "Combined",
    "Neither-end": "None",
}
PAIRS_PER_CONDITION = 20
SEED = 215
TIMING_ORDER_SEED = 215
EXPECTED_PAIRS = len(LENGTHS) * len(CATEGORIES) * PAIRS_PER_CONDITION


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
