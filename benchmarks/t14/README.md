# T14 | Assign layers to selected spots

The [T14 study](../../docs/inputs/t14/) covers 192 spots across eight
sections from two donors. Each page contains local expression, coordinates,
module scores and allowed layers, alongside a map of the whole section.
The colors encode expression. Expert labels stay hidden during prediction.
The study compares the model with logistic regression on local features.
A [separate input comparison](../../reports/REPRESENTATIONS.md) measures
how adding the map affects the same model on the same spots.

Provide data.xy for at least seven tissue spots, data.expression as log1p
counts per 10,000 in recipe.GENES order (21 genes), data.layers as the
allowed names (L1 through L6 and WM or a subset), and data.targets as
distinct zero-based row indices. Omit `data.pcs` for the table condition.
Adding `data.pcs` (three PCs per spot) exposes a numeric panel of all
coordinates, smoothed PCs and module scores in place of the image. Keep
all other fields identical across conditions. The helper in t04
smooths each gene with a Gaussian kernel. Seven triplets of standardized
genes yield mean scores scaled separately by their 1st and 99th percentiles.
For the eight local genes, the table includes the unsmoothed target value
and the mean of the six nearest other tissue spots.

Reference contains layers and target labels in target order. Predict labels
in that order. Combine both pages before scoring each section, then average
macro-F1 equally across sections. Absent classes with no predictions get
zero F1. The teaching baseline uses the strongest allowed
module in the order L4, WM, L1, L5, L2, L6, L3. Its predictions are
independent of `data.pcs`.

## Data and scope

Public background and section annotations come from the human DLPFC
Visium [spatialLIBD project](https://research.libd.org/spatialLIBD/)
and [reference archive](https://zenodo.org/records/7591162).
Use distinct [x,y] rows on a 0-1000 square with y increasing downward.
This portable reference implementation scores one section or item at
a time. The example is synthetic and carries no experimental result.
Invalid or missing predictions raise ValueError.
