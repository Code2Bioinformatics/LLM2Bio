<p align="center">
  <a href="https://code2bioinformatics.github.io/LLM2Bio/">
    <img src="docs/assets/cover.png" width="100%" alt="LLM2Bio. How far can a generalist model go in spatiotemporal transcriptomics? Five axolotl brain sections span 18 days of regeneration.">
  </a>
</p>

<p align="center">
  <a href="https://code2bioinformatics.github.io/LLM2Bio/"><img src="docs/assets/icons/site.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Project page</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/#gallery"><img src="docs/assets/icons/gallery.svg" width="17" height="17" alt="" align="absmiddle"> <strong>33 tasks</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/manuscript.pdf"><img src="docs/assets/icons/paper.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Paper · 71 pages</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-33-Task-Handbook.pdf"><img src="docs/assets/icons/book.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Report · 54 pages</strong></a>
  <br>
  <a href="reports/HANDBOOK.md"><img src="docs/assets/icons/results.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Results</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Single-Cell-Velocity.pdf"><img src="docs/assets/icons/velocity.svg" width="17" height="17" alt="" align="absmiddle"> <strong>RNA velocity</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="benchmarks/README.md"><img src="docs/assets/icons/code.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Task recipes</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="SOURCES.md"><img src="docs/assets/icons/source.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Data sources</strong></a>
</p>

<p align="center">
  Yinbo Liu<sup>1</sup> &nbsp; Handi Gao<sup>2,3</sup> &nbsp; Shun Chen<sup>4</sup> &nbsp; Xiaodi Yan<sup>5</sup> &nbsp; Peiting Shi<sup>6</sup><br>
  Ningfeng Que<sup>6</sup> &nbsp; Kun Qian<sup>7</sup> &nbsp; Shigui Li<sup>8</sup> &nbsp; Hong Wang<sup>9</sup>
</p>

<details>
<summary><strong>Author affiliations</strong></summary>

| No. | School or department | University or institution |
|---:|:---|:---|
| 1 | School of Computer Science | Wuhan University |
| 2 | School of Mathematics and Statistics | Wuhan University |
| 3 | School of Materials Science and Engineering | Shanghai Jiao Tong University |
| 4 | School of Artificial Intelligence | Wuhan University |
| 5 | Institute of Zoology, Chinese Academy of Sciences | University of Chinese Academy of Sciences |
| 6 | College of Future Technology | Peking University |
| 7 | School of Mathematical Sciences | Peking University |
| 8 | School of Mathematics | South China University of Technology |
| 9 | School of Biomedical Engineering | Nanjing University |

</details>

# LLM2Bio

How far can a generalist model go in spatiotemporal transcriptomics? **LLM2Bio** investigates this question across [33 tasks in spatial and single-cell biology](docs/task-index.csv). A multimodal language model reads prepared images and tables to reconstruct tissue maps over time, match RNA to proteins and fill in missing anatomy.

The [54-page handbook](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-33-Task-Handbook.pdf) gives each task a page with its inputs, evaluation target, baseline and scores. The [33 primary comparisons](reports/HANDBOOK.md) and [212 supplementary comparisons](docs/comparisons.csv) include ties, negative results and tests of different inputs. The [RNA velocity report](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Single-Cell-Velocity.pdf) expands T10 with [87 paired comparisons](docs/velocity.csv).

The [71-page discussion manuscript](https://code2bioinformatics.github.io/LLM2Bio/manuscript.pdf) and [research brief](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-brief.pdf) cover the [original 23 benchmarks](reports/RESULTS.md). The handbook retains their model scores, changes the selected comparison in T08, T10 and T14, and adds ten scored tasks.

In one experiment, we asked for the cortical layer of the same 192 spots twice. Adding a whole-section map to the table corrected **35** labels and introduced **8** errors. In another, a simple average of two time points reconstructed the intervening tissue maps about as well as the model did. The input and the comparison both matter.

[Rotate the mouse brain](https://code2bioinformatics.github.io/LLM2Bio/#volume) · [Watch tissue dynamics](https://code2bioinformatics.github.io/LLM2Bio/#motion) · [Inspect the 217 spatial bins](https://code2bioinformatics.github.io/LLM2Bio/#resolution)

[Explore five paper figures](https://code2bioinformatics.github.io/LLM2Bio/#figures) at full resolution, or [follow three experiments](https://code2bioinformatics.github.io/LLM2Bio/#workflow) from the maps and tables the model saw to the measurements used for scoring.

<sub>Cover and motion study derived from [ARTISTA](SOURCES.md#artista), [Wei et al., Science](https://doi.org/10.1126/science.abp9444). Each sampling day uses a different section.</sub>

## Who makes the prediction?

<a href="https://code2bioinformatics.github.io/LLM2Bio/#method"><img src="docs/assets/LLM2Bio-method.png" width="100%" alt="Four approaches to assigning a cortical layer. A traditional classifier uses features, a biological foundation model encodes expression, a bioinformatics agent runs tools and LLM2Bio gives a direct answer from the supplied maps and table."></a>

In T14, code prepared the maps and spot table and scored the answers. The generalist model could process those inputs directly, with no task-specific fine-tuning, web searches, source dataset access or specialist bioinformatics software. The first three workflows illustrate common approaches. The paper compares the same model with and without maps. The handbook also compares it with a local logistic classifier.

[Inspect 14 spots in human cortex](https://code2bioinformatics.github.io/LLM2Bio/#method) · [Download the 4K diagram](https://code2bioinformatics.github.io/LLM2Bio/assets/LLM2Bio-method.png) · [Read the method references](SOURCES.md#four-approaches-to-cortical-layer-assignment)

## A cell-level view of brain regeneration

The tissue map and enlarged view share one timeline. Watch a new path separate from its moving parent in the [medial wall](https://code2bioinformatics.github.io/LLM2Bio/#motion) or [outer rim](https://code2bioinformatics.github.io/LLM2Bio/#rim). In these two windows, the multimodal model supplied the individual connections, parent choices and split times. Select a dot to inspect its path.

Zoom out to the [whole section](https://code2bioinformatics.github.io/LLM2Bio/#whole) for **46,189 measured locations** across five sampling days. Outside the two windows, the renderer connects nearby points using model-supplied motion fields at 0.1-day intervals. Branches illustrate a continuity assumption. The separate tissue sections cannot establish lineage.

| View | Films | Reproducible inputs |
| --- | --- | --- |
| Two moving windows | [1080p](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-paths.mp4) · [4K](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-paths-4k.mp4) | [Paths and parent choices](pipelines/dynamics/paths/) |
| Whole section | [1080p](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight.mp4) · [4K](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight-4k.mp4) · [GIF](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight.gif) | [Motion fields and rendering rules](pipelines/dynamics/fields/) |

The separate T19 test hides three of these sections. Its score measures how well the reader reconstructed their spatial distributions from the two endpoints.

## The 33 tasks

<a href="https://code2bioinformatics.github.io/LLM2Bio/#gallery"><img src="docs/assets/LLM2Bio-33-tasks.png" width="100%" alt="Five topics spanning 32 illustrated studies and the LFCT U87 cell division forecasting experiment."></a>

[Open the visual atlas](https://code2bioinformatics.github.io/LLM2Bio/#gallery) · [Download the 4K poster](https://code2bioinformatics.github.io/LLM2Bio/assets/LLM2Bio-33-tasks.png) · [Browse the task index](docs/task-index.csv) · [Image credits and data terms](SOURCES.md)

## Selected findings

| Task | Evaluation | Model | Comparison | What the comparison tests |
| :--- | :--- | ---: | ---: | :--- |
| [T02](pipelines/temporal/) · Single-cell time | Kendall τ-b ↑ | 0.7671 | 0.7851 | First principal component on 384 held-out cells |
| [T10](pipelines/velocity/) · RNA direction | Mean cosine ↑ | 0.1781 | 0.1776 | Deterministic scVelo on the displayed data for 145 pancreas cells |
| [T12](pipelines/temporal/) · Time-variable genes | Spearman ρ ↑ | 0.8437 | 0.8521 | Direct effect size on the second 96-gene panel |
| [T14](pipelines/layers/) · Cortical layers | Macro F1 ↑ | 0.8043 | 0.5522 | Local logistic classifier. The reader with the table alone scored 0.6739 |
| [T18](pipelines/atlas/) · Known-order 3D reconstruction | Internal Dice ↑ | 0.8583 | 0.8582 | Distance interpolation on 112 hidden planes |
| [T19](pipelines/dynamics/) · Intermediate tissue maps | JS distance ↓ | 0.2842 | 0.2839 | Endpoint mean over three hidden days |
| [T21](pipelines/osmfish/) · Expression super-resolution | Error reduction ↑ | 0.4902 | 0.5436 | Spatially blocked ridge regression |
| [T23](pipelines/pbmc/) · Cell mixture fractions | RMSE ↓ | 0.0689 | 0.0852 | Fixed-size Poisson fit on 120 artificial mixtures |
| [T26](docs/LLM2Bio-33-Task-Handbook.pdf#page=30) · RNA from chromatin | Mean Spearman ρ ↑ | 0.5935 | 0.5453 | Normalized ridge on groups of 12 nuclei |
| [T31](docs/LLM2Bio-33-Task-Handbook.pdf#page=35) · Cell division | Pair accuracy ↑ | 0.5833 | 0.6000 | Logistic regression with the query field held out |

Arrows indicate the preferred direction. Each row uses the same evaluation cases for both columns. In the [complete table](reports/HANDBOOK.md), 14 tasks favor the model numerically, 15 favor the comparison and four tie. Sample sizes, inputs and supervision differ. These counts are descriptive. The [CSV](docs/results-33.csv) retains unrounded scores.

**Three limits matter.** Time of collection is a proxy for cell state. The T18 difference is just 0.00011653 in one atlas, and whole-brain Dice favors interpolation. T21 starts with known positions and measured bin totals. These studies establish feasibility on specific inputs. They do not establish that one model can replace a full analysis pipeline.

## Run a check in minutes

Use Python 3.11 or newer in a fresh environment.

```sh
git clone https://github.com/Code2Bioinformatics/LLM2Bio.git
cd LLM2Bio
python -m pip install -e .
llm2bio verify --edition handbook
llm2bio demo t14
```

After installation, these commands work offline without credentials.

- `llm2bio verify --edition handbook` checks file hashes and recomputes **66 scores** across 33 tasks. The [released evidence](src/llm2bio/data/evidence/) contains predictions, ranks, errors or group-level contributions. Use `llm2bio results t31 --edition handbook` for a single entry.
- `llm2bio verify` preserves the paper edition and its original 46 scores. The 23 portable examples use that edition.
- `python pipelines/velocity/verify.py` checks the 87 T10 comparisons against 10,945 vector records and 720 direct answers.
- `llm2bio demo t14` prepares a **synthetic** question and scores a fixed example answer and a small local baseline. It makes no model call.
- `llm2bio results t14` prints the study population, metric, selected comparison, source and limitations.

## Replay a study

The [methods](reports/METHODS.md) explain the original 23 benchmarks. The following pipelines expose additional steps behind selected results.

| Pipeline | What it reconstructs | Starting point |
| :--- | :--- | :--- |
| [Section ordering](pipelines/sections/) | T01, exact ordering and pairwise accuracy across six study cohorts | 145 reader responses and 39 diagnostic rule outputs |
| [Temporal ordering and genes](pipelines/temporal/) | T02 and T12, paired comparisons and experiment resampling | Anonymous ranks and recorded resampling combinations |
| [Cortical layers](pipelines/layers/) | T14, all spot transitions, boundary errors and section means | 192 paired label records |
| [Atlas](pipelines/atlas/) | T18, volumetric Dice for each brain region | Three volumes of six binary masks |
| [Tissue dynamics](pipelines/dynamics/) | T19, spatial errors and day assignment | Spatial grids and recorded predictions |
| [Mouse cortex](pipelines/osmfish/) | T21 and T22, known-total allocation and masked detection | Public osmFISH file and recorded answers |
| [Purified blood](pipelines/pbmc/) | T06B and T23, sample splits, predictions and fitted controls | Four public 10x archives and recorded answers |
| [RNA velocity](pipelines/velocity/) | T10, human and mouse cell directions and calibrated simulation | Bundled vectors and 720 direct answers |

```sh
python pipelines/sections/replay.py
python pipelines/temporal/run.py --check
python pipelines/layers/replay.py
python pipelines/atlas/replay.py
python pipelines/dynamics/replay.py
python pipelines/dynamics/particles.py
python pipelines/dynamics/paths.py
python pipelines/dynamics/whole.py
```

For an end-to-end example, the following command downloads four filtered 10x archives (63.3 MB), checks their hashes, builds the original splits, writes 28 English input pages and compares the recorded predictions with local controls. Choose a fresh output folder outside the checkout.

```sh
python pipelines/pbmc/run.py --download --out ../pbmc-replay
```

## Evaluate another reader

Each [task package](benchmarks/) defines what a reader sees, how an answer is formatted, a portable baseline and a scoring rule. The examples use simplified inputs. The research runs sometimes used additional images, preprocessing or stronger comparisons.

```sh
python examples/read_one.py t14 runs/t14
llm2bio score t14 runs/t14/reference.json runs/t14/example_answer.json
llm2bio baseline t14 runs/t14/data.json
```

Give the reader **only** `runs/t14/question.json`. Save its answer to a different file and use that path in the scoring command. Keep the reference, task notes and prior answers out of the reader context. The original experiments used Codex reader sessions identified in host metadata as `gpt-6.3-astra` without task-specific fine-tuning. The English prompts are adaptations of the original Chinese instructions. A fresh run may differ.

## Add a spatial or virtual-cell task

The [virtual-cell example](examples/virtual_cell.py) registers a synthetic forecast using the same interface. A recipe provides `prepare`, `baseline`, `score` and `example`. Built-in packages under `benchmarks/tNN/` are discovered automatically. New research results enter the release catalog separately.

```sh
python -m pip install -e ".[test]"
python examples/virtual_cell.py
python -m pytest -q
python scripts/sync_results.py --check
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the package layout, evaluation checklist and data boundary.

## Attribution and scope

This is an exploratory software release. Code handles selection, normalization, rendering and scoring. Reader decisions and the traditional controls are separate. All comparison scores were calculated on the study samples. Several controls and input revisions were added during follow-up. The [methods appendix](reports/METHODS.md) identifies them.

Scoring checks do not reconstruct unshared raw data, establish the model's training history or repeat a model call. Cite [the software](CITATION.cff) and the [original data and methods](SOURCES.md) relevant to your analysis. Third-party materials retain their own terms.
