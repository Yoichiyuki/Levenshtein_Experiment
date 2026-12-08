"""Summarize per-condition measurements and plot median values."""

import csv
import math
import statistics
from collections import defaultdict
from xml.sax.saxutils import escape

from algorithms import VERSIONS
from config import CATEGORIES, GRAPHS, LENGTHS, PAIRS_PER_CONDITION, RESULTS, write_csv

METRICS = {
    "time": ("elapsed_ns", "Elapsed time (ns)"),
    "memory": ("peak_bytes", "Peak traced allocations (bytes)"),
    "operations": ("dp_cells", "DP recurrence evaluations"),
}
COLORS = ("#36588d", "#b33e40", "#00806b", "#90602a", "#823da3")


def summarize(filename, metric):
    samples = defaultdict(list)
    with (RESULTS / f"{filename}.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = int(row["length_a"]), row["category"], row["version"], row["pair_id"]
            samples[key].append(int(row[metric]))

    conditions = defaultdict(dict)
    for (length, category, version, pair), values in samples.items():
        conditions[length, category, version][pair] = statistics.median(values)

    rows = []
    for length in LENGTHS:
        for category in CATEGORIES:
            baseline = conditions[length, category, "V1"]
            for version in VERSIONS:
                values = conditions[length, category, version]
                if len(values) != PAIRS_PER_CONDITION or values.keys() != baseline.keys():
                    raise ValueError(f"Incomplete condition in {filename}: {length}, {category}, {version}")
                quartiles = statistics.quantiles(values.values(), n=4, method="inclusive")
                ratios = [baseline[pair] / value for pair, value in values.items() if value > 0]
                rows.append(dict(length=length, category=category, version=version,
                                 pairs=len(values), median=quartiles[1], q1=quartiles[0],
                                 q3=quartiles[2],
                                 paired_baseline_ratio=statistics.median(ratios) if ratios else "",
                                 ratio_pairs=len(ratios)))
    return rows


def plot(rows, title, output):
    """Write a portable four-panel SVG with a shared logarithmic y-axis."""
    width, height = 960, 690
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
             f'width="{width}" height="{height}" role="img">',
             f"<title>{escape(title)}</title>",
             '<rect width="100%" height="100%" fill="white"/>',
             '<g font-family="sans-serif" font-size="13" fill="#1d2633">']

    def label(x, y, value, extra=""):
        parts.append(f'<text x="{x}" y="{y}" {extra}>{escape(str(value))}</text>')

    def line(x1, y1, x2, y2, color, extra=""):
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" {extra}/>')

    values = {(row["category"], row["version"], row["length"]): row["median"] for row in rows}
    # log10(1 + value) keeps zero visible without replacing it.
    bottom = math.floor(math.log10(1 + min(values.values())))
    top = max(bottom + 1, math.ceil(math.log10(1 + max(values.values()))))
    label(480, 31, f"{title} by input length", 'text-anchor="middle" font-size="22"')
    label(480, 53, "Condition medians • Shared log₁₀(1 + value) scale",
          'text-anchor="middle" fill="#526074"')
    for panel, category in enumerate(CATEGORIES):
        x = 70 + (panel % 2) * 470
        y = 105 + (panel // 2) * 265
        plot_width, plot_height = 370, 185
        label(x, y - 15, category, 'font-weight="bold"')
        ticks = [10**exponent for exponent in range(max(1, bottom), top)]
        if bottom == 0:
            ticks.insert(0, 0)
        for tick in ticks:
            tick_y = y + plot_height * (top - math.log10(1 + tick)) / (top - bottom)
            line(x, tick_y, x + plot_width, tick_y, "#dfe4eb")
            label(x - 7, tick_y + 4, f"{tick:,}", 'text-anchor="end" font-size="10"')
        for index, length in enumerate(LENGTHS):
            label(x + index * plot_width / 4, y + plot_height + 20, length, 'text-anchor="middle"')
        for version, color in zip(VERSIONS, COLORS):
            points = [
                (x + index * plot_width / 4,
                 y + plot_height * (top - math.log10(1 + values[category, version, length]))
                 / (top - bottom))
                for index, length in enumerate(LENGTHS)
            ]
            coordinates = " ".join(f"{px:.2f},{py:.2f}" for px, py in points)
            dash = 'stroke-dasharray="4 4"' if version == "V5" else ""
            stroke_width = 4 if version == "V4" else 2
            parts.append(f'<polyline points="{coordinates}" fill="none" stroke="{color}" '
                         f'stroke-width="{stroke_width}" {dash}/>')
    label(480, 608, "Input length (characters)", 'text-anchor="middle"')
    for index, (version, color) in enumerate(zip(VERSIONS, COLORS)):
        x = 278 + index * 85
        style = 'stroke-dasharray="4 4"' if version == "V5" else ""
        line(x, 644, x + 22, 644, color, f'stroke-width="3" {style}')
        label(x + 28, 649, version)
    parts.append("</g></svg>")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(parts) + "\n", encoding="utf-8")


def analyze():
    for filename, (metric, title) in METRICS.items():
        rows = summarize(filename, metric)
        write_csv(RESULTS / f"{filename}_summary.csv",
                  ("length", "category", "version", "pairs", "median", "q1", "q3",
                   "paired_baseline_ratio", "ratio_pairs"), rows)
        plot(rows, title, GRAPHS / f"{filename}.svg")


if __name__ == "__main__":
    analyze()
