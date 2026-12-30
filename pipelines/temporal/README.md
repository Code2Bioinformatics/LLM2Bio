# Temporal ordering and gene ranking in the Cuomo cohort

This offline analysis replays two evaluations from saved model predictions and
ranked statistical summaries. T02 asks whether scores order cells by collection
day. T12 asks whether scores rank genes by the strength of their time effect in
a held-out group of donors. Both use the same differentiation study.

## Run and verify

Start in the repository root with Python 3.11 or later, NumPy 1.26 or later and
SciPy 1.11 or later installed. The script reads the four CSV files beside it in
`data/`. It needs no model, network access, project installation or downloads.

```sh
python -B pipelines/temporal/run.py --check
```

The command prints both analyses and runs 99 numeric checks against the study
results. It also checks rank continuity, group sizes, resampling coverage,
the original targets recovered from the resampling tables and agreement with
SciPy. Omit `--check` to skip the 99 reference checks. Neither command writes
results by default. To save all 11 tables, choose a fresh directory.

```sh
python -B pipelines/temporal/run.py --check --output-dir runs/temporal
```

The exporter refuses to replace existing result files. For input preparation
on your own data, see the separate portable examples for
[T02](../../benchmarks/t02/README.md) and [T12](../../benchmarks/t12/README.md).

## Source and scope

[Cuomo, Seaton, McCarthy et al. (2020)](https://doi.org/10.1038/s41467-020-14457-z)
sampled induced pluripotent stem cells during differentiation toward definitive
endoderm. The upstream analysis used `raw_counts.csv.zip` and
`cell_metadata_cols.tsv` from [Zenodo 3625024](https://zenodo.org/records/3625024)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) and the paper's
Supplementary Data 2. This release transforms the resulting study records into
anonymous ranks, sampling days and experiment multiplicities.

Days 0, 1, 2 and 3 correspond to baseline and 24, 48 and 72 hours. Different
cells were sampled each day. Collection day is a proxy for developmental
progress. The balanced subset has 12 cells per donor per day. Discovery used
32 donors in seven experiments and validation used 32 other donors in eight
other experiments. Each side contains 1,536 cells.

The CLI reads only the following files. Ranks start at 1, increase with score
and preserve ties. A vector field contains space-separated integers.

| File | Rows | Contents |
| --- | ---: | --- |
| [time_orders.csv](data/time_orders.csv) | 288 | T02 global ranks, sorted separately within each method, anonymous experiment A-H and day |
| [panel_ranks.csv](data/panel_ranks.csv) | 192 | T12 model, control and reference ranks for two 96-gene panels, with discovery abundance strata 1-4 |
| [validation_ranks.csv](data/validation_ranks.csv) | 1,427 | Distinct eight-experiment resampling counts and the two corresponding pooled validation target rankings |
| [discovery_ranks.csv](data/discovery_ranks.csv) | 916 | Distinct seven-experiment resampling counts and the corresponding discovery cell and pooled statistic rankings for each panel |

For T02 the study team ranked the recorded predictions and numerical controls
before sorting the lists. Positions in different lists cannot be matched to
individual cells. T12 keeps a common anonymous gene order within each panel
across its three files. The two resampling files store only the order of
aggregate effects for experiment combinations used by the study. They let the
script reconstruct the seeded draws and recompute paired correlations. A count
of two gives an experiment double weight. Each stored combination contains at
least two distinct experiments.

No source identifiers, expression profiles, raw measurements, input pages or
model transcripts are included. The rank tables support scoring and the
specified sensitivity analyses. They cannot reconstruct the original data
processing, generate new model answers, recover absolute score calibration or
supply T12 effects for arbitrary new experiment combinations.

## T02 | Ordering by collection day

The scored subset has three cells per validation donor per day, or 384 cells.
The original preprocessing used all 1,536 validation cells as unlabeled
context. C07 was selected during development on
[H9](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE75748) before the
Cuomo comparison. The two model runs returned integer scores from 0 to 100.

- **C00** used a bar display for individual markers in three ordered groups.
  Each positive value was ranked among positive values for that marker. Zeros
  stayed zero.
- **C07** used four groups of eight markers. Each group supplied the average
  percentile after smoothing over the cell and its 14 nearest neighbors in a
  20-component embedding, plus the unsmoothed fraction of detected markers.
  Both fields appeared as integer percentages.
- **HVG_PC1** used the first principal component of 1,500 highly variable
  genes. Its sign was chosen to agree with the late-minus-early contrast
  from the unsmoothed four-group panel.
- **legacy_stage** and **wide_stage** use a weighted mean of stage positions
  `(0, 0.4, 1)` and `(0, 0.3, 0.55, 1)`, respectively. The weight of each
  group is its mean percentile on the unit scale plus 0.02. The suffix
  `_sm` indicates smoothed percentiles.
- **page_Avg** uses only the displayed C07 average percentages plus 2 as
  weights for positions `(0, 30, 55, 100)`. **page_Avg_int** rounds that
  estimate to the nearest integer before ranking.

### Paired results

| Method | Kendall tau-b | C07 minus method | Paired 95% interval | Days 2-3 accuracy |
| --- | ---: | ---: | --- | ---: |
| C00 | 0.72941889 | +0.03772290 | [+0.01780631, +0.06228528] | 0.66037326 |
| C07 | 0.76714179 | - | - | 0.77761502 |
| HVG_PC1 | 0.78513807 | -0.01799628 | [-0.04362447, +0.00256642] | 0.84450955 |
| legacy_stage_sm | 0.76716643 | -0.00002464 | [-0.01382203, +0.01508024] | 0.79318576 |

C07 improved on C00 within six of eight experiments. Days 2-3 contributed
1,080.5 of the 1,122.5 net pair points gained. Smoothing the fixed three-group
rule alone increased tau-b by 0.04083609. The C07 revision changed the
markers, display and smoothing together. The gain measures their combined
effect in the revised workflow.

The near tie between C07 and `legacy_stage_sm` hides different errors. Among
55,296 cross-day pairs, C07 reversed 3,362 and tied 147. It also had 1,329
same-day score ties. The smoothed rule reversed 3,188 with no ties. Tau-b
divides concordant minus discordant pairs by the geometric mean of the
number of cross-day pairs and the number of pairs with different scores.
Using all pairs in place of the second count gives the sensitivity metric
`fixed_denominator`, 0.75940381 for C07 and 0.76716643 for the smoothed rule.

All six day pairs are evaluated, with half credit for tied predictions.
`adjacent_mean` weights the three adjacent comparisons equally. For each of
5,000 draws (seed 396453), eight whole experiments are sampled with replacement.
The same multiplicities apply to both methods and to both members of every
cell pair, including pairs across experiments. Intervals are the 2.5th and
97.5th percentiles of the resulting paired differences. The within-experiment
and leave-one-experiment-out results keep scores fixed. Neighbors may span
experiments, so omission does not refit the embedding or smoothing.

The seven output tables are `time_scores.csv`, `time_deltas.csv`,
`time_preprocessing.csv`, `time_blocks.csv`, `time_day_pairs.csv`,
`time_adjacent.csv` and `time_revision.csv`.

## T12 | Ranking time-variable genes

Each panel samples 24 genes per discovery abundance quartile from eligible
unique symbols detected in at least 10% of pooled observations. The second
panel excludes the first panel's genes. The input comparison was added after
the initial panel analysis. Both panels reuse the same donors and experiments.

The target ranks the validation time effect after pooling 12 cells per donor
and day, normalizing to 10,000 counts, applying `log1p` and subtracting each
donor's four-day mean. The effect is the share of total variation explained
by day. It captures nonmonotonic changes as well as increasing or decreasing
trends. For daily means `m`, sample standard deviations `s` and equal daily
sample size `n`, the direct statistic is

```text
between = n * sum((m - mean(m)) ** 2)
within  = (n - 1) * sum(s ** 2)
eta2    = between / (between + within)
```

**P** saw daily means and sample standard deviations from centered discovery
pools (32 per day). **C** saw daily means, sample standard deviations and
detection percentages from individually normalized cells (384 per day).
**D** saw both summaries. The target always uses the held-out donor pools.

**partial** and **cell_eta** rank the corresponding full-precision discovery
statistics. **page_P** and **page_C** rank direct calculations from the
displayed means and sample standard deviations rounded to four decimals.
The study team computed these statistics before export. The script combines
their midranks to obtain **mean_rank** from the full-precision pair and
**page_D** from the displayed pair. Other controls rank the discovery
detection effect, Friedman statistic, cell-level Kruskal-Wallis statistic
and mean pooled abundance. `validation_cell` supplies an alternative target
for a separate sensitivity check.

### Spearman correlation with the held-out target

| Ranking | Panel 1 | Panel 2 |
| --- | ---: | ---: |
| P | 0.83696087 | 0.80905758 |
| C | 0.86777877 | 0.84366670 |
| D | 0.85741707 | 0.81631352 |
| partial | 0.82797070 | 0.80755562 |
| cell_eta | 0.87399620 | 0.85210255 |
| mean_rank | 0.85859347 | 0.83302245 |
| page_P | 0.82814704 | 0.80755562 |
| page_C | 0.87417254 | 0.85210255 |
| page_D | 0.85880953 | 0.83302245 |

| Panel | C minus P | Gene interval | Validation experiment interval | page_C minus page_P |
| --- | ---: | --- | --- | ---: |
| 1 | +0.03081790 | [+0.00024474, +0.06700299] | [+0.01348524, +0.04665629] | +0.04602550 |
| 2 | +0.03460912 | [+0.00245173, +0.07617568] | [+0.01046046, +0.05613228] | +0.04454693 |

The model gain fell short of the direct gain by 0.01520760 and 0.00993782.
The direct cell statistic exceeded C on both panels. On panel 2 all three
model runs recovered eight of the top ten and 15 of the top 20, yet C and P
differed at 90 of 96 rank positions. On that panel the three displayed
arithmetic controls have exactly the same rankings as their full-precision
counterparts. On panel 1, rounding changed two ranks for the cell statistic.

### Uncertainty and resampling

- Spearman correlation uses midranks. Top-set overlap gives fractional
  membership to ties at the cutoff. Local comparisons sort by discovery
  abundance, then compare ranks in groups of eight and direction in
  nonoverlapping adjacent pairs.
- Each panel uses seed 300116. For each stratum the code draws 5,000
  permutations and then 3,000 bootstrap samples of 24 genes. The one-sided
  permutation probability is `(1 + exceedances) / 5001`, counting ties.
  The gene intervals describe sensitivity to which genes were selected.
  Genes can be correlated and are not independent biological replicates.
- Validation intervals use 2,000 draws of eight experiments (seed 66173),
  holding predictions fixed and varying the target. The same draws enter
  both sides of each difference. All intervals use percentile endpoints.
- A separate sensitivity analysis uses 2,000 draws of seven discovery
  experiments (seed 204516). Only the full-precision arithmetic controls
  were refit upstream. Their rankings are evaluated against either the
  original target or the corresponding validation draw. For panel 2 the
  cell-minus-pooled difference was positive in 1,884 of 2,000 joint draws,
  with interval [-0.00835662, +0.10375848]. Reader variability is unmeasured.

The four output tables are `panel_scores.csv`, `panel_deltas.csv`,
`panel_input_gains.csv` and `panel_resampling.csv`.

