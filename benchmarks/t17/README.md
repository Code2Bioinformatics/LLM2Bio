# T17 | Relative expression from H&E

Use one section per call. Provide data.rgb as a list of breast H&E crops
(H x W x 3 integer RGB, 0-255). For each crop provide a row of eight values
in recipe.GENES order in reference.expression (mean spot log1p counts per
10,000 inside the circular window) and prediction.scores (relative scores
from 0 to 100). Invalid or missing scores raise ValueError.

Pearson and Spearman correlations are averaged across varying genes.
Constant predictions contribute zero. A section with no varying target
raises ValueError. Module Pearson uses adjacent gene-pair means and returns
null if all target pairs are constant. Average each metric over eligible
sections with equal weights. The baseline uses darkness for every gene.

The [Visium data](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843)
supplied six sections selected for immune annotation coverage. Each had 16
windows of radius 3.5 spot pitches covering at least 30 spots each. The
[T17 study](../../docs/inputs/t17/) compares predictions from resized crops
with an Extra Trees regression control
trained on image features from the other five patients. Other comparisons
included ridge regression, darkness and images downsampled to 25 x 25 pixels.
We resized the original 49–141 pixel crops to 294 pixels per side. Their square outlines
can include tissue outside the circular expression regions. T05 shares
these windows and exposes expression candidates, so run in isolation.

This portable version accepts pre-cropped images and precomputed targets.
It omits trained controls and within-section permutation testing. The
synthetic example checks the interface.
