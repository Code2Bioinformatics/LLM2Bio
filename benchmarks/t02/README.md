# T02 | Single-cell developmental timing

The [T02 study](../../docs/inputs/t02/) ranks 384 cells from the
[Cuomo iPSC cohort](https://zenodo.org/records/3625024) by collection day,
a proxy for developmental progress. A group of 32 discovery donors supplied
four labeled daily profiles. A disjoint set of 32 donors from eight other
experiments supplied the validation cells. Expression smoothing used
1,536 unlabeled validation cells as context.

The model saw marker traces, intensity and detection bars, daily references
and a table of module values. The study compared Kendall’s τ-b with the
first principal component of highly variable genes, oriented by a
late-minus-early marker contrast. The teaching recipe works with numerical
module summaries and a marker-weighted stage estimate. See the
[data notes](../../SOURCES.md#differentiation) for related cohorts.

## Portable module recipe

Supply `data.expression` as a shuffled cells by markers nonnegative
normalized expression matrix. Assign one integer per column in
`data.groups`, starting at zero with no gaps. Use at least two groups.
Groups encode a preselected
early-to-late marker prior, for example pluripotency, transition and
endoderm. Keep cell stage labels separate. The optional `data.neighbors`
matrix gives equal-length lists of distinct zero-based row indices including
self. Use expression alone for neighbor selection. The original smoothing
used 15 neighbors in a 20-component expression embedding.

`prepare` ranks positive values per marker across the supplied cells,
averaging tied ranks and dividing by the number positive. Zeros stay zero.
It optionally averages ranks across neighbors, then reports per-group
mean ranks and unsmoothed detection fractions. This transductive table
uses all supplied rows as context and scores all rows. It omits the original
panel discovery, donor split, embedding construction and visual variants.
`baseline` computes a stage centroid with a 0.02 pseudocount per group.
Three and four groups use positions [0, .4, 1] and [0, .3, .55, 1],
respectively. Other group counts use equal spacing. The portable version
rounds the centroid to the model response scale.

Use `reference.stages` for integer collection stages and `prediction.scores`
for integers from 0 to 100 in row order. Missing, mismatched or invalid
scores and single-stage references raise ValueError. `score` returns
Kendall tau-b, Spearman rho, cross-stage concordance (pairs), adjacent
stage concordances (adj) and their unweighted mean (macro_adj). Ties
earn half credit. Constant scores get zero correlations. The small
synthetic example illustrates the interface only.
