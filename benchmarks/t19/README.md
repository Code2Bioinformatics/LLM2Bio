# T19 - Spatial interpolation and forecasting

This portable reference implementation handles one signal per question.
The small synthetic example exercises conditional prediction and makes no
claim about experimental performance.

## Data and visibility

The [ARTISTA atlas](https://db.cngb.org/stomics/artista/) provides axolotl
brain regeneration sections (STDS0000056). The experiment retained 46,189
cells across one section each at days 2, 5, 10, 15 and 20 after injury.
For each section, scale each coordinate between its 0.5 and 99.5 percentiles,
clip to the unit interval and bin into 8 rows and 16 columns. Dorsal is up,
injury is on the right. Each hidden section supplies a reference distribution.
The score measures spatial patterns at the grid level across sections.
See [stVCR](https://www.nature.com/articles/s41592-026-03010-3) for related
work with observed times, a different evaluation design.

Use the three objects in [example.json](example.json) separately.

- For prepare(data), set mode to "mass", "E" or "H". Set channel to "cells"
  or one of "ATF3/TNC/S100A10", "SOX2/NES/SLC1A3", "DCX/GAP43/NPTX1".
  Provide anchors keyed by decimal day strings and targets as a list of day
  strings. Each frame has mass, a grid of cell counts or sums of per-cell
  mean log1p marker counts. All grids have the same even width and shape.
- In mass mode visible grids are scaled to 10,000 by largest remainders.
  The three scenarios show days 2 and 20 (A), add 10 (B), or show days
  2 through 15 and forecast 20 (C). Targets are the remaining days.
- E and H use marker channels, endpoints 2 and 20, and additional cells
  grids of observed counts in each frame. Visible rates divide the local
  per-cell signal by the section mean, shrink with ten virtual cells at
  that mean, multiply by 100 and round. Only H exposes target_cells,
  a dictionary mapping target day strings to measured count grids.
- For score(reference, prediction), reference has mode and frames keyed by
  target day in the same raw format as anchors. Prediction maps exactly
  those days to mass grids or per-cell rate grids. Missing days, shape
  errors, negative or nonfinite values and zero-total grids raise ValueError.
  Predictions are capped by validation at 100000 per bin in all modes.
  Rates must also yield positive mass on occupied bins.

## Evaluation and controls

The [T19 study](../../docs/inputs/t19/) uses mass mode with anchors at days 2 and 20 (scenario A).
Run each of the four channels separately and average `mean.js_distance`
across channels. This weights the 12 day-by-channel distances equally.
The study comparison uses `baseline(data, method="mean")`, the equally
weighted mean of the visible distributions. The bundled example instead uses
mode `H`, with target cell counts and one signal. Its default baseline
weights the two endpoints by elapsed time.

Both E and H multiply predicted rates by **observed target counts** at
scoring time. These [density controls](../../pipelines/dynamics/) test how
well predicted expression rates recover the spatial distribution when
tissue geometry is known. Only H supplies this geometry to the model.
Per-day metrics compare normalized mass.
Base-2 Jensen-Shannon distance is primary. Other metrics cover total
variation, Pearson and Spearman correlation, expected hotspot overlap
(top tenth rounded up, fractional boundary ties), unit-square centroid
distance and absolute right-half mass error. Means give equal weight to
days and omit undefined correlations (null for constant grids).

Rate diagnostics use bins with at least 20 cells on every target day.
They include mean daily RMSE, cosine of consecutive changes and, for three
days, rank of the correct date assignment among six permutations by mean
RMSE. No common bins or zero change leaves corresponding metrics undefined.

Call baseline(data) for time-weighted linear interpolation or clipped
extrapolation. Other methods are "nearest", "mean" and, for rates,
"constant" (100). The mass interpolation study also used interpolated cell
density as a marker proxy. The density controls compared three readings
per channel and their binwise median, pooled timing across markers and
tested inferred density separately for E. This adapter scores single reads and
channels independently, accepts numeric grids instead of integer-only
answers and supports smaller synthetic grids. Different scenarios reuse
sections and are not independent replications.

