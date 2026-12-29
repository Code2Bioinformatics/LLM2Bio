# T23 - Cell fractions in pooled immune counts

The original experiment pooled cells from four filtered 10x 1.1.0
[purified blood libraries](https://www.nature.com/articles/ncomms14049).
It follows the controlled mixture idea in a
[deconvolution benchmark](https://www.nature.com/articles/s41467-023-37168-7).
There are no anatomical coordinates. Library origin is confounded with
enrichment and does not certify individual cell identity.

## Inputs and controls

Use this fixed marker block order for all gene columns. Supply `markers`
as a mapping from code to a nonempty list of distinct symbols. The original
panel omitted TRAC from all inputs because the source matrices lacked it.

| Code | Enrichment | Candidate markers |
| --- | --- | --- |
| B | CD19+ B | CD79A MS4A1 CD79B CD74 CD37 HLA-DRA |
| M | CD14+ monocyte | LYZ S100A8 S100A9 CTSS FCN1 LST1 |
| T | CD4+ helper T | CD3D CD3E IL7R TRAC LTB CD2 |
| N | CD56+ NK | NKG7 GNLY PRF1 KLRD1 GZMB CST7 |

- Provide raw summed integer UMIs as `counts` (pools by genes) and one
  positive integer total per pool in `cells`. The panel-only baseline
  normalizes mean UMI per marker within each block.
- Optional `means` (four sources by genes) adds reference information.
  The study reserved 512 cells per library for these per-cell means.
  The portable baseline fits nonnegative least squares against the displayed
  means rounded to three decimals, then normalizes the coefficients.
  Other original controls included uniform weights and raw block sums.

The released comparison used 23 retained markers and supplied the pool
size and reference means to both methods. The selected comparator was a
follow-up Poisson fit that constrained the four continuous source counts
to sum to the known pool size. The portable least-squares fit does not
use the pool size to constrain its solution.

## Reference and scoring

The original drew 30 pools per combination of size (8 or 20) and symmetric
Dirichlet concentration (0.5 or 3), then sampled multinomial counts.
All 1,680 pooled cells were distinct and excluded reference cells. Use
realized source counts for the private reference. The portable recipe
starts with pooled counts and omits sampling and stratified bootstraps.

Both reference and prediction use `fractions`, one row of four finite
nonnegative weights in B, M, T, N order per pool. Rows normalize to one.
All-zero predictions become uniform. Empty reference mass, missing rows,
negative or malformed values raise ValueError. The primary score is RMSE
over all pool-source entries. Additional scores include MAE, mean per-pool
total variation distance, source Pearson correlations (constant columns
omitted) and dominant-source accuracy. Prediction ties split credit equally
and any true maximizer earns credit. The included example has synthetic
counts and one marker per source. It makes no performance claim.
