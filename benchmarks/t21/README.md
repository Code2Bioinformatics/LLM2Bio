# T21 | Spatial super-resolution

The [T21 study](../../docs/inputs/t21/) redistributes measured osmFISH
totals among four cells per bin. It shows 29 guide genes, spatial maps and
count summaries from 302 reference cells. The comparison used ridge
regression with one of five contiguous spatial bands held out at a time.

The synthetic example uses mode C with eight guide genes. The recipe
accepts one mode per call. All arrays have a leading case dimension. The following shapes omit it.

* **A, grid.** From [ARTISTA](https://db.cngb.org/stomics/artista/), the study
  used 60 coarse bins across five regeneration times. A 16 by 32 count map
  was summed in 2 by 2 blocks. Supply `mode: "A"` and `region` of shape
  5 by 3 by 3 (cells, ATF3, TNC, S100A10, DCX, each in row-major order).
  Predict each center's four original counts in TL, TR, BL, BR order.
  Supplying `density` (four measured sub-bin cell counts) drops cells from
  prediction and reference. The baseline interpolates at quadrant centers,
  using gene counts per cell times measured density when available.
  Neighborhoods can overlap. This is artificial downsampling.
* **B, paired spots.** The study pooled 72 horizontal pairs from six breast
  Visium sections in [GSE351850](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351850).
  Supply `mode: "B"`, two aligned H&E `tiles` (2 by H by W by 3 RGB bytes)
  and `total` (five pooled counts in UMI, EPCAM+KRT19, COL1A1+DCN,
  PTPRC+CD3D, ADIPOQ+PLIN1 order). Labels are the original spot counts.
  This version uses two crops in place of a marked context image and two
  weights per channel in place of the first spot's percentage. The control
  weights by mean optical density. Stain and resolution can vary by section.
* **C, single cells.** For [osmFISH mouse cortex](https://linnarssonlab.org/osmFISH/availability/),
  supply `mode: "C"`, four `area` values in square micrometers, `local`
  xy pairs in [0,40) micrometers, and four `total` counts in Gad2, Aldoc,
  Plp1, Tbr1 order. Optional `guide` is four rows in the marker order
  [used by T22](../t22/README.md). Baseline weights by area or marker
  count plus one (Slc32a1, Gfap+Mfge8, Sox10, Rorb+Syt6 respectively).
  Labels are measured molecule counts within each bin.

## Constructing C and T22 together

Call `benchmarks.t21.osm.split(xy, area, counts)` on valid observations
with unrounded xy in micrometers (source pixels times 0.065), areas in
square micrometers and 12 counts per row (targets then markers).
It checks duplicate coordinates for agreement on area and supplied counts,
keeps the first occurrence and selects 40 micrometer bins containing
exactly four distinct cells. It returns two (data, reference) pairs for C
and T22. Local coordinates retain full precision here. The study checked
all genes and obtained 4,363 distinct locations, 217 bins and 868 test cells.
Keep these tasks isolated because they share cells. Any supplementary
reference table must exclude those locations.

## Scoring

`prepare(data)` exposes only condition inputs. Supply `reference.counts`
and `prediction.weights` as case by target by part arrays. Use integer
counts and finite nonnegative weights, including explicit rows for zero
totals. Missing weights and shape errors raise ValueError. The caller must
ensure reference sums match the supplied totals. Each row is normalized
(uniform if zero) and multiplied by its reference total.

Skill is one minus SSE divided by uniform SSE. The study metric is
`macro_genes.skill`, averaging the four gene-specific reductions after
summing squared errors across all evaluated locations for each gene.
Direction scores unequal
true pairs with half credit for predicted ties. Top-1 splits credit over
predicted maxima on nonflat rows. Share MAE uses nonempty rows. Residual
correlation removes row means. Undefined statistics are null. Gene macros
average defined values over the last four channels. Pooled metrics combine
their rows. Inspect the first per-target entry separately for cells or UMI.
This compact implementation omits section and spatial-band analyses,
the 29-gene maps, the reference summaries and supervised ridge controls.
