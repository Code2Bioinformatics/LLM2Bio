# T12 - Temporal gene ranking

The [T12 study](../../docs/inputs/t12/) of [iPSC differentiation](https://doi.org/10.1038/s41467-020-14457-z)
used 32 discovery and 32 validation donors from disjoint
differentiation experiments. The second 96-gene panel used the same donors
as the first, with different genes. The model saw four-day
curves and exact daily means, sample standard deviations and detection
fractions across discovery cells. The comparator
used single-cell time effects (eta squared). Both were ranked against
time effects computed from donor-level profiles in validation.

Other experiments used [H9 differentiation](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE75748)
cell splits, mouse embryo transfer and paired simulations. H9 splits overlap
across repetitions. Controls included Kruskal-Wallis, Friedman and cell
versus donor aggregation.

Supply `data.expression` as observations by anonymous genes (at least two
columns) and `data.time` as numeric stages. To distinguish discovery features from validation targets,
prepare the two sides separately.

1. For discovery, normalize each cell to 10,000 over its full library,
   apply log1p and subset the genes. Omit `data.blocks` to keep these
   observations uncentered.
2. For validation, first sum counts from the 12 cells per donor and day.
   Normalize each pooled library and transform as above. Supply donor IDs
   in `blocks`, one observation per donor per day. This triggers within-donor
   centering before `eta2` computes the validation target.

The teaching recipe omits the curves and detection fractions. Its sample sizes, means and
population standard deviations suffice to recover discovery eta squared,
the baseline. Generate `reference.eta2` by calling `eta2` on the validation
data in the same gene order. Constant genes receive zero.
`prediction.scores` are percentages. Missing or out-of-range entries fail.
Metrics are Spearman (null for constant ranks), top-10 overlap with fractional
weights for ties and k capped at panel size, and absolute error in percentage
points. This version omits plotting, resampling and simulation-specific tests.
The example is synthetic and illustrates the schema only.
