# T21 and T22 · What can guide genes reveal about masked RNA?

[Codeluppi et al. (2018)](https://doi.org/10.1038/s41592-018-0175-z) measured
RNA in mouse somatosensory cortex. [T21](../../docs/inputs/t21/) asks how
to allocate four measured gene totals among the four cells in each of 217
bins. [T22](../../docs/inputs/t22/) hides those totals and asks which of the
same 868 cells contain at least one detected molecule of each target. Keep the
two sets of questions separate because T21 reveals information hidden in T22.

## Main comparison · 29 guides, maps and 302 reference cells

The model saw exact counts for 29 guides, section and local maps for eight
of those guides, and target summaries from 302 other cells in the same section.
These reference cells lay outside every local view with at least 40 µm of
additional clearance. The summaries grouped the same cells by area, guide
sum and leading marker. T21 used mean counts and T22 used detection rates.

The supervised baselines used cell area and **eight guides**, training on
four spatial bands and holding out the fifth in turn. T21 rescaled ridge
predictions to each known total. T22 used logistic regression. These methods
share the test cells and metrics with the model but have different inputs.

| Evaluation | Model | Spatially blocked baseline |
| --- | ---: | ---: |
| T21 · Reduction in squared error relative to an equal split | 0.57598437 | Ridge 0.54364420 |
| T22 · Mean AUROC across targets | 0.81157392 | Logistic 0.76855939 |

From the repository root with Python 3.11+, install the package once. The
three scoring commands work offline without the loom file or a model call.

```sh
python -m pip install -e .
python pipelines/osmfish/replay.py
python -m llm2bio verify t21
python -m llm2bio verify t22
```

[replay.py](replay.py) checks the catalog evidence and prints each gene's
scores. For T21, it sums squared errors over 217 bins for each gene and
subtracts the ratio to equal-split error from one. For T22, it computes each
AUROC from 868 scores and binary labels. Both tasks weight the four genes
equally. The baseline evidence contains four fitted scores. Its alphabetical
gene order starts with Aldoc, while the model's target order starts with Gad2.
The script aligns them by name. The two `verify` commands check the task means.

The linked English examples each cover 31 fields. The [representation
table](../../reports/representations.csv) lists the other inputs on these
targets. Moving from an eight-guide table to the full input changes the panel,
maps and reference information together. The score difference cannot isolate
the effect of the maps.

## Eight-guide ablations and baseline fits from the loom file

[run.py](run.py) reconstructs five **text-only** conditions on the measured
osmFISH cells and refits the blocked baselines above. Its optional area-based
summaries use all **3,495** non-query positions. The 29-guide model answers
and 302-cell summaries belong to the separate main comparison above.
The [T21](../../benchmarks/t21/) and [T22](../../benchmarks/t22/) teaching
recipes also use eight guides, with synthetic examples.

Install the `osmfish` extra. Choose `--download` to fetch the
[Linnarsson Lab data](https://linnarssonlab.org/osmFISH/availability/) or
`--source` to use a local copy. Give each command a new or empty output
directory outside the checkout.

```sh
python -m pip install -e ".[osmfish]"
python -B pipelines/osmfish/run.py --download --out ../osmfish-ablations
python -B pipelines/osmfish/run.py --source ../osmfish-ablations/raw --out ../osmfish-offline
```

The [source file](https://linnarssonlab.org/osmFISH/osmFISH_SScortex_mouse_all_cells.loom)
is 1,120,947 bytes. The program verifies its SHA-256 digest before opening
it, then verifies a second digest over the entire reconstructed design.
The [recorded answers](predictions.json) cover only A, G, H, P and Q.
Keep generated files local because the prompts contain experimental measurements.

### Which measurements help in a table?

For allocation, adding eight guide counts to cell geometry and known totals
(G vs A) raised the error reduction from 0.0640 to 0.4902. Including the
area-based reference (H vs G) raised it to 0.5179. For masked detection,
adding that reference (Q vs P) raised mean AUROC from 0.7604 to 0.7821.

The program writes six CSV files under `scores/` and records input hashes,
software versions and output hashes in `manifest.json`. The following
four-gene averages are rounded to six places. Higher scores are better.

| Evaluation | Recorded answers | Spatially blocked model | Same-section reference model |
| --- | --- | --- | --- |
| T21 reduction in squared error | A 0.064014, G 0.490155, H 0.517854 | Ridge 0.543644 | Ridge 0.549010 |
| T22 AUROC | P 0.760371, Q 0.782066 | Logistic 0.768559 | Logistic 0.802366 |

The [baseline sensitivity analysis](../../reports/controls.csv) compares
the 29-guide model with these same-section reference fits. The fitted
controls use individual target measurements from 3,495 cells. The model
receives only group summaries from 302 reference cells.

- `*_summary.csv` reports each method across all test locations. The `T21C`
  filename prefix identifies the four-cell allocation task. T21
  computes one minus the squared error ratio to splitting each total
  equally. T22 labels a target positive at one or more detected molecules.
- `*_genes.csv` breaks down results by target. Detection Brier scores
  require probabilities. Pearson correlation is undefined for uniform
  allocations.
- `*_bands.csv` also reports the 180 bins without duplicate records
  (`common`), the 37 with duplicate records (`new`) and exclusions of each
  spatial band (`omit_0` through `omit_4`). These exclusions rescore
  existing predictions without refitting the controls.

### How are the controls fitted?

The source contains 4,839 valid records at 4,363 distinct locations.
At repeated coordinates the pipeline checks agreement on area and all
33 genes, then retains the first row. It converts pixels to micrometers
at 0.065 per pixel and selects 217 squares of side 40 micrometers with
exactly four distinct positions. Seed 217734 shuffles squares, positions
within each square and the pooled T22 rows. Bins use full-precision
coordinates. The tables show areas and local coordinates to one decimal.

The blocked models hold out one of five bands along the y axis at a time.
The reference models train on 3,495 disjoint positions from the
same section. Both use log-transformed area and eight guide counts with
training-set standardization. Ridge fits log-transformed counts with
alpha 10. Logistic regression fits one classifier per target with C = 1.
These supervised fits use labels unavailable to the unassisted reader.
The bands share one tissue section.

### Supply answers for the text-only ablations

```sh
python -B pipelines/osmfish/run.py --source ../osmfish-ablations/raw --out ../osmfish-inputs --prepare-only
python -B pipelines/osmfish/run.py --source ../osmfish-ablations/raw --out ../osmfish-eval --answers ../answers
```

The program never calls a model. `--prepare-only` writes 110 English
question pages under `prompts/` without loading answers or scoring.
Use one page per independent context. The two tasks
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
