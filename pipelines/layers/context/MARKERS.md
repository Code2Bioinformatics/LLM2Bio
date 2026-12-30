# T14 · How much can the strongest marker explain?

**The grid responses cannot be reproduced by always picking the highest
eligible marker score.** Even if we use the answer to pick the best weighted
average of table and grid scores for each spot, that rule can cover at most
139 of 192 spots. With the grid image or grid digits, the reader got 159–165
right per pass. The reader also had coordinates, expression measurements,
neighbour summaries and information about other locations.

[Figure (PDF)](../../../docs/t14-context/markers.pdf) ·
[Try the marker check](https://code2bioinformatics.github.io/LLM2Bio/t14-context/#markers) ·
[Five-input study](README.md) · [Code](markers.py)

This is a post hoc analysis of the [same public draw](README.md#data-and-methods).
It reuses 192 spots in eight human cortical sections from two donors. Each input
was read three times. No new responses were collected. The two fixed rules
predate this analysis. The grouping and bounds were added after seeing results.

![Fixed marker rules and limits, changes by reference rank and all 810 judgments at the 54 spots missed by both maxima.](../../../docs/t14-context/markers-preview.png)

## a · A prediction and an upper bound answer different questions

The [T14 baseline](../../../benchmarks/t14/recipe.py) takes the largest
allowed module score, breaking ties in module order. M1–M7 correspond to L4,
WM, L1, L5, L2, L6 and L3. For R5–R8, omit M3 and M5 and interpret L3 as
the combined L2/3 annotation. Apply the same rule to the seven integer grid
scores in the target cell. Neither rule sees the annotation.

| Fixed rule | Correct / 192 | Mean section macro F1 | Tied maxima | Correct layer among maxima |
|---|---:|---:|---:|---:|
| Table | 103 | 0.5079 | 3 | 104 |
| Grid cell | 111 | 0.5406 | 31 | 129 |

The final column credits every tie containing the reference. The union of
these two sets covers 138 spots. The three shaded rows in the figure give
**upper bounds on correct counts** for increasingly flexible rules. They
use the reference label, so none can be deployed as a blind predictor.
Circles, squares and triangles mark passes 1, 2 and 3 of the grid reader.

For a weight `w` from zero to one, rank every eligible module by
`w × table / 100 + (1 − w) × grid / 9`. A single weight applies to all
modules within a spot. For the reference module to win or tie, its score
must meet or exceed each competitor at the same weight. Intersect these
linear constraints using exact fractions, including equality at the
endpoints. A different weight is allowed for each spot.

- Only T114 joins the 138 covered spots. With the original
  mapping in R5, the L6 reference can win at table weights from
  50/59 through 100/109. Try 88% in the explorer.
- Also letting M5 support L2/3 in R5–R8 raises coverage to 142/192. Either
  M5 or M7 may win for that layer. The best-case accuracy is 74.0%.
- These limits concern the stated maximum rules. They do not bound macro
  F1, richer classifiers or the use of other signals. Only B and D received
  this grid. I and J received full maps.

**What happened at the 50 spots still out of reach?** Across three passes,
both grid formats were correct 84 times, only B was correct 16 times,
only D was correct 16 times and both missed 34 times. Each format therefore
got 100 of 150 judgments right where even the relaxed maximum rule could
never give the reference. These are the `All,blend_l23_miss` rows in
`marker_readings` and `marker_changes`. The 54 spots below also include
T114 and the three spots added by the alternative mapping (T115, T132, T145).

## b · Where did the aligned map change correctness?

The four disjoint groups use the reference label **after** scoring. On 54
spots the reference was absent from both sets of maxima, even counting ties.
The table (A) and aligned map (I) used identical wording. Numbers below count
paired judgments, with each spot read three times.

| Group | Spots | A correct | I correct | Corrected / A wrong | Lost / A correct | Net |
|---|---:|---:|---:|---:|---:|---:|
| Neither maximum, donor 1 | 34 | 52/102 | 73/102 | 25/50 | 4/52 | +21 |
| Neither maximum, donor 2 | 20 | 35/60 | 38/60 | 9/25 | 6/35 | +3 |
| Both donors, neither maximum | 54 | 87/162 | 111/162 | 34/75 | 10/87 | +24 |
| All other spots | 138 | 347/414 | 368/414 | 32/67 | 11/347 | +21 |

The 54 spots contributed 24 of 45 net gains but also 75 of 142 initial errors.
The fraction of errors corrected was 45.3% here and 47.8% elsewhere. Losses
among previously correct calls were 11.5% and 3.2%, respectively. The raw
gain alone cannot establish preferential benefit in this group. R6 lost two
net calls among its five such spots.

We also held the three I passes fixed and tried all six orders for the
three A passes, using one order for all spots. The correction fraction
was 33–34 of 75 errors here and 32–36 of 67 elsewhere. The fraction of
correct calls lost was 9–10 of 87 here and 11–15 of 347 elsewhere.
The net gains stayed at +24 and +21. These are six pairings of the same
answers, with no additional observations.

## c · What repeated at the same spots?

For these 54 spots, I gained 6, 10 and 8 net correct calls in the three
passes. Eighteen spots improved in number of correct readings, five declined
and 31 tied. T069 changed from three L5 errors to three correct L4 calls.
T172 changed from three correct L6 calls to three L5 errors. At 13 spots I
gave the same incorrect label every time. B and D both scored 112/162
here, with 16 corrections and 16 losses between them.

These are descriptive comparisons with unequal opportunities for correction.
The repeated readings share targets, sections and donors. We report counts
and observed variation without treating judgments as independent samples.
The results cannot identify the reader’s reasoning, establish an effect
of distant tissue alone or estimate performance in new donors.

## Reproduce

Run these commands from a checkout. Scoring needs only Python 3.11 or later.
Plotting uses the [same figure dependencies](README.md#reproduce-from-a-checkout).

```sh
python pipelines/layers/context/markers.py --out build/t14/markers
python pipelines/layers/context/marker_figure.py build/t14/figures --tiff
python -m pytest -q tests/test_t14_context.py tests/test_t14_markers.py
```

[markers.csv](../../../docs/t14-context/markers.csv) joins one-to-one to
[spots.csv](../../../docs/t14-context/spots.csv) by anonymous spot code.
It contains seven smoothed, scaled integer scores from the table (0–100)
and seven from the target cell in the 16 × 16 grid (0–9). The latter were
read from the digit prompt and checked against the image palette. We also
recomputed both vectors from the public source files. See the [data credits
and processing](README.md#data-and-methods) and [input recipe](../../../benchmarks/t14/).
The joined table includes annotations and must be kept separate from blind inputs.

The five generated CSVs give fixed scores, coverage limits, per-spot maxima
in module order, repeat counts and all six paired changes. In `marker_spots`,
`blend` and `blend_l23` indicate whether the reference can win or tie.
The rows `both`, `table_only`, `grid_only` and `neither` partition each
sample. Other rows overlap. The figure orders spots by section and spot code.
