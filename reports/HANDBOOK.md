# Archived handbook · 33 tasks

For the current study, see the [38 task inputs](../docs/inputs/) and [paired scores](../docs/results-38.csv).

[Task handbook](../docs/LLM2Bio-33-Task-Handbook.pdf) · [Primary scores](../docs/results-33.csv) · [212 additional comparisons](../docs/comparisons.csv) · [RNA velocity study](../pipelines/velocity/) · [Original paper table](RESULTS.md)

Each task has one selected comparison. The model scored better on 14 tasks, the comparator on 15, and the unrounded scores tied on four. The arrows show the preferred direction. Some tasks share samples. Metrics and training data vary by task.

Run `llm2bio verify --edition handbook` to recompute both scores in every row. The task ID opens the corresponding PDF page. The evidence link opens the paired contributions used by the verifier.

| ID | Task | Sample | Metric | Model | Comparison | Compared with | Data |
|:---|:---|:---|:---|---:|---:|:---|:---|
| [T01](../docs/LLM2Bio-33-Task-Handbook.pdf#page=5) | Section time ordering | ARTISTA, 5 sections | Exact order ↑ | 0.3333 | 1.0000 | Count order | [Evidence](../src/llm2bio/data/evidence/t01.json) |
| [T02](../docs/LLM2Bio-33-Task-Handbook.pdf#page=6) | Single-cell time ordering | Cuomo, 384 cells from 32 donors | Kendall tau-b ↑ | 0.7671 | 0.7851 | HVG PC1 | [Evidence](../src/llm2bio/data/evidence/t02.json) |
| [T03](../docs/LLM2Bio-33-Task-Handbook.pdf#page=7) | Section registration | DLPFC, 6 pairs from 2 donors | Layer agreement ↑ | 0.8394 | 0.7686 | Grid search | [Evidence](../src/llm2bio/data/evidence/t03.json) |
| [T04](../docs/LLM2Bio-33-Task-Handbook.pdf#page=8) | Cortical domain segmentation | DLPFC, 8 sections, 33,086 labeled spots | Adjusted Rand index ↑ | 0.6192 | 0.5448 | Smoothed Ward | [Evidence](../src/llm2bio/data/evidence/t04.json) |
| [T05](../docs/LLM2Bio-33-Task-Handbook.pdf#page=9) | Histology to expression retrieval | Breast Visium, 96 windows, 6 patients | Top-1 accuracy ↑ | 0.5625 | 0.4583 | Ridge retrieval | [Evidence](../src/llm2bio/data/evidence/t05.json) |
| [T06](../docs/LLM2Bio-33-Task-Handbook.pdf#page=10) | Cell-type annotation | Xin islets, 96 new cells, 4 types | Macro F1 ↑ | 0.9896 | 0.9896 | Nearest centroid | [Evidence](../src/llm2bio/data/evidence/t06.json) |
| [T07](../docs/LLM2Bio-33-Task-Handbook.pdf#page=11) | Cell-cycle phase | FUCCI, 96 new cells, 6 donors | Circular MAE ↓ | 0.1747 | 0.1379 | Circular ridge | [Evidence](../src/llm2bio/data/evidence/t07.json) |
| [T08](../docs/LLM2Bio-33-Task-Handbook.pdf#page=12) | Lymphoid structure detection | Breast Visium, 74 centers across 4 patients | Mean AUROC ↑ | 0.6772 | 0.6107 | Image + RNA ridge | [Evidence](../src/llm2bio/data/evidence/handbook-t08.json) |
| [T09](../docs/LLM2Bio-33-Task-Handbook.pdf#page=13) | Clone fate bias | LARRY, 96 new clones | Spearman rho ↑ | 0.4340 | 0.4007 | Ridge score | [Evidence](../src/llm2bio/data/evidence/t09.json) |
| [T10](../docs/LLM2Bio-33-Task-Handbook.pdf#page=14) | RNA velocity direction | Mouse pancreas, 145 cells | Mean cosine ↑ | 0.1781 | 0.1776 | Same-page scVelo | [Evidence](../src/llm2bio/data/evidence/handbook-t10.json) |
| [T11](../docs/LLM2Bio-33-Task-Handbook.pdf#page=15) | Spatially variable genes | DLPFC, 64 matched pairs, 128 genes | Pair accuracy ↑ | 0.7344 | 0.7656 | Moran's I | [Evidence](../src/llm2bio/data/evidence/t11.json) |
| [T12](../docs/LLM2Bio-33-Task-Handbook.pdf#page=16) | Temporally variable genes | Cuomo, second panel of 96 genes | Spearman rho ↑ | 0.8437 | 0.8521 | Cell-level eta squared | [Evidence](../src/llm2bio/data/evidence/t12.json) |
| [T13](../docs/LLM2Bio-33-Task-Handbook.pdf#page=17) | Subcellular RNA localization | Bento, 380 cell-gene views | Macro F1 ↑ | 0.6557 | 0.6964 | Geometry classifier | [Evidence](../src/llm2bio/data/evidence/t13.json) |
| [T14](../docs/LLM2Bio-33-Task-Handbook.pdf#page=18) | Spot layer assignment | DLPFC, 192 spots in 8 sections | Section macro F1 ↑ | 0.8043 | 0.5522 | Local logistic | [Evidence](../src/llm2bio/data/evidence/handbook-t14.json) |
| [T15](../docs/LLM2Bio-33-Task-Handbook.pdf#page=19) | Neighbor pair recovery | DLPFC, 2 four-section sets | Perfect pairing ↑ | 1.0000 | 1.0000 | Grid matching | [Evidence](../src/llm2bio/data/evidence/t15.json) |
| [T16](../docs/LLM2Bio-33-Task-Handbook.pdf#page=20) | Segmentation quality control | DLPFC, 16 comparisons | Pair accuracy ↑ | 0.8125 | 0.5000 | Smoothness | [Evidence](../src/llm2bio/data/evidence/t16.json) |
| [T17](../docs/LLM2Bio-33-Task-Handbook.pdf#page=21) | Expression from histology | Breast Visium, 96 windows, 8 genes | Mean Pearson r ↑ | 0.5754 | 0.4848 | Extra Trees | [Evidence](../src/llm2bio/data/evidence/t17.json) |
| [T18](../docs/LLM2Bio-33-Task-Handbook.pdf#page=22) | Known-order 3D reconstruction | Allen CCFv3, 17 anchors, 112 hidden planes | Internal Dice ↑ | 0.8583 | 0.8582 | Distance fields | [Evidence](../src/llm2bio/data/evidence/t18.json) |
| [T19](../docs/LLM2Bio-33-Task-Handbook.pdf#page=23) | Spatial dynamics | ARTISTA, 3 hidden days, 4 channels | JS distance ↓ | 0.2842 | 0.2839 | Endpoint mean | [Evidence](../src/llm2bio/data/evidence/t19.json) |
| [T20](../docs/LLM2Bio-33-Task-Handbook.pdf#page=24) | Serial section ordering | MERFISH, 147 and 66 sections | Kendall tau ↑ | 0.9903 | 0.7332 | Path heuristic | [Evidence](../src/llm2bio/data/evidence/t20.json) |
| [T21](../docs/LLM2Bio-33-Task-Handbook.pdf#page=25) | Expression super-resolution | osmFISH, 217 bins, 868 locations | SSE reduction ↑ | 0.4902 | 0.5436 | Blocked ridge | [Evidence](../src/llm2bio/data/evidence/t21.json) |
| [T22](../docs/LLM2Bio-33-Task-Handbook.pdf#page=26) | Masked gene detection | osmFISH, 868 locations, 4 hidden genes | Macro AUROC ↑ | 0.7604 | 0.7686 | Blocked logistic | [Evidence](../src/llm2bio/data/evidence/t22.json) |
| [T23](../docs/LLM2Bio-33-Task-Handbook.pdf#page=27) | Cell mixture proportions | Purified PBMC, 120 synthetic mixtures | Proportion RMSE ↓ | 0.0689 | 0.0852 | Poisson with fixed n | [Evidence](../src/llm2bio/data/evidence/t23.json) |
| [T24](../docs/LLM2Bio-33-Task-Handbook.pdf#page=28) | Surface proteins from RNA | 10x PBMC, 96 cells and 8 surface proteins | Mean Spearman ρ ↑ | 0.5033 | 0.5105 | Prototype match | [Evidence](../src/llm2bio/data/evidence/handbook-t24.json) |
| [T25](../docs/LLM2Bio-33-Task-Handbook.pdf#page=29) | RNA–protein matching | 10x PBMC, 24 groups of 4 cells | Match accuracy ↑ | 0.7708 | 0.7708 | Ridge matching | [Evidence](../src/llm2bio/data/evidence/handbook-t25.json) |
| [T26](../docs/LLM2Bio-33-Task-Handbook.pdf#page=30) | RNA from open chromatin | 10x Multiome, 128 groups of 12 nuclei | Mean Spearman ρ ↑ | 0.5935 | 0.5453 | Normalized ridge | [Evidence](../src/llm2bio/data/evidence/handbook-t26.json) |
| [T27](../docs/LLM2Bio-33-Task-Handbook.pdf#page=31) | Blood cell responses | Kang, 640 pooled values across 8 donors | RMSE ↓ | 0.1337 | 0.1696 | Gene-wise ridge | [Evidence](../src/llm2bio/data/evidence/handbook-t27.json) |
| [T28](../docs/LLM2Bio-33-Task-Handbook.pdf#page=32) | Expression signature matching | Open Problems, 80 records in 20 groups | Match accuracy ↑ | 0.8125 | 0.8875 | Three-source mean | [Evidence](../src/llm2bio/data/evidence/handbook-t28.json) |
| [T29](../docs/LLM2Bio-33-Task-Handbook.pdf#page=33) | Clonal RNA prediction | LARRY, 96 test clones and 664 development clones | SSE reduction ↑ | 0.0654 | 0.0939 | Ridge regression | [Evidence](../src/llm2bio/data/evidence/handbook-t29.json) |
| [T30](../docs/LLM2Bio-33-Task-Handbook.pdf#page=34) | Tonsil protein mapping | Visium, 96 tissue blocks in 8 regions | Mean Spearman ρ ↑ | 0.6078 | 0.6664 | Coding RNA | [Evidence](../src/llm2bio/data/evidence/handbook-t30.json) |
| [T31](../docs/LLM2Bio-33-Task-Handbook.pdf#page=35) | Cell division forecasting | LFCT U87, 60 pairs across 4 fields | Pair accuracy ↑ | 0.5833 | 0.6000 | Logistic regression | [Evidence](../src/llm2bio/data/evidence/handbook-t31.json) |
| [T32](../docs/LLM2Bio-33-Task-Handbook.pdf#page=36) | Cell cycle from microscopy | RPE1, 96 complete tracks | MAE (points) ↓ | 13.5469 | 12.7098 | Extra Trees | [Evidence](../src/llm2bio/data/evidence/handbook-t32.json) |
| [T33](../docs/LLM2Bio-33-Task-Handbook.pdf#page=37) | Live-seq pair ordering | Live-seq, 9 paired RNA record IDs | Pair accuracy ↑ | 1.0000 | 1.0000 | Stage centroid | [Evidence](../src/llm2bio/data/evidence/handbook-t33.json) |

## Changes from the first edition

All 23 original model scores are unchanged. The handbook changes the selected comparator in three rows. The paper results and their evidence remain available through `llm2bio verify`.

| Task | Paper comparator | Handbook comparator |
|:---|:---|:---|
| T08 | Expression only 0.6635 | Image + RNA ridge 0.6107 |
| T10 | OLS residual 0.2442 | Same-page scVelo 0.1776 |
| T14 | Same table only 0.6739 | Local logistic 0.5522 |

## Reading the evidence

T24 averages eight per-protein correlations. T25 and T28 average matching accuracy over equally sized groups of four. T26 and T30 average rank correlations for each page and target. T27 takes the square root of the mean squared error over 32 equal pages. T29 divides total squared error by the summed errors of the development mean, then subtracts this ratio from one.

T31 uses the open LFCT U87 evaluation. Each pair contains exactly one track that branches within an hour. The evidence also contains field numbers, binary outcomes and estimates for track A. T32 gives absolute errors in percentage points. T33 gives credit per public pair identifier.

The handbook records the original research file paths for provenance. Use the links here for the public evidence. The 212 supplementary rows and the 87 RNA velocity comparisons include repeated cases and overlapping experiments. The verifier recomputes the primary scores from saved outputs.

## Inputs and evaluation scope

### T01 · Section time ordering

Order five sections by recovery day from spatial maps of seven gene modules. The model placed 27 of 30 cross-day pairs correctly. The count diagnostic uses a single order repeated across the same presentations.

One sequence was shuffled three times. Total cell count alone recovers the order.

[Source](https://doi.org/10.1126/science.abp9444)

### T02 · Single-cell time ordering

Rank cells from four differentiation days. Separate discovery and validation by donor and differentiation experiment. The same reader family scored 0.7294 without the revised representation.

The first principal component used more genes. Using the same eight displayed columns, Scanpy DPT scored 0.6877. The reader ordered 93.79% of cross-day pairs correctly. Sampling day is a proxy for cell state.

[Source](https://doi.org/10.1038/s41467-020-14457-z)

### T03 · Section registration

Read paired spatial maps, estimate a similarity transform and score nearest-neighbor layer agreement. Synthetic transformations are evaluated separately.

NCC scored 0.8142 on these pairs. A separate four-section test across three donors measured proximity and layer agreement together. The model scored 0.7113 and pairwise NCC 0.6916.

[Source](https://doi.org/10.1038/s41593-020-00787-0)

### T04 · Cortical domain segmentation

Outline cortical layers on spatial expression maps. Rasterize the polygons, score each section against its annotations, then average the eight section scores.

The model received the layer names and count. Two donors contributed eight sections.

[Source](https://doi.org/10.1038/s41593-020-00787-0)

### T05 · Histology to expression retrieval

Match an H&E window to one of four local expression profiles. Module summaries gave 54 correct choices versus 36 with the top-gene lists.

Candidates come from the same section and are reused. Chance is 0.25.

[Source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843)

### T06 · Cell-type annotation

Classify individual cells with four hallmark hormone genes masked. Removing the module names and group summaries preserved all 96 predictions.

Both methods made the same single error. The original cell labels are expression-derived.

[Source](https://pubmed.ncbi.nlm.nih.gov/27667665/)

### T07 · Cell-cycle phase

Estimate a continuous phase from RNA and check it against paired fluorescence. Eight reference profiles reduced reader error to 0.1536.

Error is measured in fractions of a turn. The regression sees labeled cells from other donors.

[Source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7197478/)

### T08 · Lymphoid structure detection

Rank pathology-labeled lymphoid structures against ordinary aggregates using histology and eight expression modules. AUROC is averaged over four patients.

Ridge used all other patients for training. The same reader scored 0.6635 on RNA alone. Screening an entire slide is a separate task.

[Source](https://doi.org/10.5281/zenodo.18917100)

### T09 · Clone fate bias

Predict the monocyte share among two descendant lineages using an early RNA profile. Providing all early clone members gave a correlation of 0.4442.

Barcode-linked descendants describe a clone. The fate of one specific cell remains unobserved.

[Source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7608074/)

### T10 · RNA velocity direction

Estimate an eight-gene direction from scaled spliced and unspliced RNA. The reference is displacement toward a terminal neighborhood. Both methods used the displayed data.

With access to all 3,696 cells, scVelo scored 0.2958. The real-cell references measure direction. The simulation provides known instantaneous derivatives.

[Source](https://doi.org/10.1038/s41587-020-0591-3)

### T11 · Spatially variable genes

Choose the gene with the stronger layer-associated effect in held-out donors. Match candidates for expression and detection to reduce abundance shortcuts.

The target is a cortical layer effect. The two validation donors agreed on 39 of 64 directions.

[Source](https://doi.org/10.1038/s41593-020-00787-0)

### T12 · Temporally variable genes

Use four-day summaries from 32 donors to predict temporal effect ranks in 32 other donors. Reader correlation was 0.8091 with donor summaries.

The second panel shares the donors from the first panel. On the same cell summaries, the Welch F statistic scored 0.8418. The target is association with day.

[Source](https://doi.org/10.1038/s41467-020-14457-z)

### T13 · Subcellular RNA localization

Read RNA locations relative to the cell outline and nucleus. Remove duplicate annotation keys before scoring all 380 distinct cell-gene pairs.

The five labels can overlap. Results vary across imaging platforms.

[Source](https://pmc.ncbi.nlm.nih.gov/articles/PMC11289963/)

### T14 · Spot layer assignment

Assign a cortical layer or white matter to each spot. The score averages macro F1 across eight sections. The local classifier used less spatial context.

The same model scored 0.6739 with the table alone and 0.8043 with tissue maps. That comparison isolates the effect of adding images.

[Source](https://doi.org/10.1038/s41593-020-00787-0)

### T15 · Neighbor pair recovery

Recover the two closest disjoint pairs in an anonymous set of four. Score the first permutation per donor, then use two repeats to check stability.

Both methods returned the same physical order and recovered one of the two complete sequences.

[Source](https://doi.org/10.1038/s41593-020-00787-0)

### T16 · Segmentation quality control

Select the closer of two distorted segmentations against the spatial expression map. Their agreement gap is known from the reference labels.

Smoothness wins exactly half the time by design. The errors are synthetic.

[Source](https://doi.org/10.1038/s41593-020-00787-0)

### T17 · Expression from histology

Predict relative expression for eight genes from histology. Score across windows within each patient and gene, then average equally.

The mean covers six patients. The retrieval task uses the same windows.

[Source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843)

### T18 · Known-order 3D reconstruction

Keep slice order fixed and predict every missing plane. Estimate intervals on a half-brain grid, mirror and score five internal masks. The distance control sets absent regions to -6 voxels.

The two methods differ by 0.00011653 on internal structures in one atlas. Interpolation has higher whole-brain Dice.

[Source](https://doi.org/10.1016/j.cell.2020.04.007)

### T19 · Spatial dynamics

Use days 2 and 20 to reconstruct days 5, 10 and 15. The correct time assignment ranked fourth of six. Providing measured intermediate density changes the task.

In a separate test with four observed days, mean distance was 0.2857 for the reader, 0.2983 for linear interpolation and 0.2700 for the four-day mean. The maps represent spatial distributions from different tissue sections.

[Source](https://doi.org/10.1126/science.abp9444)

### T20 · Serial section ordering

Recover section order twice per mouse using shuffled density images. Average trials within each mouse, then weight both mice equally.

The study measures overall rank correlation and local adjacencies separately. T18 starts from a known order.

[Source](https://doi.org/10.1038/s41586-023-06808-9)

### T21 · Expression super-resolution

Allocate four measured totals across a bin using cell area, local positions and eight guide genes. Score error reduction against splitting each total evenly. Duplicate coordinates were removed before rebuilding the bins.

Each osmFISH bin contains four known positions. A separate five-sample CosMx test found an error reduction of 0.4658 for the reader and 0.3583 for a local rate weighted by cell count. Neither test locates new cells.

[Source](https://doi.org/10.1038/s41592-018-0175-z)

### T22 · Masked gene detection

Hide target counts and coarse totals. Predict whether a measured molecule is present using area and eight other genes. A separate same-section reference raised reader AUROC to 0.7821.

Mean prevalence is 0.8698. Detection is different from true biological absence.

[Source](https://doi.org/10.1038/s41592-018-0175-z)

### T23 · Cell mixture proportions

Estimate four source fractions in pools of 8 or 20 cells. Both methods see the pool size and mean profiles from four independent reference subsets.

Real counts were mixed in silico. Each source is tied to a different enriched library.

[Source](https://doi.org/10.1038/ncomms14049)

### T24 · Surface proteins from RNA

Predict eight antibody signals from a 36-gene RNA panel and eight reference profiles from another library. Average the rank correlation across proteins.

Without reference profiles the reader scored 0.3580. Within broad cell classes, the correlation with measured proteins was 0.0605.

[Source](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0)

### T25 · RNA–protein matching

Match each RNA profile to one of four shuffled antibody profiles. Cell barcodes establish the correct assignment. The reader had no paired examples.

Both methods matched 74 of 96 cells. The same total can come from different assignments. The reader matched 48 of 48 in mixed groups and 26 of 48 in single-class groups.

[Source](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0)

### T26 · RNA from open chromatin

Use accessibility at 16 loci to rank RNA abundance for eight genes. Each score compares 16 groups within one page. The table averages 64 page and gene correlations.

The unit is a group of 12 nuclei. On a second library, the reader scored 0.5132 with gene names and 0.4169 with names hidden.

[Source](https://www.10xgenomics.com/datasets/pbmc-from-a-healthy-donor-no-cell-sorting-3-k-1-standard-2-0-0)

### T27 · Blood cell responses

Recover signed expression differences from a baseline measurement and four reference populations. Each page has 20 targets. Pool their squared errors before taking the square root.

The reference pairs cell populations from the same donor. Different cells contributed to each condition. The score measures change at the population level.

[Source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE96583)

### T28 · Expression signature matching

Match anonymous statistical signatures across cell populations using four candidates per group. The reader matched 65 of 80 records. Matching the average of three source signatures recovered 71.

The illustration shows a companion experiment in which the reader estimated the target values without candidates. Its error is separate from the matching score.

[Source](https://proceedings.neurips.cc/paper_files/paper/2024/hash/24c4d51f3ef48dd2dbab78243ecb26a1-Abstract-Datasets_and_Benchmarks_Track.html)

### T29 · Clonal RNA prediction

Predict mean day 6 expression for eight genes from the day 2 members of each clone. The score is one minus the ratio of total squared error to the error of the development mean.

The comparison uses the same early-clone information. The targets describe later relatives of sampled cells. T09 measures lineage fractions instead.

[Source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7608074/)

### T30 · Tonsil protein mapping

Rank 12 blocks within each region by antibody enrichment for three proteins. The reader saw RNA and tissue images. The comparison ranked the RNA for the corresponding gene.

The 24 rank correlations come from eight regions in one section. Blocks and proteins from this section share the same tissue context.

[Source](https://www.10xgenomics.com/datasets/gene-protein-expression-library-of-human-tonsil-cytassist-ffpe-2-standard)

### T31 · Cell division forecasting

Use nine positions over two hours to choose which track in a pair branches in the next hour. The reader identified 35 of 60 pairs and the classifier identified 36.

One track in each pair branches. The test measures ranking within these pairs. Giving each field equal weight reverses the ordering, with 0.5679 for the reader and 0.5438 for regression.

[Source](https://doi.org/10.5281/zenodo.20186357)

### T32 · Cell cycle from microscopy

Estimate elapsed cycle time from three images spanning two hours. The target is the percentage of a complete track already elapsed. The error is measured in percentage points.

The reader saw six labeled examples. The comparison learned from 262 tracks. This uses complete tracks and a different reference from the RNA phase task in T07.

[Source](https://doi.org/10.5281/zenodo.14774038)

### T33 · Live-seq pair ordering

Identify the day 2 column in each pair of anonymized RNA profiles. Both methods selected the correct column for all nine pair IDs.

The public tables contain nine complete IDs. The original study reports eight barcode-confirmed pairs. Their correspondence to the nine public IDs is unresolved.

[Source](https://www.nature.com/articles/s41586-022-05046-9)
