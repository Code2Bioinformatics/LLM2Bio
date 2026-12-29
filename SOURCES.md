# Data sources and attribution

LLM2Bio scored the model and its comparison on the same cases for each of
the [23 archived results](src/llm2bio/data/results.json). **All comparison
scores were calculated locally.** The cited studies supplied data, annotations
or methodological context. The [portable recipes](benchmarks/README.md)
use synthetic examples and sometimes implement simpler controls.

## Which comparison was run?

Supervised controls learned from labeled examples. T08 and T14 compare two
inputs to the same type of reader. Tasks that share donors, sections or cells
cannot serve as independent replications.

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
The independent sections contain no tracking labels. LLM2Bio did not
run stVCR or use its fitted trajectories.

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
The input and the terminal-neighborhood proxy share spliced counts. The
follow-up changed scaling, visible fields and instructions. A separate
spatial check used one E8.5 section from [MPSTA, STDS0000245](https://db.cngb.org/stomics/datasets/STDS0000245/summary)
by [Wu et al. (2024)](https://doi.org/10.1038/s41421-024-00740-6).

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

## Reuse

Cite the original studies and data providers for the resources you use, and
cite [LLM2Bio](CITATION.cff) for the task designs and measurements. Follow
the terms of each linked dataset and credit any transformations. The project
does not relicense third-party data. The [CC BY 4.0] labels above apply to
the specific linked releases.

[CC BY 4.0]: https://creativecommons.org/licenses/by/4.0/
