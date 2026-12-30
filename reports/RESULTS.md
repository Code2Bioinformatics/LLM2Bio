# First edition · 23 task comparisons

For the current study, see the [38 task inputs](../docs/inputs/) and [paired scores](../docs/results-38.csv).

[Expanded handbook](HANDBOOK.md) · [Full precision CSV](../docs/results.csv) · [Methods](METHODS.md) · [Sources](../SOURCES.md)

Each row shows one selected evaluation and a comparison on the same cases. The arrow marks the preferred direction. Metrics, supervision and sampling units differ across rows. An input ablation compares two versions of the same reader.

Run `llm2bio verify` to recompute the numbers. The task link opens a portable example. The two scores link to their shared evidence.

| Task | Evaluation sample | Metric | Model | Comparison | Compared with |
| :--- | :--- | :--- | ---: | ---: | :--- |
| [T01](../benchmarks/t01) Section time ordering | ARTISTA, 5 sections | Exact order ↑ | [0.3333](../src/llm2bio/data/evidence/t01.json) | [1.0000](../src/llm2bio/data/evidence/t01.json) | Count order (post hoc diagnostic) |
| [T02](../benchmarks/t02) Single-cell time ordering | Cuomo, 384 cells from 32 donors | Kendall tau-b ↑ | [0.7671](../src/llm2bio/data/evidence/t02.json) | [0.7851](../src/llm2bio/data/evidence/t02.json) | HVG PC1 (local control) |
| [T03](../benchmarks/t03) Section registration | DLPFC, 6 pairs from 2 donors | Layer agreement ↑ | [0.8394](../src/llm2bio/data/evidence/t03.json) | [0.7686](../src/llm2bio/data/evidence/t03.json) | Grid search (local control) |
| [T04](../benchmarks/t04) Cortical domain segmentation | DLPFC, 8 sections, 33,086 labeled spots | Adjusted Rand index ↑ | [0.6192](../src/llm2bio/data/evidence/t04.json) | [0.5448](../src/llm2bio/data/evidence/t04.json) | Smoothed Ward (post hoc control) |
| [T05](../benchmarks/t05) Histology to expression retrieval | Breast Visium, 96 windows, 6 patients | Top-1 accuracy ↑ | [0.5625](../src/llm2bio/data/evidence/t05.json) | [0.4583](../src/llm2bio/data/evidence/t05.json) | Ridge retrieval (supervised) |
| [T06](../benchmarks/t06) Cell-type annotation | Xin islets, 96 new cells, 4 types | Macro F1 ↑ | [0.9896](../src/llm2bio/data/evidence/t06.json) | [0.9896](../src/llm2bio/data/evidence/t06.json) | Nearest centroid (supervised) |
| [T07](../benchmarks/t07) Cell-cycle phase | FUCCI, 96 new cells, 6 donors | Circular MAE ↓ | [0.1747](../src/llm2bio/data/evidence/t07.json) | [0.1379](../src/llm2bio/data/evidence/t07.json) | Circular ridge (supervised) |
| [T08](../benchmarks/t08) Lymphoid structure detection | Breast Visium, 74 centers, 4 new patients | Mean AUROC ↑ | [0.6772](../src/llm2bio/data/evidence/t08.json) | [0.6635](../src/llm2bio/data/evidence/t08.json) | Expression only (input ablation) |
| [T09](../benchmarks/t09) Clone fate bias | LARRY, 96 new clones | Spearman rho ↑ | [0.4340](../src/llm2bio/data/evidence/t09.json) | [0.4007](../src/llm2bio/data/evidence/t09.json) | Ridge score (supervised) |
| [T10](../benchmarks/t10) RNA direction proxy | Mouse pancreas, 145 new cells | Mean cosine ↑ | [0.1781](../src/llm2bio/data/evidence/t10.json) | [0.2442](../src/llm2bio/data/evidence/t10.json) | OLS residual (local control) |
| [T11](../benchmarks/t11) Spatially variable genes | DLPFC, 64 matched pairs, 128 genes | Pair accuracy ↑ | [0.7344](../src/llm2bio/data/evidence/t11.json) | [0.7656](../src/llm2bio/data/evidence/t11.json) | Moran's I (local control) |
| [T12](../benchmarks/t12) Temporally variable genes | Cuomo, second panel of 96 genes | Spearman rho ↑ | [0.8437](../src/llm2bio/data/evidence/t12.json) | [0.8521](../src/llm2bio/data/evidence/t12.json) | Cell-level eta squared (local control) |
| [T13](../benchmarks/t13) Subcellular RNA localization | Bento, 380 cell-gene views | Macro F1 ↑ | [0.6557](../src/llm2bio/data/evidence/t13.json) | [0.6964](../src/llm2bio/data/evidence/t13.json) | Geometry classifier (supervised) |
| [T14](../benchmarks/t14) Spot layer assignment | DLPFC, 192 spots, 8 sections | Section macro F1 ↑ | [0.8043](../src/llm2bio/data/evidence/t14.json) | [0.6739](../src/llm2bio/data/evidence/t14.json) | Same table only (input ablation) |
| [T15](../benchmarks/t15) Neighbor pair recovery | DLPFC, 2 four-section sets | Perfect pairing ↑ | [1.0000](../src/llm2bio/data/evidence/t15.json) | [1.0000](../src/llm2bio/data/evidence/t15.json) | Grid matching (local control) |
| [T16](../benchmarks/t16) Segmentation quality control | DLPFC, 16 comparisons | Pair accuracy ↑ | [0.8125](../src/llm2bio/data/evidence/t16.json) | [0.5000](../src/llm2bio/data/evidence/t16.json) | Smoothness (design control) |
| [T17](../benchmarks/t17) Expression from histology | Breast Visium, 96 windows, 8 genes | Mean Pearson r ↑ | [0.5754](../src/llm2bio/data/evidence/t17.json) | [0.4848](../src/llm2bio/data/evidence/t17.json) | Extra Trees (supervised follow-up) |
| [T18](../benchmarks/t18) Known-order 3D reconstruction | Allen CCFv3, 17 anchors, 112 hidden planes | Internal Dice ↑ | [0.8583](../src/llm2bio/data/evidence/t18.json) | [0.8582](../src/llm2bio/data/evidence/t18.json) | Distance fields (sensitivity control) |
| [T19](../benchmarks/t19) Spatial dynamics | ARTISTA, 3 hidden days, 4 channels | JS distance ↓ | [0.2842](../src/llm2bio/data/evidence/t19.json) | [0.2839](../src/llm2bio/data/evidence/t19.json) | Endpoint mean (local control) |
| [T20](../benchmarks/t20) Serial section ordering | MERFISH, 147 and 66 sections | Kendall tau ↑ | [0.9903](../src/llm2bio/data/evidence/t20.json) | [0.7332](../src/llm2bio/data/evidence/t20.json) | Path heuristic (post hoc control) |
| [T21](../benchmarks/t21) Expression super-resolution | osmFISH, 217 bins, 868 locations | SSE reduction ↑ | [0.4902](../src/llm2bio/data/evidence/t21.json) | [0.5436](../src/llm2bio/data/evidence/t21.json) | Blocked ridge (supervised) |
| [T22](../benchmarks/t22) Masked gene detection | osmFISH, 868 locations, 4 hidden genes | Macro AUROC ↑ | [0.7604](../src/llm2bio/data/evidence/t22.json) | [0.7686](../src/llm2bio/data/evidence/t22.json) | Blocked logistic (supervised) |
| [T23](../benchmarks/t23) Cell mixture proportions | Purified PBMC, 120 synthetic mixtures | Proportion RMSE ↓ | [0.0689](../src/llm2bio/data/evidence/t23.json) | [0.0852](../src/llm2bio/data/evidence/t23.json) | Poisson with fixed n (post hoc control) |

## Interpreting close scores

In T06 the model and the centroid classifier misclassified the same cell. T15 scores two pairing decisions. In T18 the model scored 0.00011653 higher on internal regions and interpolation scored higher on whole-brain overlap. In T19 mean distance was 0.2842 for the model and 0.2839 for the endpoint mean.

## Evaluation notes

### T01 · Section time ordering

Order five sections by recovery day from spatial maps of seven gene modules. The model placed 27 of 30 cross-day pairs correctly. The count diagnostic uses a single order repeated across the same presentations.

One sequence was shuffled three times. Total cell count alone recovers the order.

[Related source](https://doi.org/10.1126/science.abp9444) · [Score contributions](../src/llm2bio/data/evidence/t01.json)

### T02 · Single-cell time ordering

Rank cells from four differentiation days. Separate discovery and validation by donor and differentiation experiment. The same reader family scored 0.7294 without the revised representation.

Sampling day is an ordinal proxy. Smoothing uses other unlabeled validation cells.

[Related source](https://doi.org/10.1038/s41467-020-14457-z) · [Score contributions](../src/llm2bio/data/evidence/t02.json)

### T03 · Section registration

Read paired spatial maps, estimate a similarity transform and score nearest-neighbor layer agreement. Synthetic transformations are evaluated separately.

Most of the difference comes from two wide gaps. Layer agreement is a proxy for alignment.

[Related source](https://doi.org/10.1038/s41593-020-00787-0) · [Score contributions](../src/llm2bio/data/evidence/t03.json)

### T04 · Cortical domain segmentation

Outline cortical layers on spatial expression maps. Rasterize the polygons, score each section against its annotations, then average the eight section scores.

The model received the layer names and count. Two donors contributed eight sections.

[Related source](https://doi.org/10.1038/s41593-020-00787-0) · [Score contributions](../src/llm2bio/data/evidence/t04.json)

### T05 · Histology to expression retrieval

Match an H&E window to one of four local expression profiles. Module summaries gave 54 correct choices versus 36 with the top-gene lists.

Candidates come from the same section and are reused. Chance is 0.25.

[Related source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843) · [Score contributions](../src/llm2bio/data/evidence/t05.json)

### T06 · Cell-type annotation

Classify individual cells with four hallmark hormone genes masked. Removing the module names and group summaries preserved all 96 predictions.

Both methods made the same single error. The original cell labels are expression-derived.

[Related source](https://pubmed.ncbi.nlm.nih.gov/27667665/) · [Score contributions](../src/llm2bio/data/evidence/t06.json)

### T07 · Cell-cycle phase

Estimate a continuous phase from RNA and check it against paired fluorescence. Eight reference profiles reduced reader error to 0.1536.

Error is measured in fractions of a turn. The regression sees labeled cells from other donors.

[Related source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7197478/) · [Score contributions](../src/llm2bio/data/evidence/t07.json)

### T08 · Lymphoid structure detection

Distinguish tertiary lymphoid structures from ordinary immune aggregates. Score within patient to avoid pooling unrelated tissue distributions.

This is a paired input test. The patient-level interval for the difference includes zero.

[Related source](https://doi.org/10.5281/zenodo.18917100) · [Score contributions](../src/llm2bio/data/evidence/t08.json)

### T09 · Clone fate bias

Predict the monocyte share among two descendant lineages using an early RNA profile. Providing all early clone members gave a correlation of 0.4442.

Barcode-linked descendants describe a clone. The fate of one specific cell remains unobserved.

[Related source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7608074/) · [Score contributions](../src/llm2bio/data/evidence/t09.json)

### T10 · RNA direction proxy

Compare predicted directions in eight genes with an expression displacement. The post hoc rerun changed scaling, visible fields and instructions. The original reader score was -0.0150. Analytic derivatives and a single spatial section were tested separately.

A terminal-neighborhood displacement is a proxy. These cells have no tissue coordinates.

[Related source](https://doi.org/10.1038/s41587-020-0591-3) · [Score contributions](../src/llm2bio/data/evidence/t10.json)

### T11 · Spatially variable genes

Choose the gene with the stronger layer-associated effect in held-out donors. Match candidates for expression and detection to reduce abundance shortcuts.

The target is a cortical layer effect. The two validation donors agreed on 39 of 64 directions.

[Related source](https://doi.org/10.1038/s41593-020-00787-0) · [Score contributions](../src/llm2bio/data/evidence/t11.json)

### T12 · Temporally variable genes

Use four-day summaries from 32 donors to predict temporal effect ranks in 32 other donors. Reader correlation was 0.8091 with donor summaries.

The second gene panel shares the same donors. The score measures the association between expression and collection day.

[Related source](https://doi.org/10.1038/s41467-020-14457-z) · [Score contributions](../src/llm2bio/data/evidence/t12.json)

### T13 · Subcellular RNA localization

Read RNA locations relative to the cell outline and nucleus. Remove duplicate annotation keys before scoring all 380 distinct cell-gene pairs.

The five labels can overlap. Results vary across imaging platforms.

[Related source](https://pmc.ncbi.nlm.nih.gov/articles/PMC11289963/) · [Score contributions](../src/llm2bio/data/evidence/t13.json)

### T14 · Spot layer assignment

Assign layers at the same spots with identical text in both conditions. Adding a map corrected 35 predictions and introduced eight errors. A separate supervised logistic control scored 0.5522.

The map adds whole-section information. The study covers eight sections from two donors.

[Related source](https://doi.org/10.1038/s41593-020-00787-0) · [Score contributions](../src/llm2bio/data/evidence/t14.json)

### T15 · Neighbor pair recovery

Recover the two closest disjoint pairs in an anonymous set of four. Score the first permutation per donor, then use two repeats to check stability.

Both methods returned the same physical order and recovered one of the two complete sequences.

[Related source](https://doi.org/10.1038/s41593-020-00787-0) · [Score contributions](../src/llm2bio/data/evidence/t15.json)

### T16 · Segmentation quality control

Select the closer of two distorted segmentations against the spatial expression map. Their agreement gap is known from the reference labels.

Smoothness wins exactly half the time by design. The errors are synthetic.

[Related source](https://doi.org/10.1038/s41593-020-00787-0) · [Score contributions](../src/llm2bio/data/evidence/t16.json)

### T17 · Expression from histology

Predict relative expression for eight genes from histology. Score across windows within each patient and gene, then average equally.

The mean covers six patients. The retrieval task uses the same windows.

[Related source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843) · [Score contributions](../src/llm2bio/data/evidence/t17.json)

### T18 · Known-order 3D reconstruction

Keep slice order fixed and predict every missing plane. Estimate intervals on a half-brain grid, mirror and score five internal masks. The distance control sets absent regions to -6 voxels.

The two methods differ by 0.00011653 on internal structures in one atlas. Interpolation has higher whole-brain Dice.

[Related source](https://doi.org/10.1016/j.cell.2020.04.007) · [Score contributions](../src/llm2bio/data/evidence/t18.json)

### T19 · Spatial dynamics

Use days 2 and 20 to reconstruct days 5, 10 and 15. The correct time assignment ranked fourth of six. Providing measured intermediate density changes the task.

Each day comes from a different section. The score measures spatial distributions across days.

[Related source](https://doi.org/10.1126/science.abp9444) · [Score contributions](../src/llm2bio/data/evidence/t19.json)

### T20 · Serial section ordering

Recover section order twice per mouse using shuffled density images. Average trials within each mouse, then weight both mice equally.

The study measures overall rank correlation and local adjacencies separately. T18 starts from a known order.

[Related source](https://doi.org/10.1038/s41586-023-06808-9) · [Score contributions](../src/llm2bio/data/evidence/t20.json)

### T21 · Expression super-resolution

Allocate four measured totals across a bin using cell area, local positions and eight guide genes. Score error reduction against splitting each total evenly. Duplicate coordinates were removed before rebuilding the bins.

Each bin has four known locations and a measured total. The task allocates this total across the four locations.

[Related source](https://doi.org/10.1038/s41592-018-0175-z) · [Score contributions](../src/llm2bio/data/evidence/t21.json)

### T22 · Masked gene detection

Hide target counts and coarse totals. Predict whether a measured molecule is present using area and eight other genes. A separate same-section reference raised reader AUROC to 0.7821.

Mean prevalence is 0.8698. Detection is different from true biological absence.

[Related source](https://doi.org/10.1038/s41592-018-0175-z) · [Score contributions](../src/llm2bio/data/evidence/t22.json)

### T23 · Cell mixture proportions

Estimate four source fractions in pools of 8 or 20 cells. Both methods see the pool size and mean profiles from four independent reference subsets.

Real counts were mixed in silico. Each source is tied to a different enriched library.

[Related source](https://doi.org/10.1038/ncomms14049) · [Score contributions](../src/llm2bio/data/evidence/t23.json)
