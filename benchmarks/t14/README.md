# T14 | Assign layers to selected spots

The released comparison used eight sections from two donors distinct from
the earlier 112-spot study. Four spots per available class gave 28 targets
on each seven-class section and 20 on each five-class section, 192 in all.
Each section was split into two pages. Both conditions used identical text
with target coordinates, expression, module scores and allowed layer names.
One condition added whole-section maps of principal components and gene
modules. Colors encode gene expression only. Circles mark the query spots.
Expert assignments were held out for scoring. Adding the maps changed both
the visual format and the coverage of expression outside each neighborhood.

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
zero F1. The original also examined paired changes, boundaries, prior
outlines and logistic regression trained on 112 earlier targets.
The portable `baseline` uses the strongest allowed module in the original
mapping (L4, WM, L1, L5, L2, L6, L3). Its predictions are independent of
`data.pcs`. The released comparator is the reader with the table alone.

## Data and scope

Public background and section annotations come from the human DLPFC
Visium [spatialLIBD project](https://research.libd.org/spatialLIBD/)
and [reference archive](https://zenodo.org/records/7591162).
Use distinct [x,y] rows on a 0-1000 square with y increasing downward.
This portable reference implementation scores one section or item at
a time. The example is synthetic and carries no experimental result.
Invalid or missing predictions raise ValueError.
