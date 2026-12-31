# T07 | FUCCI phase on a circle

This portable reference estimates continuous phase from RNA. The
synthetic example demonstrates the interface.

- Supply unique gene symbols in `data.genes`, nonnegative cell-by-gene
  `counts` and full human transcript `library_sizes` per cell. Resolve
  HIST1H4C and HIST1H4E to H4C3 and H4C5 upstream. Include at least one
  varying marker per module after normalization.
- Features use log1p counts per 10,000 and population z scores over
  supplied cells. The prompt shows available variable genes from the
  five-gene panel and G1/S, S, G2 and M means (clipped z scores) and
  detection fractions. Batch composition affects these estimates.
- Reference and prediction both use ordered `phase` lists in [0,1].
  Reference-only `donors` can identify groups, defaulting to a single
  group. Phase is (FUCCI angle in radians / (2*pi) - 0.25) modulo one.
  Zero and one coincide. Wrong lengths or missing arrays raise ValueError.
  Invalid individual predictions incur half a turn of error.
- The primary score averages within-donor circular MAEs equally. Pooled
  MAE, median error and fraction within 0.1 turn are also returned.
  The portable baseline takes an exponential-weighted circular mean of
  assumed module peaks at 0.375, 0.46, 0.70 and 0.92 turns. These are
  heuristic anchors, without training or calibration.

## Experimental context

[GSE121265](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE121265)
provided human iPSC expression and fluorescence-derived phase for 888
cells from six donors. The [five genes](https://doi.org/10.1101/gr.247759.118)
and phase orientation came from this cohort. Module design drew on
[periodic expression](https://doi.org/10.1091/mbc.02-02-0030)
and [cell cycle markers](https://satijalab.org/seurat/articles/cell_cycle_vignette.html).
The [T07 study](../../docs/inputs/t07/) evaluates 16 cells per donor.
For each donor, the other five supplied eight phase references and the
scaling for 13 RNA features. The comparison used circular ridge regression
to fit sine and cosine of phase on those five donors. The teaching recipe
standardizes the supplied cells and uses fixed module peaks. It omits the
reference ring, supervised fitting and donor bootstrap.
