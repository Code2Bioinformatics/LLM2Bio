# T02 and T12 · Ordering cells and ranking genes

[Cell input](../../docs/inputs/t02/) · [Gene input](../../docs/inputs/t12/) · [Data sources](../../SOURCES.md#differentiation) · [Task results](../../reports/RESULTS.md)

How well does a model order cells by collection day? Can it rank genes by
the size of their time effect in other donors? The two questions use the
same differentiation study but different biological units and metrics.

| Task and input | Model | Numerical comparison | Score | Model minus comparison |
| --- | ---: | --- | ---: | ---: |
| T02 · Marker traces and day references, Kendall’s τ-b | 0.784139 | First principal component of highly variable genes | 0.785138 | −0.000999 |
| T12 · Curves and daily values, Spearman’s ρ | 0.853941 | Cell-level η² | 0.852103 | +0.001839 |

Both gaps are small. The interval for each gap includes zero when
resampling validation experiments. These displays come from exploratory
comparisons on the same cases within each task.

## Run offline

From the repository root, use Python 3.11 or later with NumPy 1.26 or
later and SciPy 1.11 or later. This command checks the two comparisons,
[ARTISTA section ordering](../sections/) and all **19 input conditions**
in these three tasks.

```sh
python -B pipelines/temporal/run.py --check --with-sections
```

Omit `--with-sections` to run only T02 and T12. Add `--output-dir runs/temporal`
to export 13 CSV files to a fresh directory. The script refuses to overwrite
results. It writes no files by default.

The replay checks input checksums, validates ranks and compares each endpoint
with `llm2bio.verify`. It locates the model and comparison files through
`llm2bio.catalog`. The two sides can use different anonymous row orders, so
the script checks the joint distribution of prediction and target ranks
separately for each side. The `--check` option also checks every condition
against the [representation table](../../reports/representations.csv) and
tests numerical controls and resampling results.

## Study design

[Cuomo et al.](https://doi.org/10.1038/s41467-020-14457-z) sampled different
cells during differentiation of human induced pluripotent stem cells toward
definitive endoderm on days 0, 1, 2 and 3. The study inputs came from
[Zenodo 3625024](https://zenodo.org/records/3625024)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) and the paper’s
Supplementary Data 2. Discovery used 32 donors in seven experiments. Validation
used 32 other donors in eight other experiments. Each group contributed
12 cells per donor per day, or 1,536 cells.

### T02 · Single-cell ordering

The task scores 384 validation cells, three per donor per day. Collection
day approximates developmental progress. The model assigned each cell a
score from 0 to 100. The comparison used the first principal component of
1,500 highly variable genes across the 1,536 validation cells. A late-minus-early
marker contrast oriented the component.

| Display on 384 cells | τ-b | Days 2–3 accuracy |
| --- | ---: | ---: |
| Marker traces, four day references and module values | 0.784139 | 0.824110 |
| Two marker heatmaps with day references | 0.780605 | 0.828830 |
| Paired intensity and detection bars with the table | 0.771645 | 0.798123 |
| Smoothed module table | 0.767142 | 0.777615 |
| Bars for 16 markers | 0.729419 | 0.660373 |
| Highly variable gene PC1 | 0.785138 | 0.844510 |

The module table groups 32 markers into four developmental programs.
Positive values become within-gene percentiles and zeros stay zero.
Intensity averages the query and 14 neighbors in an embedding built from
the unlabeled validation cells. Detection uses the query alone. The traces
also show individual genes and four labeled averages from discovery donors.
The difference from the module table combines new information, layout and
instructions. It does not isolate a plotting effect.

**Preprocessing controls.** Three- and four-group stage estimates weight
positions `(0, .4, 1)` and `(0, .3, .55, 1)` by mean percentiles plus 0.02.
The suffix `_sm` denotes smoothing. The `page_mean` rule uses displayed
intensity values, and `page_mean_int` rounds the result. Smoothing alone
raised the three-group rule’s τ-b by 0.04084. The module table gained
0.03772 over marker bars. Days 2–3 contributed 1,080.5 of the 1,122.5 net
pair points in that comparison.

**Replication on additional cells.** A separate sample of 192 cells
excludes all 384 queries and shares their donors, experiments and smoothing
population. The heatmap and module table scored 0.781745 and 0.772030.
The difference was +0.009715 with a paired 95% interval of
[−0.020558, +0.042477].

**Scoring.** Kendall’s τ-b adjusts for ties in days and predicted scores.
Cross-day accuracy gives ties half credit. The replay evaluates all six
day pairs and weights adjacent pairs equally in `adjacent_mean`.
Experiment intervals use the same eight resampled blocks for both
methods and both members of each cell pair. Display comparisons use 2,000
draws with seed 855531. Marker-panel and smoothing controls use 5,000
draws with seed 396453. The `draws` column identifies the design. Omitting
an experiment keeps the embedding and predictions fixed.

### T12 · Time-variable genes

Panel 2 contains the 96 genes in the task summary. Panel 1 tests another
96 genes from the same donors. Each panel contains 24 genes per discovery
abundance quartile. Curves show centered means and detection across four
days. The accompanying table gives daily means, sample standard deviations
and detection rates from 384 discovery cells per day.

The target pools 12 validation cells per donor and day, normalizes each
pool to 10,000 counts, applies `log1p` and subtracts each donor’s four-day
mean. The target ranks genes by the fraction of variation explained by day.
The comparison estimates the same fraction using individual discovery
cells. For daily means `m`, sample standard deviations `s` and equal daily
sample size `n`, the statistic is

```text
between = n * sum((m - mean(m)) ** 2)
within  = (n - 1) * sum(s ** 2)
eta2    = between / (between + within)
```

| Input or control | Panel 2 ρ | Panel 1 ρ |
| --- | ---: | ---: |
| Curves and daily values | 0.853941 | — |
| Daily cell table | 0.843667 | 0.867779 |
| Cell strips and donor bars | 0.830232 | 0.858863 |
| Same strip and donor values as text | 0.819771 | 0.847678 |
| Strips with gene names | 0.836961 | 0.851947 |
| Named strips with lineage and time | 0.825002 | 0.864985 |
| Names and lineage without expression | 0.059547 | 0.191283 |
| Sequential tiles, mean of two readings | 0.847303 | — |
| Diverging tiles, mean of two readings | 0.845757 | — |
| Curves and table with donor heatmaps | 0.819226 | — |
| Cell-level η² | 0.852103 | 0.873996 |
| Donor-level η² | 0.807556 | 0.827971 |

**Interpretation.** Curves and values scored 0.010275 above the cell table.
The gene interval was [−0.009823, +0.034088] and the validation experiment
interval was [+0.000776, +0.020517]. Page composition and instructions also
changed. The prespecified donor-heatmap extension scored 0.024441 below the
table. The task summary uses the exploratory curves condition. Its top-ten
overlap was seven genes, compared with eight for cell-level η².

**Controls.** The model also received donor-pool summaries and a combined
cell and donor table. Arithmetic controls include η² computed from full
precision or displayed statistics, the mean of their cell and donor ranks,
detection, Friedman, Kruskal–Wallis and abundance. On panel 2 the direct
cell-minus-donor gain was 0.044547. The corresponding model gain was
0.034609. Top-set overlaps split ties at the cutoff. The tile results
average the two correlations after ranking each reading separately.

**Sensitivity.** The replay uses 3,000 within-quartile gene resamples
and 5,000 permutations per panel with seed 300116. Genes may be coexpressed.
Validation intervals vary the pooled target across 2,000 draws of eight
experiments with seed 66173. A separate analysis varies the arithmetic
controls across 2,000 draws of seven discovery experiments with seed 204516.
On panel 2 the cell-minus-donor difference was positive in 1,884 of 2,000
joint draws. All intervals use the 2.5th and 97.5th percentiles and keep
model answers fixed. They do not measure variation across readers.

## Anonymous rank files and outputs

| File | Rows | Contents |
| --- | ---: | --- |
| [time_orders.csv](data/time_orders.csv) | 384 | Five displays and seven numerical methods for 384 cells, by experiment and day |
| [time_replication.csv](data/time_replication.csv) | 64 | Two displays for 192 additional cells, by experiment and day |
| [panel_ranks.csv](data/panel_ranks.csv) | 192 | Two gene panels with prediction, reference and control ranks and abundance strata |
| [panel_displays.csv](data/panel_displays.csv) | 16 | Separate display readings in each panel’s anonymous gene order |
| [validation_ranks.csv](data/validation_ranks.csv) | 1,427 | Experiment multiplicities and corresponding validation target ranks |
| [discovery_ranks.csv](data/discovery_ranks.csv) | 916 | Multiplicities and discovery statistics for the two panels |

Ranks start at one and preserve ties. T02 sorts each method’s list separately
within an experiment and day. Positions cannot link individual cells across
methods. T12 preserves a common anonymous gene order per panel. Resampling
files hold the distinct experiment combinations used for the specified draws.
A multiplicity of two gives one experiment double weight.

The export includes `summary.csv`, `representations.csv`, seven `time_*.csv`
tables and four `panel_*.csv` tables. Use `n` to separate T02 samples and
`panel` to separate T12 gene sets. The replay scores saved ranks. It cannot
reconstruct raw expression, refit smoothing or generate new model answers.
For portable examples see the [T02](../../benchmarks/t02/) and
[T12](../../benchmarks/t12/) recipes.
