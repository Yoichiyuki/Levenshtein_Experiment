# Levenshtein Distance Experiment

Compare five full-matrix, unit-cost Levenshtein implementations on 400 fixed
string pairs. V1 evaluates the full inputs. V2 trims the common prefix, V3 trims
the common suffix, and V4 trims both with prefix priority. V5 performs the same
nonoverlapping scan as V4 and classifies the match as Combined, Prefix, Suffix,
or None before slicing. All variants return an integer distance. Call
`algorithms.detect(a, b)` to inspect V5's prefix count, suffix count, and
classification independently.

## Run

Use Python 3.10 or later. The experiment has no third-party dependencies.
Run the complete pipeline from the project directory:

```bash
python3 main.py
```

Use `python3 main.py --repeats 5` to change the number of timing repeats.
Execution paths resolve relative to the project, and runs write to the same
`results/` and `graphs/` filenames. Archive these directories before rerunning
if you need to retain an earlier run. The memory pass can take several minutes.

Each numbered step runs in sequence:

1. Audit the dataset. A failed check writes the audit and stops the run.
2. Check known edge-case answers and compare V2–V5 with V1 on every dataset pair.
   Check V5's classification against the expected category as well.
3. Capture system information and measure timing, peak allocations, and DP cells.
4. Write per-condition summaries and graphs.

Run `python3 validate_dataset.py` or `python3 correctness_test.py` for the checks
alone. Each `benchmark_*.py` can run independently and performs both checks
before measuring. `python3 analyze_results.py` regenerates the summaries and
graphs from the raw benchmark CSVs already on disk.

## Dataset

The original `test_pairs.csv` remains at the project root. The pipeline reads
the byte-identical copy at `dataset/test_pairs.csv`. The audit confirmed 400
unique IDs, lengths of 10, 50, 100, 500, and 1,000 characters in both columns,
and 20 pairs in each length-category combination. Every row records seed 215.
The audit reports both the independent maximum suffix and the maximum suffix
after reserving the common prefix. It uses the latter for category agreement,
consistent with V5. The original dataset-generation code was unavailable, so
regeneration from the recorded seed is unverified.

## Measurements

- **Time.** Three passes by default, one call per pair and version per pass, using
  `perf_counter_ns`. A small untimed warm-up runs for each version. Within each
  pair, the version order is shuffled with a dedicated seed of 215. Timing
  includes matching scans, slicing, DP, and V5 classification where applicable.
  Input lookup, CSV writing, and allocation tracing occur outside timed calls.
- **Memory.** Each pair and version is measured once in a separate pass using
  `tracemalloc`. The metric is the peak bytes of Python allocations traced
  during the call. Input strings already exist before tracing starts.
- **Operations.** Recurrence evaluations are calculated as residual length A
  multiplied by residual length B. Allocated matrix slots include the initialized
  boundary row and column. V2–V5 allocate zero DP slots when either residual
  is empty. V4 and V5 have the same residual dimensions and cell counts.
- **Analysis.** The unit of aggregation is the input pair. Timing repeats are
  reduced to a median within each pair, then each length, category, and version
  group reports the median and inclusive quartiles across its 20 pairs. The
  paired baseline ratio is the median of the individual V1-to-version ratios.
  Zero denominators are omitted and `ratio_pairs` reports the number included.

## Outputs

| Path | Contents |
| --- | --- |
| `results/dataset_validation.csv` | Header, count, pair, and condition checks |
| `results/correctness.csv` | Expected and observed distances and classification |
| `results/system_info.json` | Python, platform, clock, measurement settings, and dataset hash |
| `results/time.csv` | One row per timed call |
| `results/memory.csv` | One row per peak allocation measurement |
| `results/operations.csv` | Trim lengths, residual dimensions, and DP cell counts |
| `results/*_summary.csv` | Per-condition summaries |
| `graphs/*.svg` | Per-category panels of medians across input lengths |

Runtime and allocation measurements depend on the Python interpreter and host.
V4 and V5 can coincide in the figures, especially in the DP cell count plot.
