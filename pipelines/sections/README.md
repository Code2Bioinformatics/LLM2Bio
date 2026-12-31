# T01 · Ordering tissue sections by time

[Study input](../../docs/inputs/t01/) · [ARTISTA source](../../SOURCES.md#artista) · [Task results](../../reports/RESULTS.md) · [Trial records](trials.csv)

The model put five axolotl forebrain sections in the right order in **three
of three shuffles** of the cell-density maps. Sorting by total cell count
also recovered the order. The shuffles reuse one section per day at 2, 5,
10, 15 and 20 days after injury. Cell yield and tissue geometry can reveal
time, so the result alone cannot establish recognition of regeneration.

## Run offline

From the repository root with Python 3.11 or later, run

```sh
python -B pipelines/sections/replay.py
```

The script verifies the local trial checksum, validates each permutation
and compares both rates with `llm2bio.verify("t01")`. The catalog points to
the model and control evidence. One count ordering is stored in the trial
table. The script translates that ordering into each display's letters.
It scores the recorded answers without reprocessing images or fitting any
models. Add `--json` for the scores of individual trials.

To check all three time-related comparisons and their 19 input conditions,
use the [temporal replay](../temporal/) with NumPy and SciPy installed.

```sh
python -B pipelines/temporal/run.py --check --with-sections
```

## Four ARTISTA inputs in the task summary

| Display | Exact orders | Correct pairs | Role |
| --- | ---: | ---: | --- |
| Cell positions at a common scale | 3/3 | 30/30 | Task summary |
| Seven expression modules | 1/3 | 27/30 | Extension |
| Density, outlines and expression modules | 2/3 | 29/30 | Extension |
| Combined views with 7,500 sampled cells per section | 2/3 | 29/30 | Count ablation |

The three displays with expression share the same permutations. Both
combined views reversed days 2 and 5 in one shuffle. The density-only
displays use different permutations. These are exploratory comparisons
on the same five sections. The [condition table](../../reports/representations.csv)
records the four exact-order rates. The exploratory count control uses
only the total number of cells in each section, sorted from low to high.
The model saw one point per cell and could also use local density and shape.

## Controls and other tissues

The [trial table](trials.csv) contains **151 model responses** and **39
rule outputs**. The `role` column distinguishes the task summary, ablations,
controls, extensions, baseline rules and replication on subsets. Trial
IDs identify records. Each experiment and condition has its own summary.

| Cohort | Stages | Model responses | Rule outputs |
| --- | --- | ---: | ---: |
| [ARTISTA axolotl forebrain](https://db.cngb.org/stomics/datasets/STDS0000056) | Days 2, 5, 10, 15 and 20 | 30 | 3 |
| [Chick heart, GSE149457](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149457) | Days 4, 7, 10 and 14 | 30 | 5 |
| [Mouse myocardial infarction, GSE165857](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE165857) | Days 1, 3, 5 and 7 | 11 | 1 |
| [Mouse ischemic stroke, GSE233814](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE233814) | Control and days 1, 3 and 7 | 56 | 26 |
| [Mouse muscle regeneration, GSE161318](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE161318) | Days 2, 5 and 7 | 11 | 1 |
| [Mouse brain aging, GSE287202](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE287202) | Postnatal day 21, 12–15 weeks and 28 months | 13 | 3 |

| Diagnostic or extension | Exact orders | Correct pairs |
| --- | ---: | ---: |
| ARTISTA hemisphere summaries | 0/3 | 15/30 |
| ARTISTA with 6,500 points per section | 1/5 | 45/50 |
| Same point count with matched bounding boxes | 2/5 | 47/50 |
| Equal-area silhouettes | 0/5 | 45/50 |
| Chick heart marker maps | 5/5 | 30/30 |
| Chick heart outlines | 0/5 | 25/30 |
| Mouse marker maps across four cohorts | 12/12 | 81/81 |
| Mouse expression shuffled within sections | 3/4 | 26/27 |
| Mouse expression-matched random genes | 7/12 | 71/81 |
| Stroke with an alternate day-7 section | 0/3 | 12/18 |

The 6,500-point geometry ablations change several visual cues together.
The chick sets share the day-14 section. Mouse displays reuse sections
within each cohort. In stroke, replacing the day-7 section also changes
the anatomical plane. The `stroke_planes` experiment compares marker
and regional summaries with either or both day-7 sections. Its 42 readings
reuse the same material. Pooling these trials would overstate the number
of biological replicates.

## Scoring

`display_stages` lists stage ranks in display order, starting at A. The
model saw no ranks. Each `answer` lists all letters from earliest to
latest. A nondecreasing order earns an exact match. Pair accuracy excludes
equal-stage pairs. A stroke display with both day-7 sections has nine
eligible pairs. Six brain sections in three age groups have twelve.

Kendall’s τ-b divides correct minus reversed pairs by the geometric mean
of eligible and total pairs. Spearman’s ρ correlates predicted positions
with reference midranks. The script pools pair counts within a condition
and averages correlations across displays. Tied reference stages can
give τ-b below one even for an exact order.
