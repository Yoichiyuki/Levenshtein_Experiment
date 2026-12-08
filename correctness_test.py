"""Compare every variant against V1 and known edge-case answers."""

from algorithms import VERSIONS, detect
from config import CATEGORIES, RESULTS, write_csv
from validate_dataset import validate

EDGE_CASES = (
    ("", "", 0, "None"),
    ("abc", "", 3, "None"),
    ("", "abc", 3, "None"),
    ("same", "same", 0, "Prefix"),
    ("ab", "aba", 1, "Prefix"),
    ("ba", "aba", 1, "Suffix"),
    ("ab", "acb", 1, "Combined"),
    ("ab", "ac", 1, "Prefix"),
    ("ba", "ca", 1, "Suffix"),
    ("ab", "ba", 2, "None"),
    ("kitten", "sitting", 3, "None"),
    ("é🙂x", "éx", 1, "Combined"),
)


def check(pairs):
    rows = []

    def compare(case, pair_id, a, b, expected, category):
        distances = {name: algorithm(a, b) for name, algorithm in VERSIONS.items()}
        if expected is None:
            expected = distances["V1"]
        detected = detect(a, b).category
        rows.append(dict(case=case, pair_id=pair_id, expected=expected,
                         expected_category=category, detected=detected,
                         passed=all(value == expected for value in distances.values())
                         and detected == category, **distances))

    for index, (a, b, expected, category) in enumerate(EDGE_CASES, 1):
        compare("edge", index, a, b, expected, category)
    for pair in pairs:
        a, b = pair.string_a, pair.string_b
        compare("dataset", pair.pair_id, a, b, None, CATEGORIES[pair.category])

    report = RESULTS / "correctness.csv"
    write_csv(report, ("case", "pair_id", "expected", *VERSIONS,
                       "expected_category", "detected", "passed"), rows)
    if any(not row["passed"] for row in rows):
        raise ValueError(f"Correctness failed. See {report}")
    print(f"Passed {len(rows)} correctness cases.", flush=True)


if __name__ == "__main__":
    check(validate())
