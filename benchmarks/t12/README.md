# T12 - Temporal gene ranking

The original benchmark used [H9 differentiation](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE75748)
cell splits, [iPSC differentiation](https://www.nature.com/articles/s41467-020-14457-z)
with 32 discovery and 32 validation donors, Goolam to Deng mouse transfer
and paired simulations. H9 splits overlap across repetitions. Both iPSC panels
reuse donors. Controls included discovery eta squared, Kruskal-Wallis, Friedman
and cell versus donor aggregation. Simulation also allowed AUROC and average
precision against planted signals.

Supply data.expression as normalized observations by anonymous genes (at least
two columns) and data.time as numeric stages. For repeated measures, sum raw
counts by donor and time, normalize per 10000 over the full library, apply log1p
and subset genes before calling this recipe. Supply data.blocks as donor IDs,
one observation per donor per stage. Blocks trigger within-donor centering.
Without blocks the recipe uses unpaired observations.

The portable statistics view shows sample sizes, means and population SDs.
These permit recovery of discovery eta squared, the baseline. Generate
reference.eta2 by calling eta2 on separate validation data in the same gene
order. This is replicated association, with zero assigned to constant genes.
Prediction.scores are percentages. Missing or out-of-range entries fail.
Metrics are Spearman (null for constant ranks), top-10 overlap with fractional
weights for ties and k capped at panel size, and absolute error in percentage
points. This version omits plotting, resampling and simulation-specific tests.
The example is synthetic and illustrates the schema only.
