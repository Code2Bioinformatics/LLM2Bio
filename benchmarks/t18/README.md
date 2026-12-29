# T18 | Known-position section reconstruction

Use aligned coronal sections to predict missing planes at specified axial
positions. The release scores **atlas masks**. The synthetic example
illustrates a separate MERFISH count experiment. Both modes assume known
order, orientation and spacing and use no predictions from [T20](../t20/).

## Interface

Supply increasing `anchor_mm` and `target_mm` arrays and a `maps` object.
Each map is a stack [plane, row, column] in anchor order. Targets must be
strictly bracketed by anchors and distinct from them. Rows point down and
columns right. Pass only visible planes to `prepare` and `baseline`. For a
two-anchor evaluation call `prepare` separately per interval. To compute
the atlas endpoint, combine all hidden planes in target order before scoring.

Both reference and prediction contain only `maps` in target order. Grids must
match within and across stacks. Missing channels, incompatible shapes or
invalid map values raise ValueError.

- **Atlas masks** use a binary `Brain` channel and optional binary region
  channels inside it. Internal channels may overlap. The control interpolates
  signed Euclidean distances in grid units (empty plane value -6), keeps
  nonnegative values and clips each region to `Brain`. A tolerance of
  1e-12 grid units retains boundary ties when decimal positions round
  slightly below zero during interpolation. For each region,
  `score` computes Dice from voxel counts pooled over all hidden planes.
  `macro_internal` averages the internal Dice scores equally, excluding
  `Brain`. Both-empty Dice is null and excluded from the macro average.
  No defined internal Dice yields null.
- **Cell counts** use a single counts channel with finite nonnegative values
  up to 1e12 and plane totals of at least 1e-9. Fractional predictions allow
  distance-weighted linear interpolation. Score averages base-2 Jensen-Shannon
  distances across individually normalized planes, with bin MAE and mean
  absolute relative plane total error as diagnostics.

## Experimental context

The 2017 [Allen CCFv3 atlas](https://doi.org/10.1016/j.cell.2020.04.007)
annotation supplied Brain, OLF, STR, HPF, TH and CB masks. Of 129 planes at
0.1 mm spacing, 17 anchors were visible, spaced 0.8 mm apart. The reader
estimated 16 midpoints first. For each interval it then used both anchors
and its own midpoint to predict the other six planes in groups of three.
The release evaluates **112 reader-predicted planes** against a distance
field control using -6 voxels for absent regions. The earlier hybrid
condition interpolated 96 planes from anchors and predicted midpoints.
It is scored separately.

The original decoder expanded row intervals from a 20 by 57 half-brain
grid, mirrored the hemispheres and clipped internal regions to the predicted
brain outline. The portable recipe takes dense masks at a common resolution.
It omits that decoding, the staged requests and surface measurements.

[Zhuang-ABCA-1 and 2](https://alleninstitute.github.io/abc_atlas_access/descriptions/Zhuang_dataset.html)
provided oriented MERFISH coordinates. Each mouse contributed 16 anchors and
15 held-out sections. Truth counted retained cells on 16 by 18 grids of
0.5 mm bins. Original controls included nearest, simple mean and linear
interpolation. Only published planes have measured targets. Keep animals
separate and account for shared anchors. Counts cannot recover individual
locations or establish raw tissue registration.

