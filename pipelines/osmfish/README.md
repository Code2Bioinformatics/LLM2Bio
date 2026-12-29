# Rebuild T21C and T22 from osmFISH

[Codeluppi et al. (2018)](https://doi.org/10.1038/s41592-018-0175-z) measured
RNA in mouse somatosensory cortex. This replay uses the
[Linnarsson Lab loom file](https://linnarssonlab.org/osmFISH/availability/)
to test two questions on the same 868 locations. [T21C](../../benchmarks/t21/)
allocates known totals across four cells. [T22](../../benchmarks/t22/) hides
the totals and predicts detection in individual cells.

## Run

From the repository root, use Python 3.11+ and install the `osmfish` extra.
Choose one replay command and a new or empty output directory outside the
checkout. Only `--download` accesses the network during a replay.

```sh
python -m pip install -e ".[osmfish]"
python -B pipelines/osmfish/run.py --download --out ../osmfish-replay
python -B pipelines/osmfish/run.py --source ../osmfish-replay/raw/osmFISH_SScortex_mouse_all_cells.loom --out ../osmfish-offline
```

The [source file](https://linnarssonlab.org/osmFISH/osmFISH_SScortex_mouse_all_cells.loom)
is 1,120,947 bytes. The program verifies its SHA-256 digest before opening
it, then verifies a second digest over the entire reconstructed design.
The repository includes [recorded model answers](predictions.json). It
contains no loom file or measured expression matrix. Keep generated files
local because the prompts contain experimental measurements.

## Expected results

The program writes six CSV files under `scores/` and records input hashes,
software versions and output hashes in `manifest.json`. The following
four-gene averages are rounded to six places. Higher scores are better.

| Evaluation | Recorded answers | Spatially blocked model | Same-section reference model |
| --- | --- | --- | --- |
| T21C reduction in squared error | A 0.064014, G 0.490155, H 0.517854 | Ridge 0.543644 | Ridge 0.549010 |
| T22 AUROC | P 0.760371, Q 0.782066 | Logistic 0.768559 | Logistic 0.802366 |

- `*_summary.csv` reports each method across all test locations. T21C
  computes one minus the squared error ratio to splitting each total
  equally. T22 labels a target positive at one or more detected molecules.
- `*_genes.csv` breaks down results by target. Detection Brier scores
  require probabilities. Pearson correlation is undefined for uniform
  allocations.
- `*_bands.csv` also reports the 180 bins retained from the earlier
  design (`common`), the 37 added after deduplication (`new`) and exclusions
  of each spatial band (`omit_0` through `omit_4`). These exclusions rescore
  existing predictions without refitting the controls.

## Build the evaluation

The source contains 4,839 valid records at 4,363 distinct locations.
At repeated coordinates the pipeline checks agreement on area and all
33 genes, then retains the first row. It converts pixels to micrometers
at 0.065 per pixel and selects 217 squares of side 40 micrometers with
exactly four distinct positions. Seed 217734 shuffles squares, positions
within each square and the pooled T22 rows. Areas and within-square
coordinates are rounded to one decimal after assigning bins.

The blocked models hold out one of five bands along the y axis at a time.
The reference models instead train on 3,495 disjoint positions from the
same section. Both use log-transformed area and eight guide counts with
training-set standardization. Ridge fits log-transformed counts with
alpha 10. Logistic regression fits one classifier per target with C = 1.
These supervised fits use labels unavailable to the unassisted reader.
The bands share one tissue section.

## Supply new answers

```sh
python -B pipelines/osmfish/run.py --source ../osmfish-replay/raw --out ../osmfish-inputs --prepare-only
python -B pipelines/osmfish/run.py --source ../osmfish-replay/raw --out ../osmfish-new --answers ../answers
```

The program never calls a model. `--prepare-only` writes 110 English
adaptations of the original questions under `prompts/` without loading
answers or scoring. Use one page per independent context. The two tasks
share cells, and allocation pages expose totals hidden in detection.

| Condition | Visible information | JSON answer per row |
| --- | --- | --- |
| A | Target totals, local positions and areas | Four arrays of four nonnegative weights |
| G | A plus eight guide genes | Same as A |
| H | G plus a reference table by area quartile | Same as A |
| P | Area and eight guide genes | Four integer percentages from 0 to 100 |
| Q | P plus the reference table | Same as P |

The target order is Gad2, Aldoc, Plp1, Tbr1. Weights are normalized within
each target and multiplied by the measured total. All-zero weights give a
uniform split. For zero totals, `null` is also accepted and stored as four
zeros in the recorded answers. The reference table summarizes the 3,495
other locations by sample size, mean count and detection rate.

Save one JSON array of rows per page in paths such as `../answers/G/01.json`.
Each supplied condition requires pages 01 through 22. Allocation pages
have 10 rows (7 on the last page), detection pages 40 (28 on the last).
Alternatively, supply a single JSON file mapping condition letters to
concatenated row arrays as in `predictions.json`. Any complete subset of
conditions is accepted. Unsubmitted conditions stay unscored.
