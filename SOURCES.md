# Data sources and attribution

LLM2Bio scored the model and its comparison on the same cases for each of
the [38 selected results](docs/results-38.csv). **All comparison
scores were calculated locally.** The cited studies supplied data, annotations
or methodological context. The [portable recipes](benchmarks/README.md)
use synthetic examples and sometimes implement simpler controls.

## Current study inputs

The [input index](docs/inputs/) links one example per task. Open an entry to see
its transformations, reference data and related method paper. The [input table](docs/task-tokenization.csv)
identifies which methods we ran locally, adapted or cited for context. The
[current catalog](src/llm2bio/data/selected.json) records the input and comparison
selected for each of the 38 tasks. The historical examples
preserve the study images and measured values with reusable English instructions.

## Archived comparisons from the first edition

For the current evaluation, see the [38 task inputs](docs/inputs/) and [score pairs](docs/results-38.csv).
The table below preserves the [original 23 comparisons](reports/RESULTS.md).
The [33-task handbook](docs/LLM2Bio-33-Task-Handbook.pdf) added ten tasks and selected
three different controls. T08 uses ridge regression on histology and RNA with
each patient held out. T10 uses deterministic scVelo on the displayed data.
T14 uses logistic classification on local features. The [full comparison
list](docs/comparisons.csv) also includes changes to the reader inputs.

In the first edition, supervised controls learned from labeled examples. T08 and T14
compared two inputs to the same type of reader. Some tasks share donors, sections
or cells, making their measurements statistically dependent.

| Task | Data and evaluation set | Comparison run by LLM2Bio |
| --- | --- | --- |
| [T01](benchmarks/t01/) | [ARTISTA](#artista), three shuffles of five sections | Sort by total cell count to check for confounding |
| [T02](benchmarks/t02/) | [Cuomo](#differentiation), 384 cells from 32 validation donors | First principal component of highly variable genes |
| [T03](benchmarks/t03/) | [DLPFC](#human-cortical-sections), six real section pairs | Grid search for a similarity transform |
| [T04](benchmarks/t04/) | [DLPFC](#human-cortical-sections), eight sections | Spatially constrained Ward clustering of smoothed expression, added in follow-up |
| [T05](benchmarks/t05/) | [Breast Visium](#breast-visium), 96 windows | Ridge retrieval trained on the other five patients |
| [T06](benchmarks/t06/) | [Human islets](#human-islets), 96 cells | Nearest class centroid trained with the test donor held out |
| [T07](benchmarks/t07/) | [FUCCI](#fucci), 96 cells from six donors | Circular ridge regression with one donor held out at a time |
| [T08](benchmarks/t08/) | [Breast Visium](#breast-visium), 74 centers in four patients | Expression alone versus expression with histology |
| [T09](benchmarks/t09/) | [LARRY](#larry), 96 clones | Ridge regression trained on 203 other clones |
| [T10](benchmarks/t10/) | [Mouse pancreas](#mouse-pancreas), 145 pre-endocrine cells | Scaled residuals from a linear fit through the origin |
| [T11](benchmarks/t11/) | [DLPFC](#human-cortical-sections), 64 matched gene pairs | Moran's I on a six-neighbor graph |
| [T12](benchmarks/t12/) | [Cuomo](#differentiation), second panel of 96 genes | Rank by cell-level time effect (eta squared) in discovery donors |
| [T13](benchmarks/t13/) | [Bento](#bento), 380 cell-gene pairs | Unweighted logistic regression on geometry with whole cells held out |
| [T14](benchmarks/t14/) | [DLPFC](#human-cortical-sections), 192 spots across eight sections | Identical table with and without the section map |
| [T15](benchmarks/t15/) | [DLPFC](#human-cortical-sections), two sets of four sections | Grid-based matching of disjoint pairs |
| [T16](benchmarks/t16/) | [DLPFC](#human-cortical-sections), 16 synthetic comparisons | Select the smoother partition, correct in half the cases by design |
| [T17](benchmarks/t17/) | [Breast Visium](#breast-visium), the 96 T05 windows | Extra Trees regression holding out each patient, added in follow-up |
| [T18](benchmarks/t18/) | [Allen CCFv3](#allen-mouse-brain-ccfv3), 112 hidden planes | Signed-distance interpolation with an empty-region value of -6 voxels |
| [T19](benchmarks/t19/) | [ARTISTA](#artista), three hidden days and four channels | Average the day 2 and day 20 maps |
| [T20](benchmarks/t20/) | [Mouse MERFISH](#mouse-brain-merfish), 147 and 66 sections | Nearest-neighbor path on normalized densities, added in follow-up |
| [T21](benchmarks/t21/) | [osmFISH](#osmfish), 217 four-location bins (T21C) | Ridge regression holding out spatial bands |
| [T22](benchmarks/t22/) | [osmFISH](#osmfish), the same 868 locations | Logistic regression holding out spatial bands |
| [T23](benchmarks/t23/) | [Purified blood](#purified-blood), 120 synthetic mixtures | Poisson fit with the known pool size, added in follow-up |

## Five models on three text-only tasks

This [separate comparison](https://code2bioinformatics.github.io/LLM2Bio/#five-models)
used two fixed text prompts, each repeated ten times per model. The five models
were selected after pilot testing. GPT-6.3 Astra used high reasoning effort.
The authors supplied the other four sets of replies. Their reasoning settings
were not recorded. The repeats measure consistency on the same examples.

* [Xin et al., GSE81608](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE81608) supplied eight islet cells from seven donors. The prompt listed the four highest-ranked genes per cell.
* [Chu et al., GSE75748](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE75748) supplied 758 cells pooled into six expression profiles. We scored all 15 time pairs and the complete order in each run.
* [Maynard et al.](https://doi.org/10.1038/s41593-020-00787-0) supplied four [cortical sections](#human-cortical-sections) from one donor. Each section contributed two regions of 19 spots each. The models saw six pooled expression values per region. The tissue maps were added for display.

[Figure](docs/assets/five-models/figure.png) · [Model scores](docs/assets/five-models/scores.csv) · [LobeHub icons](https://github.com/lobehub/lobe-icons) under the [MIT license](docs/assets/five-models/LICENSE.txt). Both GPT models use the OpenAI mark.

## Datasets and transformations

### ARTISTA

[Wei et al. (2022)](https://doi.org/10.1126/science.abp9444) released axolotl
telencephalon measurements in [ARTISTA, STDS0000056](https://db.cngb.org/stomics/datasets/STDS0000056).
T01, T19 and the T21A grid experiment share five sections from
[Regeneration.h5ad](https://db.cngb.org/stomics/artista/download/), one each
at 2, 5, 10, 15 and 20 days after injury. Selection and spatial filtering followed
the [Figure 3 notebook](https://github.com/QiangweiPeng/stVCR/blob/26aa79a63eba7a5e21726b1eb95bf6bb61cfe699/tutorial/03_ARTISTA_dynamics.ipynb)
from [Peng et al. (2026)](https://doi.org/10.1038/s41592-026-03010-3), retaining
46,189 cells. The scored T19 replay uses aggregate maps. The separate
[five-section film](pipelines/dynamics/fields/) uses quantized display
coordinates, grouped labels and neighborhood colors from those cells.
The two [moving windows](pipelines/dynamics/paths/) use 936 of these
locations. Each window retains its original section row indices.
Each day represents a different section. The stVCR notebook defines the sampling
and filtering steps. LLM2Bio supplied the motion estimates and local connections.

### Differentiation

[Cuomo et al. (2020)](https://doi.org/10.1038/s41467-020-14457-z) provided
[iPSC counts and metadata](https://zenodo.org/records/3625024) under [CC BY 4.0].
T02 and T12 used a balanced subset of 64 donors measured over four days.
Discovery and validation had 32 donors each, with no shared differentiation
experiments. T02 smoothed expression using other unlabeled validation cells.
The follow-up T12 gene panel reused the donors.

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
[Van der Leij and Swarbrick (2026)](https://doi.org/10.5281/zenodo.18917100)
provided pathology annotations under [CC BY 4.0]. Six tumor sections had both
tertiary lymphoid structures and ordinary lymphoid aggregates. This selection
also shaped T05, T17 and the T21B paired-spot experiment. T08 reports the
four-patient extension. The project used no controlled-access sequencing reads.

### Human islets

[Xin et al. (2016)](https://doi.org/10.1016/j.cmet.2016.08.018) deposited
[GSE81608](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE81608).
T06 sampled from the archived 1,600-column RPKM matrix and its expression-derived
annotations. The paper describes 1,492 cells. The evaluation balanced four
islet types and masked their signature hormone genes.

### FUCCI

[Hsiao et al. (2020)](https://doi.org/10.1101/gr.247759.118) paired RNA
measurements with fluorescence in [GSE121265](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE121265).
The 888-cell cohort supplied both the five core genes and the phase reference.
T07 used 16 evaluation cells per donor and measured circular error in turns.

### LARRY

[Weinreb et al. (2020)](https://doi.org/10.1126/science.aaw3381) released
[mouse hematopoietic clone assignments and metadata](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4185642).
T09 used 14 normalized gene values from the authors'
[SPRING viewer](https://kleintools.hms.harvard.edu/tools/springViewer_1_6_dev.html?cgi-bin/client_datasets/SF_all/all_combined).
The target was the monocyte fraction among monocytes and neutrophils observed
on days 4 and 6 in the same clone.

### Mouse pancreas

T10 used dissociated cells from [Bastidas-Ponce et al. (2019)](https://doi.org/10.1242/dev.173849),
distributed in the [scVelo pancreas dataset](https://scvelo.readthedocs.io/en/stable/scvelo.datasets.pancreas.html)
by [Bergen et al. (2020)](https://doi.org/10.1038/s41587-020-0591-3).
The [cell map](https://code2bioinformatics.github.io/LLM2Bio/#gallery-t10) shows
3,696 cells. We projected the 145 selected eight-gene predictions onto local
UMAP steps using 14 neighbors per cell, averaged nearby unit directions
with Gaussian weights and traced 14 representative curves for display.
The score uses the original eight-dimensional vectors. The input and the
terminal-neighborhood proxy share spliced counts. The
follow-up changed scaling, visible fields and instructions. A separate
spatial check used one E8.5 section from [MPSTA, STDS0000245](https://db.cngb.org/stomics/datasets/STDS0000245/summary)
by [Wu et al. (2024)](https://doi.org/10.1038/s41421-024-00740-6).

### Single-cell direction follow-ups

The [T10 report](docs/LLM2Bio-Single-Cell-Velocity.pdf) includes human RPE1
cells from [Battich et al. (2020)](https://doi.org/10.1126/science.aax3072),
[GSE128365](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE128365).
We used separate query cells for named and anonymous panels. A curve fitted
on other cells supplied a direction at each hidden fluorescence position.

Mouse embryonic stem cells came from [Buettner et al. (2015)](https://doi.org/10.1038/nbt.3102),
[E-MTAB-2805](https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-2805),
as processed by [Lederer et al. (2024)](https://doi.org/10.1038/s41592-024-02471-8)
in [Zenodo 12517650](https://zenodo.org/records/12517650). DNA-content gates
defined the reference groups. The [score replay](pipelines/velocity/) uses
derived eight-gene directions and study-specific row IDs. The simulation
includes known instantaneous derivatives.

### Bento

[Mah et al. (2024)](https://doi.org/10.1186/s13059-024-03217-7) released
[MERFISH and seqFISH+ point maps, boundaries and consensus labels](https://github.com/ckmah/bento-manuscript/tree/main/data/multilabel_annotations).
T13 collapsed 403 annotation rows to 380 distinct platform, cell and gene
combinations across 30 cells. The five localization patterns can overlap.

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
into density maps. T20 hid section order. The separate T18 density experiment
used known positions and held out 15 sections per mouse.

### osmFISH

[Codeluppi et al. (2018)](https://doi.org/10.1038/s41592-018-0175-z) released
[mouse somatosensory cortex counts and coordinates](https://linnarssonlab.org/osmFISH/availability/).
Of 4,839 valid records, 4,363 had distinct coordinates. Repeated positions
had identical areas and counts. T21C and T22 used the 217 grid squares that
each measured 40 by 40 micrometers and contained four distinct positions. T21C supplied the
totals for Gad2, Aldoc, Plp1 and Tbr1. T22 hid them and scored detection.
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
filtered archives. Reference cells, T06B classification cells and T23 mixture
cells were disjoint. Each synthetic pool contains 8 or 20 cells. Its fractions
reflect library origin. The [spatial deconvolution benchmark](https://doi.org/10.1038/s41467-023-37168-7)
informed the evaluation design.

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

## Follow-up tasks

The [38-task index](docs/task-index.csv) links each task to its results and input.
The [gallery](https://code2bioinformatics.github.io/LLM2Bio/#gallery) illustrates
all 38 tasks, including 15 follow-ups. T31 shows two cell tracks in microscopy
images. We drew the quantitative figures from study measurements and predictions.

### T24 and T25 · Blood RNA and surface proteins

10x Genomics published the 5k PBMC TotalSeq-B libraries using
[v3 chemistry](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-v-3-chemistry-3-1-standard-3-1-0)
and [Next GEM](https://www.10xgenomics.com/datasets/5-k-peripheral-blood-mononuclear-cells-pbm-cs-from-a-healthy-donor-with-cell-surface-proteins-next-gem-3-1-standard-3-1-0)
on July 24, 2019 (Cell Ranger 3.1.0, [CC BY 4.0]). We filtered, normalized
and relabeled paired RNA and antibody measurements. The first library
supplied reference profiles. Two disjoint sets of 96 cells from the second
library supplied protein prediction and four-way matching cases.

### T26 · Open chromatin and RNA

10x Genomics released [3k unsorted PBMCs](https://www.10xgenomics.com/datasets/pbmc-from-a-healthy-donor-no-cell-sorting-3-k-1-standard-2-0-0)
on May 3, 2021 and [10k PBMCs](https://www.10xgenomics.com/datasets/10-k-human-pbm-cs-multiome-v-1-0-chromium-controller-1-standard-2-0-0)
on August 9, 2021 (Epi Multiome, Cell Ranger ARC 2.0.0, [CC BY 4.0]).
We aggregated matched chromatin accessibility and RNA measurements in groups
of 12 nuclei. The illustration aligns eight genes by transcription start site.

### T27 and T28 · Expression changes across cell types

For T27 we pooled batch 2 of [GSE96583](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE96583)
from [Kang et al. (2018)](https://doi.org/10.1038/nbt.4042) by donor, cell
type and condition. Comparisons pair groups of cells within each donor.

T28 uses the [Open Problems 2023](https://openproblems.bio/events/2023-08_neurips/)
training table documented by [Szałata et al. (2024)](https://doi.org/10.52202/079017-0650)
([CC BY 4.0]). We selected eight columns of signed scores, anonymized,
rounded and reordered them, then split the 140 records into 60 reference
and 80 evaluation cases.

### T29 · Clonal expression

The [LARRY](#larry) clone IDs and SPRING display values from Weinreb et al.
link early cells to later relatives. We summarized day 6 gene expression
within each clone. The plot compares estimates from day 2 with the observed
mean for each of 96 clones.

### T30 · Spatial proteins in human tonsil

10x Genomics released the Visium CytAssist FFPE tonsil
[reference section](https://www.10xgenomics.com/datasets/gene-protein-expression-library-of-human-tonsil-cytassist-ffpe-2-standard)
on May 15, 2023 and the [section with additional antibodies](https://www.10xgenomics.com/datasets/visium-cytassist-gene-and-protein-expression-library-of-human-tonsil-with-add-on-antibodies-h-e-6-5-mm-ffpe-2-standard)
on August 24, 2023 (Space Ranger 2.1.0, [CC BY 4.0]). We cropped the latter
H&E image, divided it into regions and rearranged the panels. Each of the
96 blocks pools measurements from 36 spots.

### T31 · Cell division forecasting

Gachloo, Biswas, Lu, Greene, Hargett, Simancik, Birtwistle and Iuricich
released [LFCT (2026)](https://doi.org/10.5281/zenodo.20186357) under
[CC BY 4.0]. We parsed the curated [U87 tracking annotations](https://davislab.github.io/LFCT-dataset/u87.html)
from four 20× fields, quantized positions, computed motion features and
paired tracks within a field and time. Nine observations spanning two hours
preceded each query. We anonymized and reordered the pairs. A recorded branch
within the next hour defined the target. The [60 paired outcomes](src/llm2bio/data/evidence/handbook-t31.json)
include 48 distinct positive lineages. A logistic classifier trained on the
other three fields supplied a prediction for each held-out field. The selected
input adds phase-contrast and nuclear fluorescence images from the same
LFCT U87 release. The gallery combines channels in color and crops two tracks.

### T32 · Cell cycle in microscopy

Louis-Alexandre Leger, Maxine Leonardi, Andrea Salati, Felix Naef and
Martin Weigert released [time-lapse microscopy of cycling RPE1 cells](https://doi.org/10.5281/zenodo.14774038)
in 2025 ([CC BY 4.0]). We cropped and resized three frames per track,
rearranged the fields and applied a color scale to H2B for the illustration.
The model received grayscale views. See [Leger et al. (2026)](https://proceedings.mlr.press/v301/leger26a.html).

### T33 · Paired RNA records

[Chen et al. (2022)](https://doi.org/10.1038/s41586-022-05046-9) released
[GSE141064](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE141064)
and [Live-seq metadata](https://github.com/DeplanckeLab/Live-seq/blob/6633d4d468f56031ea197474e09921088d878512/data/meta.final.csv).
We ordered two records per complete pair ID in batch 9_4. The public tables
give nine such IDs. The paper reports eight barcode-confirmed pairs, without
a unique mapping to the nine IDs used here.

### T34 · Regional RNA change

The [Spateo viewer release](https://github.com/aristoteleo/spateo-viewer/tree/4b9552b7f1e67df5532104ab538a2a6a553ff83c/stviewer/assets/dataset)
contains two fly embryo volumes at 7–8 and 8–9 hours. We grouped each tissue
by relative radius and mapped spliced and unspliced RNA. The gallery crops
the two early lola maps. The primary control is a regional U/S residual.
[scVelo](https://doi.org/10.1038/s41587-020-0591-3) fits use separate settings.

### T35 · PIC-seq sorting events

[GSE135382](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE135382) supplies
the mouse lymph node gate labels. We equalized depth, retained 12 markers and
showed labeled means from replicate 1. The illustration plots counts from
12 events. The control used [Scrublet](https://doi.org/10.1016/j.cels.2018.11.005).

### T36 · Antibody orientation

The 10x Genomics [human tonsil sections](#t30--spatial-proteins-in-human-tonsil)
supplied paired RNA, H&E and antibody measurements under [CC BY 4.0].
We extracted eight-spot strips, registered the crops to a shared orientation,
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

### T37 · Reporter forecasting

The [MCF7 recording](https://doi.org/10.5281/zenodo.8143826) supplies complete
tracks for acquisition 233. The [development recording](https://doi.org/10.5281/zenodo.8143692)
supplies separate examples. The illustration displays the four pre-forecast
levels on a log scale. The table retains both reporters on their measured scale
multiplied by 10,000. The primary comparison extrapolates a linear trend.

### T38 in the gallery · Spatial ion gradients (study T39)

[Causer, paired mouse brain Visium and MALDI](https://doi.org/10.5281/zenodo.17246900)
supplied registered measurements for the RNA and mass-spectrometry contrasts.
We computed neighboring block differences. The illustration shows signed,
asinh-scaled RNA changes in the first 12 pairs. The model used a numerical
table. [Tangram](https://doi.org/10.1038/s41592-021-01264-7) provided the transfer comparison.

## Reuse

Cite the original studies and data providers for the resources you use, and
cite the [LLM2Bio preprint](https://doi.org/10.13140/RG.2.2.24864.42240) for the task designs and measurements. Follow
the terms of each linked dataset and credit any transformations. Third-party
data retain their original licenses. The [CC BY 4.0] labels above apply to
the specific linked releases.

[CC BY 4.0]: https://creativecommons.org/licenses/by/4.0/
