# T01 | Time order of regeneration slices

The [ARTISTA collection](https://db.cngb.org/stomics/artista/download/)
provides axolotl telencephalon sections and post-injury dates. The original
experiment used one section each at days 2, 5, 10, 15 and 20, following the
[stVCR analysis](https://doi.org/10.1038/s41592-026-03010-3). Each input
condition used three shuffles of the same five sections. The release
reports exact recovery from spatial expression maps against a post hoc
diagnostic that sorts by increasing cell count. The same count order was
used for all three shuffles. Count and batch may identify sampling day.
Other conditions showed point density or paired hemisphere tables.

## Portable table recipe

This recipe implements the hemisphere table condition. Shuffle slices
before assigning letters A through Z in input order. Supply
`data.modules` as neutral biological names and `data.slices` as 2 to 26
objects with `contralateral` and `injured` matrices. Each side has one row
per cell and one column per module in the same order. Use at least one
cell per side. For each marker take log1p of 10000 times its count divided
by total cell library size, then average over the module. The original
panel grouped 24 genes into stress, matrix/glial, progenitor/glial,
neurite growth, neuronal, myeloid and myelin programs.

`prepare` reports side means, injured minus contralateral differences,
percent positive and first Wasserstein distance per module. It omits
absolute counts and spatial images. `baseline` sorts by descending mean
of per-module distance z-scores across slices, assuming asymmetry subsides.
Constant modules contribute zero. Ties keep input order.

Both reference and prediction use `order`, a complete uppercase string
of slice letters from earliest to latest. Use collection dates for the
reference. `score` reports exact recovery, correct and total pairs,
pair accuracy and Kendall tau. Invalid permutations raise ValueError.
The three-slice example is synthetic and illustrates the interface only.
