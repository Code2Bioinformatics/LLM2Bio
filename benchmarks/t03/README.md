# T03 | Register cortical sections

The [T03 study](../../docs/inputs/t03/) used eight human DLPFC Visium sections from two donors
in the [spatial cortex dataset](https://doi.org/10.1038/s41593-020-00787-0).
The [section pair design](https://doi.org/10.1093/bioinformatics/btab447)
gives each donor two pairs of consecutive 10-micrometer sections separated
by about 300 micrometers. Registration used **three comparisons per donor**.
With sections numbered in recorded order, align 2 to 1, 3 to 2 and 4 to 3.
The middle comparison spans the gap.

Each anonymous section is a list of tissue spots with six numbers per row
`[x, y, g1, g2, g3, g4]`. Coordinates increase rightward and downward.
Use the same four markers and intensity scales across sections. The study
used MBP, CUX2, PCP4 and RELN, the first four unique genes in a fixed
panel with at least 1% pooled detection. Divide log1p counts per 10,000 by the pooled per-gene
99.5th percentile (floor 0.01) and clip to [0,1]. This uses all eight
sections for preprocessing. Supply these intensities yourself.

This portable reference uses sorted spot tables in place of four-panel
images. Only send `prepare(data)` to a reader. The small synthetic
`example.json` checks the interface and carries no study results.
Malformed or incomplete predictions raise `ValueError`.

## One question

Pass `data.A` (fixed) and `data.B` (moving) in a common display frame.
Originally each capture grid, including off-tissue locations, was centered
by bounding box at (500,500) with long side 700 before filtering to tissue.
The adapter accepts displayed coordinates from -450 to 1450.
A prediction has four finite numbers. Rotate B clockwise by `angle`
degrees around (500,500), multiply the centered coordinates by positive
`scale`, then translate by `dx` and `dy`.

## Evaluation

- For real pairs, provide `reference.A` and `reference.B` as coordinate
  pairs only and corresponding `A_layers` and `B_layers` as parallel lists
  of manual cortical annotations. Null and empty labels are excluded.
  Preserve original row order for ties. Each labeled B spot votes once
  against its nearest labeled A spot after transformation. The study
  reports `agreement`, the fraction with matching layer names. The original
  protocol also defined `gain` as agreement minus untransformed agreement
  (`identity`). Median distance, coverage within
  twice the median nearest-neighbor spacing of labeled A and the fraction
  both covered and correct help detect distant matches. Layer agreement
  measures how often nearest neighbors share a layer after alignment.
- For a synthetic copy supply all original tissue coordinates in
  `reference.A` and the generating A-to-B transform in `reference.forward`.
  Compare the prediction to its analytic inverse via displacement RMSE in
  display units, circular angle error, absolute scale error and Euclidean
  shift error. The bundled example uses this mode and scores the inverse transform.

This adapter scores one pair per call. Average agreement over three pairs
per donor and then equally over the two donors. This gives each real pair
equal weight regardless of its spot count. Also inspect the four consecutive
pairs and two wider gaps separately. Keep the six synthetic checks separate.

## Controls

The experiment compared identity, centroid translation and grid fitting.
`baseline(data)` implements grid fitting with bilinear density maps, Gaussian
smoothing and cosine similarity weighted half for tissue and half for the
four markers combined. Search 10-degree rotations with centroid alignment
and two starting scales, unity and the ratio of root-mean-square distances
from the two centroids (fixed over moving, clipped to 0.7–1.4). Refine
the best candidate locally with L-BFGS-B.
Optimizer parameterization and stopping settings differ from the study.
The model handles similarity transforms only. Repeated patterns can admit
several plausible optima.
