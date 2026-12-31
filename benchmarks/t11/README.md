# T11 | Compare cortical layer effects in held-out donors

The [T11 study](../../docs/inputs/t11/) uses [human cortical sections](../../SOURCES.md#human-cortical-sections).
Two discovery sections came from one donor and eight validation sections
from two other donors. We matched 128 genes on discovery expression and
detection frequency, forming 64 disjoint pairs. The model saw cortical
landmarks, capture depth, expression maps at three smoothing scales and
directional profiles. It chose one gene per pair. The comparison used
the larger mean six-neighbor Moran’s I.

The winning gene has higher validation layer effect size (eta squared),
the fraction of expression variance explained by layer annotations. The
two validation donors favored the same gene in 39 of 64 pairs.
This endpoint measures spatial variation associated with cortical layers.

## Portable ranking recipe

In `data.sections` supply distinct `xy` coordinates and aligned `expression`
rows for each discovery map. Use log1p counts per 10,000, at least two spots
and at least two anonymous genes. Keep column order fixed throughout. The
portable reader receives numeric maps and returns one finite
`prediction.scores` value per gene. The baseline averages Moran's I across
maps, using up to six neighbors and zero for constant genes. Very small
maps with all spots connected can be uninformative.

For `reference.eta2`, call `layer_eta2` separately on each unsmoothed
validation matrix and its layer names. Keep white matter. Blank and null
labels are excluded. Average the resulting vectors within donor, then
across donors. Constant genes receive zero.

Supply `reference.pairs` as zero-based column pairs to obtain
`pair_accuracy`. Each pair earns one point for matching the order of the
validation effects, half for a tie on either side and zero otherwise.
The recipe infers choices from scores and omits forced-choice presentation,
gene matching and resampling. Missing or nonfinite scores fail. Additional
outputs include Spearman correlation (null for constant ranks) and top-10
overlap with stable ordering and k capped at panel size. The example is synthetic.
