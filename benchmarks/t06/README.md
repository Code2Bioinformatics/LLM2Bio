# T06 | Single-cell annotation

This portable reference has two panels. The example is synthetic and does
not report experimental performance.

Supply `data.tissue` ("islet" or "immune"), unique HGNC symbols in `genes`
and nonnegative cell-by-gene `expression`. Only panel genes are shown.
Supply the same `tissue` and ordered `labels` in the reference. Predict
`{"labels": [...]}` in input order.

- **Islet** uses RPKM. Labels are alpha, beta, delta and PP. The fixed
  [marker panel](https://doi.org/10.1210/endrev/bnab010)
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
provided expression-derived annotations. The [T06 study](../../docs/inputs/t06/)
uses 96 cells, 24 per class. It presents 32 individual marker columns in
shuffled order after normalization across 1,600 cells. The model receives
the class names without marker groups or class quotas. The study compares
macro F1 with a nearest-centroid classifier trained on other donors.

The synthetic islet recipe includes group means and normalizes over the
supplied rows. The resulting features depend on the input cohort.

The immune extension used 64 cells from each purified 10x library
([B](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/b_cells/b_cells_filtered_gene_bc_matrices.tar.gz),
[M](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd14_monocytes/cd14_monocytes_filtered_gene_bc_matrices.tar.gz),
[T](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd4_t_helper/cd4_t_helper_filtered_gene_bc_matrices.tar.gz),
[N](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd56_nk/cd56_nk_filtered_gene_bc_matrices.tar.gz)).
Library origin is a proxy for identity. Original controls included marker
detection and UMI sums, cosine similarity and logistic regression. This
recipe uses means to allow unequal panel coverage and omits supervised
fits, resampling and the top-gene arm.
