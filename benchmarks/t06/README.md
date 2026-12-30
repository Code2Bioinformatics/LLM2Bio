# T06 | Single-cell annotation

This portable reference has two panels. The example is synthetic and does
not report experimental performance.

Supply `data.tissue` ("islet" or "immune"), unique HGNC symbols in `genes`
and nonnegative cell-by-gene `expression`. Only panel genes are shown.
Supply the same `tissue` and ordered `labels` in the reference. Predict
`{"labels": [...]}` in input order.

- **Islet** uses RPKM. Labels are alpha, beta, delta and PP. The fixed
  [marker panel](https://pmc.ncbi.nlm.nih.gov/articles/PMC8476939/)
  excludes the four signature hormones. Each variable marker is standardized
  across supplied cells after log1p, clipped to +/-3 and rounded to two
  decimals. The prompt includes group means. Supply a diverse cohort with
  a variable marker per group. Batch composition changes these features.
- **Immune** uses integer UMI counts. B, M, T and N denote CD19 B cells,
  CD14 monocytes, CD4 helper T cells and CD56 NK cells. The prompt gives
  alphabetized columns without marker groups. Supply a marker per group.
  The original blood panel used 23 of the [24 candidates](../t23/README.md)
  because TRAC was absent from the source matrices.

The portable baseline picks the highest mean among available markers, resolving
ties in panel order. Accuracy, macro-F1 and recall use all four classes
(zero for undefined ratios). Confusion rows are truth, columns prediction,
with an extra invalid column. Invalid calls count as errors. Missing arrays
or wrong lengths raise ValueError.

## Experimental context

[GSE81608](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE81608)
provided expression-derived annotations. The released islet comparison
uses 96 cells, 24 per class. They are distinct from the 96 pilot cells
and share all 17 represented donors. The reader saw 32 markers and group
means after normalization over the full 1,600-cell cohort. A separate
condition showed the 20 most abundant unmasked genes. The portable recipe
normalizes and displays every supplied row, so supplying only the 96 test
cells changes the normalization.

The original plan emphasized accuracy. The release reports macro F1 against
a supervised nearest-centroid classifier that estimated normalization and
class centroids using other donors. Both methods made the same single
error. Macro F1 (0.98957881) and accuracy (95/96) round to the same four
decimal places. The reference labels identify expression-based cell types.

The immune extension used 64 cells from each purified 10x library
([B](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/b_cells/b_cells_filtered_gene_bc_matrices.tar.gz),
[M](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd14_monocytes/cd14_monocytes_filtered_gene_bc_matrices.tar.gz),
[T](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd4_t_helper/cd4_t_helper_filtered_gene_bc_matrices.tar.gz),
[N](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd56_nk/cd56_nk_filtered_gene_bc_matrices.tar.gz)).
Library origin is a proxy for identity. Original controls included marker
detection and UMI sums, cosine similarity and logistic regression. This
recipe uses means to allow unequal panel coverage and omits supervised
fits, resampling and the top-gene arm.
