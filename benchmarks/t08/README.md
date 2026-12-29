# T08 | Tertiary lymphoid structures

For one section, data.features has shape N x 3 x 8. For each center, give
section z-scores of module means over 1, 7 and 19 spots including the center,
in recipe.MODULES order. Optional data.rgb holds N centered H&E crops
(H x W x 3 integer RGB, 0-255). The neighborhood_features helper takes all
distinct tissue XY positions in common physical units, spot module means
of log1p counts per 10,000 and zero-based center indices. Nearest-neighbor
ties may depend on input order. Use B-cell markers such as MS4A1 and CD79A,
follicular markers such as CXCL13 and BCL6, and a consistent panel throughout.

Use pathology annotations for reference.tls (1 for TLS, 0 for ordinary
aggregate). Supply prediction.scores in center order (0-100). Missing or
invalid scores and single-class sections raise ValueError. Average AUROC
and average precision equally across sections. The baseline rescales the
seven-spot B-cell module while preserving rank.

The [Visium study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351850)
provided six eligible breast sections. The release compares the same reader
with and without H&E on 74 centers from four new patients. To prepare both
conditions, keep `data.features` fixed and include `data.rgb` in just one.
The 40 reused centers from two pilot patients were scored separately.
Controls included chemokines, B cells and leave-one-patient-out
image and expression ridge models. This portable version starts after
marker aggregation and omits trained controls. Balanced sampling and overlapping
neighborhoods limit prevalence and independence assumptions. The synthetic
example illustrates ranking only. This is not a diagnostic test.
