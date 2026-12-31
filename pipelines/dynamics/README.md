# T19 · Can two endpoint maps recover three missing dates?

The [T19 study](../../docs/inputs/t19/) uses days 2 and 20 of axolotl
forebrain regeneration to estimate spatial distributions on days 5, 10 and
15. The endpoint mean gave a slightly smaller Jensen–Shannon distance
than the model. The observed date order ranked **fourth of six possible
assignments** for the model. The mean baseline ties on all six.

The [local branching paths](paths/) and [whole-section displacement
fields](fields/) use all five measured sections to illustrate one possible
motion pattern. They contribute no scores to the hidden-date evaluation.

[Study methods](../../reports/METHODS.md#study-design) · [Data source](../../SOURCES.md#artista) · [Other representations](../../reports/representations.csv)

## Recompute the comparison offline

From the repository root, use Python 3.11+ with the
[package and dependencies](../../pyproject.toml) installed. No network access,
model call, external dataset or output directory is needed.

```sh
python -m llm2bio verify t19
python -B pipelines/dynamics/replay.py
python -B pipelines/dynamics/replay.py --conditional
python -B pipelines/dynamics/replay.py --conditional --json
python -B -m unittest -v pipelines.dynamics.test_replay
```

The verifier checks the model and endpoint-mean scores from the recorded
day-by-channel distances. The script recalculates those distances from
grids and evaluates all six date assignments. Add `--conditional` for
the density control and `--json` for machine-readable results.

## Endpoint maps and interpolation baselines

Five sections from one ARTISTA axolotl forebrain regeneration series supplied
one observation per day. Each section was placed on its own relative grid.
Rows run from top to bottom, with the dorsal side at the top. Columns run
from left to right, with the injured side on the right.

Each file maps day strings to four named channels. Each channel is a nested
array of 8 rows and 16 columns. The files separate what was shown, what the
reader returned and what was measured.

| File | Days | Grid values |
| --- | --- | --- |
| [Visible endpoints](data/visible.json) | 2, 20 | Displayed weights divided by 10,000, preserving the original input precision |
| [Reader predictions](data/reader.json) | 5, 10, 15 | Nonnegative integer predictions, normalized per map for scoring |
| [Hidden reference](data/hidden.json) | 5, 10, 15 | Measured probability maps at scoring precision |

The channel order in the result is `density`, `signal_1`, `signal_2`,
`signal_3`. Density records the spatial share of retained cells. The three
signals record the spatial shares of the mean log-transformed expression
of three markers per group, summed within each bin. The signals consequently
depend on local density as well as expression. Each channel sums to one
after normalization. The files contain only aggregate grids and predictions.

For each channel, the controls take the unweighted mean of the endpoints,
interpolate with weight `(day - 2) / 18` on the later endpoint, or copy the
nearest endpoint. All controls use the same two rounded maps as the reader.
Each comparison uses the square root of the base-2 Jensen–Shannon divergence
over the 128 bins. Lower distances indicate closer distributions. Each of the
12 day and channel combinations receives the same weight.

| Method | Mean JS distance | Rank of observed order | Assignments tied for best | Individually closest dates |
| --- | ---: | ---: | ---: | ---: |
| Reader | 0.284152392425 | 4 | 1 | 0/3 |
| Endpoint mean | 0.283858906621 | 1 | 6 | 1/3 |
| Linear interpolation | 0.298440353479 | 4 | 1 | 0/3 |
| Nearest endpoint | 0.338380305048 | 3 | 2 | 1/3 |

The [baseline sensitivity analysis](../../reports/controls.csv) also
reports a discrete bridge between the two endpoint distributions
(mean JS distance 0.281285). This script computes the three controls
shown in the table from the two visible maps.

### What the timing test measures

For each predicted date and each possible reference date, average the four
channel distances. This gives a 3 × 3 cost matrix. Each assignment picks
one entry in each row and column, and its cost is their mean. An assignment
of `[10, 5, 15]` compares the prediction for day 5 with the observation for
day 10, the prediction for day 10 with day 5 and the last prediction with
day 15. This was the reader's lowest-cost assignment at 0.274888717510.

The rank is one plus the number of assignments with a cost lower than the
observed order's cost by more than 1e-10. **The mean control ties on all six
assignments** because it gives the same prediction on all three days.
Individually closest dates use row minima with fractional credit for ties,
without requiring distinct matches. The JSON also reports the cosine between
successive changes. It is null when either change vector has zero norm.

## Density control · How much does measured cell density explain?

The [conditional rate grids](data/conditional.json) contain two visible endpoint
rate maps per signal group, the common-bin mask and three readings for
each input condition. Both conditions estimated local expression per cell
as a percentage of the whole-section mean. The endpoint rates were shrunk
toward 100 and rounded before display.

- **E** received only endpoint information.
- **H** also received measured spatial density at the three hidden dates.

For distribution scoring, multiply each estimated rate grid by the indicated
density grid, then renormalize. The measured-density calculation uses hidden
reference information for both E and H. The predicted-density calculation
uses the reader's density estimates from the endpoint maps. H is excluded
from that calculation because its inputs already contained measured
intermediate density.

| Reader inputs | Density used in scoring | Mean JS distance |
| --- | --- | ---: |
| E | Predicted | 0.296435900032 |
| E | Measured | 0.152447928781 |
| H | Measured | 0.136104018777 |

Each value averages three readings of three signals on three dates.
The JSON distinguishes this average of scores from a separate score for
the binwise median prediction. The main comparison includes density as a
fourth channel, so its aggregate has a different denominator.

The conditional timing test uses **root mean squared error of rates** on the
83 bins containing at least 20 cells on every hidden date. The replay
recovers the reference rate as `100 × signal probability / density probability`
within that mask. It averages the three daily errors for each assignment.
The observed order ranked second for all three E readings and first for all
three H readings. Linear interpolation of rates also placed it first.

## Scope and checks

Scoring uses aggregate maps and recorded predictions. It omits individual
cell measurements, identifiers, absolute coordinates and raw tissue images.
Section boundaries and composition can differ across days. Neither experiment
tracks cells or measures physical displacement.

The tests compare all 12 reader and 12 endpoint-mean contributions with the
released evidence, check the six assignments and ties, validate normalization
and verify that the two density conditions remain separate.
