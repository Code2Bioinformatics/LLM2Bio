# Data sources and attribution

Each task number opens an English [study input](docs/inputs/). The dataset
link explains where the measurements or annotations came from and how we
prepared them. A single input can show a subset of the full evaluation.
Several tasks share cells, donors, sections or images.

## Sources for the 38 research tasks

LLM2Bio computed the model and comparison scores on the same evaluation
cases within each task. Methods sometimes had different training data,
reference labels or context. The **comparison** column names the method in
the [paired results](reports/RESULTS.md). The **related publication** column
includes methods we ran, adapted or cited for context. The
[input table](docs/task-tokenization.csv) records that distinction for
each task. See the [methods](reports/METHODS.md) and
[control table](reports/controls.csv) for the comparison designs.

| Input | Data and evaluation units | Comparison | Related publication |
|:---|:---|:---|:---|
| [T01](docs/inputs/t01/) | [ARTISTA](#artista), 5 sections in three shuffles | Total cell count | [Spectral seriation](https://doi.org/10.1137/s0097539795285771) |
| [T02](docs/inputs/t02/) | [Cuomo iPSCs](#differentiation), 384 cells from 32 donors | First principal component of highly variable genes | [Diffusion pseudotime](https://doi.org/10.1038/nmeth.3971) |
| [T03](docs/inputs/t03/) | [DLPFC](#human-cortical-sections), 6 section pairs | Grid search for a similarity transform | [PASTE](https://doi.org/10.1038/s41592-022-01459-6) |
| [T04](docs/inputs/t04/) | [DLPFC](#human-cortical-sections), 8 sections | Spatial Ward clustering after smoothing | [GraphST](https://doi.org/10.1038/s41467-023-36796-3) |
| [T05](docs/inputs/t05/) | [Breast Visium](#breast-visium), 96 windows from six patients | Ridge retrieval by cosine similarity | [Loki Retrieve](https://doi.org/10.1038/s41592-025-02707-1) |
| [T06](docs/inputs/t06/) | [Human islets](#human-islets), 96 cells across four classes | Nearest class centroid with the donor held out | [SingleR](https://doi.org/10.1038/s41590-018-0276-y) |
| [T07](docs/inputs/t07/) | [FUCCI](#fucci), 96 cells from six donors | Circular ridge regression | [peco](https://doi.org/10.1101/gr.247759.118) |
| [T08](docs/inputs/t08/) | [Breast Visium](#breast-visium), 74 centers in four patients | Ridge regression on histology and RNA | [HookNet-TLS](https://doi.org/10.1038/s43856-023-00421-7) |
| [T09](docs/inputs/t09/) | [LARRY](#larry), 96 clones | Ridge regression on 203 other clones | [CoSpar](https://doi.org/10.1038/s41587-022-01209-1) |
| [T10](docs/inputs/t10/) | [Mouse pancreas](#mouse-pancreas), 145 pre-endocrine cells | Deterministic scVelo on query pages | [scVelo](https://doi.org/10.1038/s41587-020-0591-3) |
| [T11](docs/inputs/t11/) | [DLPFC](#human-cortical-sections), 64 gene pairs | Six-neighbor Moran’s I | [SpatialDE](https://doi.org/10.1038/nmeth.4636) |
| [T12](docs/inputs/t12/) | [Cuomo iPSCs](#differentiation), 96 genes | Cell-level variance explained by day | [tradeSeq](https://doi.org/10.1038/s41467-020-14766-3) |
| [T13](docs/inputs/t13/) | [Bento](#bento), 380 cell–gene pairs | Logistic regression on geometry | [RNAforest](https://doi.org/10.1186/s13059-024-03217-7) |
| [T14](docs/inputs/t14/) | [DLPFC](#human-cortical-sections), 192 spots in eight sections | Logistic regression on local features | [CeLEry](https://doi.org/10.1038/s41467-023-39895-3) |
| [T15](docs/inputs/t15/) | [DLPFC](#human-cortical-sections), 2 sets of four sections | Grid registration and pairing | [VALIS](https://doi.org/10.1038/s41467-023-40218-9) |
| [T16](docs/inputs/t16/) | [DLPFC](#human-cortical-sections), 16 pairs of perturbed maps | Neighbor agreement | [SACCELERATOR](https://doi.org/10.1038/s41592-026-03194-8) |
| [T17](docs/inputs/t17/) | [Breast Visium](#breast-visium), 96 windows shared with T05 | Extra Trees regression | [ST-Net](https://doi.org/10.1038/s41551-020-0578-x) |
| [T18](docs/inputs/t18/) | [Allen Mouse Brain CCFv3](#allen-mouse-brain-ccfv3), 112 hidden planes | Signed-distance interpolation | [Shape-based interpolation](https://doi.org/10.1109/42.52980) |
| [T19](docs/inputs/t19/) | [ARTISTA](#artista), 3 hidden days and four channels | Mean of the endpoint maps | [stVCR](https://doi.org/10.1038/s41592-026-03010-3) |
| [T20](docs/inputs/t20/) | [Mouse brain MERFISH](#mouse-brain-merfish), 147 and 66 sections | Nearest-neighbor path with 2-opt refinement | [VALIS](https://doi.org/10.1038/s41467-023-40218-9) |
| [T21](docs/inputs/t21/) | [osmFISH](#osmfish), 217 four-cell bins | Ridge regression across spatial bands | [Thor](https://doi.org/10.1038/s41467-025-62593-1) |
| [T22](docs/inputs/t22/) | [osmFISH](#osmfish), 868 cells shared with T21 | Logistic regression across spatial bands | [scProjection](https://doi.org/10.1038/s41467-023-40744-6) |
| [T23](docs/inputs/t23/) | [Purified blood](#purified-blood), 120 constructed mixtures | Poisson fit with known pool size | [CIBERSORT](https://doi.org/10.1038/nmeth.3337) |
| [T24](docs/inputs/t24/) | [10x PBMCs](#blood-rna-and-surface-proteins), 96 cells and eight proteins | RNA prototype matching | [cTP-net](https://doi.org/10.1038/s41467-020-14391-0) |
| [T25](docs/inputs/t25/) | [10x PBMCs](#blood-rna-and-surface-proteins), 24 groups of four cells | Ridge matching | [MaxFuse](https://doi.org/10.1038/s41587-023-01935-0) |
| [T26](docs/inputs/t26/) | [10x Multiome](#open-chromatin-and-rna), 128 groups of 12 nuclei | Ridge regression on normalized inputs | [MultiVI](https://doi.org/10.1038/s41592-023-01909-9) |
| [T27](docs/inputs/t27/) | [Kang PBMCs](#blood-cell-responses), 640 held-out values | Gene-wise ridge regression | [scGen](https://doi.org/10.1038/s41592-019-0494-8) |
| [T28](docs/inputs/t28/) | [Open Problems](#expression-signature-matching), 80 records | Mean of three source profiles | [Connectivity Map](https://doi.org/10.1016/j.cell.2017.10.049) |
| [T29](docs/inputs/t29/) | [LARRY](#larry), 96 clones | Multi-output ridge regression | [PRESCIENT](https://doi.org/10.1038/s41467-021-23518-w) |
| [T30](docs/inputs/t30/) | [Tonsil Visium](#spatial-proteins-in-human-tonsil), 96 blocks of 36 spots | Rank by the corresponding RNA | [DGAT](https://doi.org/10.1038/s41467-026-73114-z) |
| [T31](docs/inputs/t31/) | [LFCT U87](#cell-division-forecasting), 60 track pairs across four fields | Logistic regression on motion | [Division-time prediction](https://doi.org/10.1038/srep32962) |
| [T32](docs/inputs/t32/) | [RPE1](#cell-cycle-in-microscopy), 96 complete tracks | Extra Trees regression | [DeepCycle](https://doi.org/10.15252/msb.20209474) |
| [T33](docs/inputs/t33/) | [Live-seq](#paired-rna-records), 9 archive pair IDs | Nearest stage centroid | [scmap](https://doi.org/10.1038/nmeth.4644) |
| [T34](docs/inputs/t34/) | [Spateo](#regional-rna-change), 36 tissue bands | Unspliced RNA residual | [scVelo](https://doi.org/10.1038/s41587-020-0591-3) |
| [T35](docs/inputs/t35/) | [PIC-seq](#pic-seq-sorting-events), 48 events in replicate 4 | Scrublet | [Scrublet](https://doi.org/10.1016/j.cels.2018.11.005) |
| [T36](docs/inputs/t36/) | [Tonsil Visium](#protein-orientation), 128 boundaries in one section | Seurat anchor transfer | [Seurat](https://doi.org/10.1016/j.cell.2019.05.031) |
| [T37](docs/inputs/t37/) | [MCF7](#reporter-forecasting), 32 complete tracks | Linear trend extrapolation | [Damped Holt](https://doi.org/10.1287/mnsc.31.10.1237) |
| [T38](docs/inputs/t38/) | [SpaMTP](#spatial-ion-gradients), 61 pairs and three peaks | Tangram transfer | [Tangram](https://doi.org/10.1038/s41592-021-01264-7) |

The [representation study](reports/REPRESENTATIONS.md) and its
[condition table](reports/representations.csv) describe additional inputs
for the same questions. The [synthetic teaching recipes](benchmarks/)
demonstrate the software interface with separate examples and local baselines.

## Datasets and transformations

### ARTISTA

[Wei et al. (2022)](https://doi.org/10.1126/science.abp9444) released axolotl
telencephalon measurements in [ARTISTA, STDS0000056](https://db.cngb.org/stomics/datasets/STDS0000056).
T01 and T19 share five sections from
[Regeneration.h5ad](https://db.cngb.org/stomics/artista/download/), one each
at 2, 5, 10, 15 and 20 days after injury. Selection and spatial filtering followed
the [Figure 3 notebook](https://github.com/QiangweiPeng/stVCR/blob/26aa79a63eba7a5e21726b1eb95bf6bb61cfe699/tutorial/03_ARTISTA_dynamics.ipynb)
from [Peng et al. (2026)](https://doi.org/10.1038/s41592-026-03010-3), retaining
46,189 cells. T01 shows cell density. The [T19 analysis](pipelines/dynamics/)
uses aggregate maps on an 8 × 16 grid. The cover shows the five sections.
The [five-section film](pipelines/dynamics/fields/) uses quantized display
coordinates, grouped labels and neighborhood colors from those cells.
The two [moving windows](pipelines/dynamics/paths/) use 936 of these
locations. Each window retains its original section row indices.
LLM2Bio supplied the motion estimates and local connections. The paths
illustrate inferred movement between independently sampled sections.

### Differentiation

[Cuomo et al. (2020)](https://doi.org/10.1038/s41467-020-14457-z) provided
[iPSC counts and metadata](https://zenodo.org/records/3625024) under [CC BY 4.0].
T02 and T12 used a balanced subset of 64 donors measured over four days.
Discovery and validation had 32 donors each, with no shared differentiation
experiments. T02 smoothed expression using other unlabeled validation cells.
The 384 T02 queries used daily references from the discovery group.
T12 compared gene summaries in discovery cells with time effects computed
from pooled measurements for each validation donor and day.

Separate T02 and T12 analyses used human H9 cells from
[Chu et al. (2016)](https://doi.org/10.1186/s13059-016-1033-x)
([GSE75748](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE75748))
and mouse embryos from [Goolam et al. (2016)](https://doi.org/10.1016/j.cell.2016.01.047)
([E-MTAB-3321](https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-3321))
and [Deng et al. (2014)](https://doi.org/10.1126/science.1245316)
([GSE45719](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE45719)).

### Human cortical sections

[Maynard et al. (2021)](https://doi.org/10.1038/s41593-020-00787-0) profiled
the human dorsolateral prefrontal cortex (DLPFC). We paired
[HumanPilot](https://github.com/LieberInstitute/HumanPilot) expression matrices
and spot positions with layer labels from [Hu and Zhou, ST data for ADEPT](https://doi.org/10.5281/zenodo.7591162)
([CC BY 4.0]). T03, T04, T14, T15 and T16 reuse eight sections from two
donors. T11 used two sections from a third donor for discovery and these eight
for validation. [Daly et al. (2021)](https://doi.org/10.1093/bioinformatics/btab447)
document the close pairs. T03 scores nearest-neighbor layer agreement, which
differs from the transport-based metric in [PASTE](https://doi.org/10.1038/s41592-022-01459-6).

### Breast Visium

The [breast tumor atlas](https://ega-archive.org/studies/EGAS00001008558)
provides public Visium outputs in [GSE351843](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843),
part of [GSE351850](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351850).
We used processed counts, spot positions, image scales and H&E images.
[van der Leij and Swarbrick (2026)](https://doi.org/10.5281/zenodo.18917100)
provided pathology annotations under [CC BY 4.0]. Six tumor sections had both
tertiary lymphoid structures and ordinary lymphoid aggregates. T05 and T17
share crops from 16 windows per section. We resized the images for display
and pooled expression from the corresponding circular regions. T08 pairs
histology with RNA from three neighborhood sizes at 74 centers in four patients.
The project used no controlled-access sequencing reads.

### Human islets

[Xin et al. (2016)](https://doi.org/10.1016/j.cmet.2016.08.018) deposited
[GSE81608](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE81608).
T06 sampled from the archived 1,600-column RPKM matrix and its expression-derived
annotations. The paper describes 1,492 cells. The evaluation balanced four
islet types and masked their signature hormone genes. For T06 we standardized
32 markers across the full matrix and shuffled the marker columns. The
[islet review](https://doi.org/10.1210/endrev/bnab010) informed the panel.

### FUCCI

[Hsiao et al. (2020)](https://doi.org/10.1101/gr.247759.118) paired RNA
measurements with fluorescence in [GSE121265](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE121265).
The 888-cell cohort supplied both the five core genes and the phase reference.
T07 used 16 evaluation cells per donor and measured circular error in turns.
We derived eight phase references from the other five donors. The marker
modules draw on [periodic expression](https://doi.org/10.1091/mbc.02-02-0030)
and the [Seurat cell-cycle marker list](https://satijalab.org/seurat/articles/cell_cycle_vignette.html).

### LARRY

[Weinreb et al. (2020)](https://doi.org/10.1126/science.aaw3381) released
[mouse hematopoietic clone assignments and metadata](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4185642).
T09 and T29 use normalized expression values from the authors’ [SPRING](https://doi.org/10.1093/bioinformatics/btx792)
viewer, dataset `SF_all/all_combined`. T09 summarizes 14 genes across the
undifferentiated day-2 members of each clone. Its target is the monocyte
fraction among monocytes and neutrophils on days 4 and 6. T29 compares
predictions from day 2 with mean day-6 expression in related cells.
The lineage barcodes link relatives across collection days.

### Mouse pancreas

T10 used dissociated cells from [Bastidas-Ponce et al. (2019)](https://doi.org/10.1242/dev.173849),
distributed in the [scVelo pancreas dataset](https://scvelo.readthedocs.io/en/stable/scvelo.datasets.pancreas.html)
by [Bergen et al. (2020)](https://doi.org/10.1038/s41587-020-0591-3).
The model saw spliced expression for 16 genes and a coexpression atlas of
3,392 other cells. The deterministic scVelo comparison used spliced and
unspliced measurements for the query cells on each page. The score compares
eight-dimensional predictions with a displacement toward a terminal-cell
neighborhood. Spliced counts contribute to both the input and this proxy.

The [cell map](https://code2bioinformatics.github.io/LLM2Bio/#gallery-t10)
shows 3,696 cells. For display, we projected the 145 vectors onto local
UMAP steps using 14 neighbors per cell, averaged nearby unit directions
with Gaussian weights and traced 14 representative curves. A separate
spatial check used one E8.5 section from [MPSTA, STDS0000245](https://db.cngb.org/stomics/datasets/STDS0000245/summary)
by [Wu et al. (2024)](https://doi.org/10.1038/s41421-024-00740-6).

### Single-cell direction controls and extensions

The [velocity study](reports/VELOCITY.md) and its [comparison table](reports/velocity-study.csv)
include human RPE1 cells from [Battich et al. (2020)](https://doi.org/10.1126/science.aax3072),
[GSE128365](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE128365).
We used separate query cells for named and anonymous panels. A curve fitted
on other cells supplied a direction at each hidden fluorescence position.

Mouse embryonic stem cells came from [Buettner et al. (2015)](https://doi.org/10.1038/nbt.3102),
[E-MTAB-2805](https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-2805),
as processed by [Lederer et al. (2024)](https://doi.org/10.1038/s41592-024-02471-8)
in [Zenodo 12517650](https://zenodo.org/records/12517650) ([CC BY 4.0]). DNA-content gates
defined the reference groups. The [score replay](pipelines/velocity/) uses
derived eight-gene directions and study-specific row IDs. The simulation
provides known instantaneous derivatives. In a separate panel of 159
[mouse pancreas](#mouse-pancreas) cells, the study compares intact counts
with a split that reserves half the molecules for scoring.

### Bento

[Mah et al. (2024)](https://doi.org/10.1186/s13059-024-03217-7) released
[MERFISH and seqFISH+ point maps, boundaries and consensus labels](https://github.com/ckmah/bento-manuscript/tree/main/data/multilabel_annotations).
T13 collapsed 403 annotation rows to 380 distinct platform, cell and gene
combinations across 30 cells. We fit the outlines and molecule coordinates to
a common display size and adjusted the dots for density. The five localization
patterns can overlap.

### Allen Mouse Brain CCFv3

**Data credit to the Allen Institute for Brain Science.** The [T18 viewer data](docs/assets/volume.js)
derive from the Allen Mouse Brain Common Coordinate Framework v3,
[2017 annotation at 100 micrometers](https://download.alleninstitute.org/informatics-archive/current-release/mouse_ccf/annotation/ccf_2017/annotation_100.nrrd)
and [structure ontology](https://api.brain-map.org/api/v2/structure_graph_download/1.json).
See [Wang et al. (2020)](https://doi.org/10.1016/j.cell.2020.04.007). We grouped
labels into a brain mask and five internal regions across 129 coronal planes.
The [atlas replay](pipelines/atlas/README.md) scores 112 hidden planes with
17 known anchors. The reported Dice score averages the five internal regions.
These derivatives are provided for noncommercial research
under the Allen Institute [Terms of Use](https://alleninstitute.org/legal/terms-of-use)
and [Citation Policy](https://alleninstitute.org/legal/citation-policy).

### Mouse brain MERFISH

[Zhang et al. (2023)](https://doi.org/10.1038/s41586-023-06808-9) and the
Allen Brain Cell Atlas released [Zhuang-ABCA-1](https://alleninstitute.github.io/abc_atlas_access/descriptions/Zhuang-ABCA-1.html)
and [Zhuang-ABCA-2](https://alleninstitute.github.io/abc_atlas_access/descriptions/Zhuang-ABCA-2.html)
under [CC BY 4.0]. We aggregated the oriented, filtered cell coordinates from
the [August 2023 release](https://allen-brain-cell-atlas.s3.us-west-2.amazonaws.com/releases/20230830/manifest.json)
into density maps. For T20 we cropped, color-mapped and shuffled the
sections, keeping their orientation fixed. The separate T18 density experiment
used known positions and held out 15 sections per mouse.

### osmFISH

[Codeluppi et al. (2018)](https://doi.org/10.1038/s41592-018-0175-z) released
[mouse somatosensory cortex counts and coordinates](https://linnarssonlab.org/osmFISH/availability/).
Of 4,839 valid records, 4,363 had distinct coordinates. Repeated positions
had identical areas and counts. T21 and T22 use 217 squares measuring 40 × 40 micrometers,
each with four distinct positions. Both show 29 guide genes and reference
summaries from 302 spatially separated cells in the same section. T21
supplies the totals for Gad2, Aldoc, Plp1 and Tbr1. T22 hides the totals
and scores detection.
The [T21 gallery](docs/assets/shares.js) shows rounded within-bin fractions
without the totals. [SpaGE](https://doi.org/10.1093/nar/gkaa740) provides
context for a different task involving an external reference.

### Purified blood

[Zheng et al. (2017)](https://doi.org/10.1038/ncomms14049) describe the
10x Genomics purified blood libraries. The four Cell Ranger 1.1.0 datasets
are [CD19+ B cells](https://www.10xgenomics.com/datasets/cd-19-plus-b-cells-1-standard-1-1-0),
[CD14+ monocytes](https://www.10xgenomics.com/datasets/cd-14-plus-monocytes-1-standard-1-1-0),
[CD4+ helper T cells](https://www.10xgenomics.com/datasets/cd-4-plus-helper-t-cells-1-standard-1-1-0)
and [CD56+ NK cells](https://www.10xgenomics.com/datasets/cd-56-plus-natural-killer-cells-1-standard-1-1-0)
([CC BY 4.0]). The [blood replay](pipelines/pbmc/README.md) links the
filtered archives. T23 uses disjoint reference and mixture cells. Each pool
contains 8 or 20 cells. Its fractions
reflect library origin. The [spatial deconvolution benchmark](https://doi.org/10.1038/s41467-023-37168-7)
informed the evaluation design.

### Blood RNA and surface proteins

10x Genomics published the 5k PBMC TotalSeq-B libraries using
[v3 chemistry](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-v-3-chemistry-3-1-standard-3-1-0)
and [Next GEM](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0)
on July 24, 2019 (Cell Ranger 3.1.0, [CC BY 4.0]). We filtered, normalized
and relabeled paired RNA and antibody measurements. The first library
supplied reference profiles. Two disjoint sets of 96 cells from the second
library supplied protein prediction (T24) and four-way matching (T25) cases.

### Open chromatin and RNA

10x Genomics released [3k unsorted PBMCs](https://www.10xgenomics.com/datasets/pbmc-from-a-healthy-donor-no-cell-sorting-3-k-1-standard-2-0-0)
on May 3, 2021 and [10k PBMCs](https://www.10xgenomics.com/datasets/10-k-human-pbm-cs-multiome-v-1-0-chromium-controller-1-standard-2-0-0)
on August 9, 2021 (Epi Multiome, Cell Ranger ARC 2.0.0, [CC BY 4.0]).
T26 groups 12 nuclei at a time for matched chromatin accessibility and RNA
measurements. The 3k library supplied the reference groups and the 10k
library supplied the 128 evaluation groups. The illustration aligns
eight genes by transcription start site.

### Blood cell responses

For T27 we pooled batch 2 of [GSE96583](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE96583)
from [Kang et al. (2018)](https://doi.org/10.1038/nbt.4042) by donor, cell
type and condition. Comparisons pair groups of cells within each donor.

### Expression signature matching

T28 uses the [Open Problems 2023](https://openproblems.bio/events/2023-08_neurips/)
training table documented by [Szałata et al. (2024)](https://doi.org/10.52202/079017-0650)
([CC BY 4.0]). We split the 140 records into 60 reference and 80 evaluation
cases, chose eight features using the reference subset and anonymized the
columns. The values are rounded negative log₁₀ p-values with the sign of
the corresponding log fold change.

### Spatial proteins in human tonsil

10x Genomics released the Visium CytAssist FFPE tonsil
[reference section](https://www.10xgenomics.com/datasets/gene-protein-expression-library-of-human-tonsil-cytassist-ffpe-2-standard)
on May 15, 2023 and the [section with additional antibodies](https://www.10xgenomics.com/datasets/visium-cytassist-gene-and-protein-expression-library-of-human-tonsil-with-add-on-antibodies-h-e-6-5-mm-ffpe-2-standard)
on August 24, 2023 (Space Ranger 2.1.0, [CC BY 4.0]). We cropped the latter
H&E image, divided it into regions and rearranged the panels. Each of the
96 T30 blocks pools measurements from 36 spots. T36 uses the same two
sections for [protein orientation](#protein-orientation).

### Cell division forecasting

Gachloo, Biswas, Lu, Greene, Hargett, Simancik, Birtwistle and Iuricich
released [LFCT (2026)](https://doi.org/10.5281/zenodo.20186357) under
[CC BY 4.0]. We parsed the curated [U87 tracking annotations](https://davislab.github.io/LFCT-dataset/u87.html)
from four 20× fields, quantized positions, computed motion features and
paired tracks within a field and time. Nine observations spanning two hours
preceded each query. We anonymized and reordered the pairs. A recorded branch
within the next hour defined the target. The 60 T31 pairs
include 48 distinct positive lineages. We aligned and cropped the phase-contrast
and nuclear fluorescence images from the same release at 120, 60 and 15 minutes
before the cutoff. The motion summaries extend to the cutoff. The gallery
combines channels in color and crops two tracks.

### Cell cycle in microscopy

Louis-Alexandre Leger, Maxine Leonardi, Andrea Salati, Felix Naef and
Martin Weigert released [time-lapse microscopy of cycling RPE1 cells](https://doi.org/10.5281/zenodo.14774038)
in 2025 ([CC BY 4.0]). For T32 we centered 25 frames on the target nucleus,
standardized brightfield and nuclear H2B fluorescence frame by frame and
combined grayscale views with radial summaries. For the gallery, we cropped,
resized and rearranged frames and applied a color scale to H2B. See [Leger et al. (2026)](https://proceedings.mlr.press/v301/leger26a.html).

### Paired RNA records

[Chen et al. (2022)](https://doi.org/10.1038/s41586-022-05046-9) released
[GSE141064](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE141064)
and [Live-seq metadata](https://github.com/DeplanckeLab/Live-seq/blob/6633d4d468f56031ea197474e09921088d878512/data/meta.final.csv).
T33 orders two records per complete pair ID in batch `9_4`. The public tables
give nine such IDs. The paper reports eight barcode-confirmed pairs, without
a unique mapping to the nine IDs used here.

### Regional RNA change

The [Spateo viewer release](https://github.com/aristoteleo/spateo-viewer/tree/4b9552b7f1e67df5532104ab538a2a6a553ff83c/stviewer/assets/dataset)
contains the fly embryo volumes `E7_8h_cellbin_v3.h5ad` and
`E8_9h_cellbin_v3.h5ad`. See [Wang et al. (2022)](https://doi.org/10.1016/j.devcel.2022.04.006)
for the embryo atlas and [Qiu et al. (2024)](https://doi.org/10.1016/j.cell.2024.10.011)
for Spateo. T34 divides each of nine tissues into four radial bands.
The reference compares regional expression across different embryos.
The gallery crops the early spliced and unspliced *lola* maps. The comparison
uses a regional unspliced RNA residual. The scVelo analysis uses a separate fit.

### PIC-seq sorting events

[Giladi et al. (2020)](https://doi.org/10.1038/s41587-020-0442-2) deposited
mouse lymph node measurements and gate labels in [GSE135382](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE135382).
T35 evaluates the sorting gate assigned to each event. We equalized depth, retained 12 markers and
showed labeled means from replicate 1. The illustration plots counts from
12 events. We ran [Scrublet](https://doi.org/10.1016/j.cels.2018.11.005) 0.2.3 on 1,433
unlabeled wells. The labels alone establish neither physical contact nor signaling.

### Protein orientation

The 10x Genomics [human tonsil sections](#spatial-proteins-in-human-tonsil)
supplied paired RNA, H&E and antibody measurements under [CC BY 4.0].
For T36 we extracted eight-spot strips, registered crops to a shared orientation
and rendered gene maps with zoomed fields. The [paired chord diagrams](https://code2bioinformatics.github.io/LLM2Bio/#gallery-t36)
compare predicted and observed protein orientation. For display, we grouped
256 inner strips by the strongest of six RNA profiles. We standardized
log1p counts per million within each gene across strips, then averaged
the standardized values within each marker set. The sets use CD3D/CD4/TRAC,
MS4A1/CD79A, CD68/CD163, CD14, CXCL13 and KRT5. CD274 and PDCD1 were
excluded from grouping. The sectors describe tissue profiles, which can
mix several cell types. For each of 72 cross-profile boundaries, the
larger of the two opposing PD-L1 × PD-1 products defines the observed
direction. Ribbon color identifies the PD-L1 side, the tip marks the PD-1
side and width counts boundaries. The full evaluation also includes 56
within-profile boundaries. The endpoint measures the orientation of protein
co-abundance across a boundary. Functional signaling would require a separate
assay. The control uses
[Seurat anchor transfer](https://doi.org/10.1016/j.cell.2019.05.031).

### Reporter forecasting

Muriel M. Heldring released [Single cell FUCCI tracking data](https://doi.org/10.5281/zenodo.8143826)
in 2023 under [CC BY 4.0]. Recording 230 supplied the four reference examples
for T37. Recording 233 supplied the 32 complete MCF7 tracks. The separate
[code and plate layouts](https://doi.org/10.5281/zenodo.8143692) document the
reporter channels and acquisitions. See [Heldring et al. (2024)](https://doi.org/10.1016/j.heliyon.2024.e38406).
We multiplied the nuclear Cdt1 and Geminin means by 10,000 without per-cell
rescaling. The gallery plots four hourly observations on a log scale.

### Spatial ion gradients

Andrew Causer released the [SpaMTP mouse brain dataset](https://doi.org/10.5281/zenodo.17246900)
in 2025 under [CC BY 4.0]. The registered Visium and MALDI measurements
support [T38](docs/inputs/t38/), the ion-gradient study in the last row of
[Table E68](https://code2bioinformatics.github.io/LLM2Bio/manuscript.pdf?v=19fde702ee6a#page=146).
See [Vicari et al.](https://doi.org/10.1038/s41587-023-01937-y)
for the paired assays and [Causer et al.](https://doi.org/10.1038/s41592-026-03140-8)
for SpaMTP. We computed RNA differences between neighboring blocks and
withheld the changes in three ion signals. Their molecular identities remain
unconfirmed. The gallery shows signed, asinh-scaled RNA changes for the
first 12 pairs. The model received a numerical table with 73 reference
examples. We adapted [Tangram](https://doi.org/10.1038/s41592-021-01264-7)
to transfer measured ion levels between blocks.

## Five models on three text-only tasks

This [separate comparison](https://code2bioinformatics.github.io/LLM2Bio/#five-models)
used two fixed text prompts, each repeated ten times per model. The five models
came from a pilot evaluation. GPT-6.3 Astra used high reasoning effort.
The authors supplied the other four sets of replies. Their reasoning settings
were not recorded. The repeats measure consistency on the same examples.

* [Xin et al., GSE81608](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE81608) supplied eight islet cells from seven donors. The prompt listed the four highest-ranked genes per cell.
* [Chu et al., GSE75748](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE75748) supplied 758 cells pooled into six expression profiles. We scored all 15 time pairs and the complete order in each run.
* [Maynard et al.](https://doi.org/10.1038/s41593-020-00787-0) supplied four [cortical sections](#human-cortical-sections) from one donor. Each section contributed two regions of 19 spots each. The models saw six pooled expression values per region. The tissue maps were added for display.

[Figure](docs/assets/five-models/figure.png) · [Model scores](docs/assets/five-models/scores.csv) · [LobeHub icons](https://github.com/lobehub/lobe-icons) under the [MIT license](docs/assets/five-models/LICENSE.txt). Both GPT models use the OpenAI mark.

## Four approaches to cortical layer assignment

The [method diagram](docs/assets/LLM2Bio-method.png) uses one question to
illustrate four ways to make a prediction. Related examples include spatial
clustering in [BayesSpace](https://doi.org/10.1038/s41587-021-00935-2),
learning cell representations in [scGPT](https://doi.org/10.1038/s41592-024-02201-0)
and agent-led analysis in [CellVoyager](https://doi.org/10.1038/s41592-026-03029-6).
These three systems illustrate related workflows. The T14 experiments compared
inputs with and without maps and evaluated a local logistic classifier.

The [interactive example](https://code2bioinformatics.github.io/LLM2Bio/#method)
shows 14 spots from [human cortical section 151509](#human-cortical-sections).
The colored map combines expression channels. Each selected spot shows the
recorded map-assisted prediction and its held-out annotation. We evaluated
the effect of adding the maps across all 192 spots in eight sections.

## Figures, fonts and software

The [gallery](https://code2bioinformatics.github.io/LLM2Bio/#gallery) and
[task poster](docs/assets/LLM2Bio-38-tasks.png) combine illustrations,
study measurements and predictions. The input folders show what the model
received in each example. The dataset notes above describe the source
images, cropping, color changes, annotations and other transformations.

The site uses [Instrument Serif](docs/assets/fonts/instrumentserif-license.txt)
and [Manrope](docs/assets/fonts/manrope-license.txt) under the SIL Open Font
License 1.1. Retain the accompanying copyright and license notices when
redistributing these fonts or the [LobeHub icons](docs/assets/five-models/LICENSE.txt)
under their respective terms. The [software metadata](pyproject.toml) lists
the Python dependencies. Code, notebooks and software cited here retain
their own licenses.

## Reuse

Cite the original studies and providers of the data, images and methods
you use. Cite the [LLM2Bio preprint](https://doi.org/10.13140/RG.2.2.24864.42240)
for the task designs and measurements. Follow each provider’s terms,
preserve attribution and identify any changes you make. Each [CC BY 4.0]
label applies to the specific release identified above. The
[Allen CCFv3 derivatives](#allen-mouse-brain-ccfv3) have separate conditions.

[CC BY 4.0]: https://creativecommons.org/licenses/by/4.0/
