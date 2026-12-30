<p align="center">
  <a href="https://code2bioinformatics.github.io/LLM2Bio/">
    <img src="docs/assets/cover.png" width="100%" alt="LLM2Bio. How far can a generalist model go in spatiotemporal transcriptomics? Five axolotl brain sections span 18 days of regeneration.">
  </a>
</p>

<p align="center">
  <a href="https://code2bioinformatics.github.io/LLM2Bio/"><img src="docs/assets/icons/site.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Project page</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/#gallery"><img src="docs/assets/icons/gallery.svg" width="17" height="17" alt="" align="absmiddle"> <strong>38 tasks</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/manuscript.pdf?v=r31"><img src="docs/assets/icons/paper.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Paper · 144 pages</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf"><img src="docs/assets/icons/book.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Input guide · 40 pages</strong></a>
  <br>
  <a href="https://code2bioinformatics.github.io/LLM2Bio/#results"><img src="docs/assets/icons/results.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Results</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-38-Research-Report.pdf"><img src="docs/assets/icons/velocity.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Research report</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="docs/inputs/"><img src="docs/assets/icons/code.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Prompts &amp; images</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="SOURCES.md"><img src="docs/assets/icons/source.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Data sources</strong></a>
</p>

<p align="center">
  Yinbo Liu<sup>1,*</sup> &nbsp; Handi Gao<sup>2,3</sup> &nbsp; Shun Chen<sup>4</sup> &nbsp; Xiaodi Yan<sup>5</sup> &nbsp; Peiting Shi<sup>6</sup><br>
  Ningfeng Que<sup>6</sup> &nbsp; Kun Qian<sup>7</sup> &nbsp; Shigui Li<sup>8</sup> &nbsp; Hong Wang<sup>9</sup> &nbsp; Wen Zhang<sup>10,11,*</sup>
  <br><sub>* Corresponding authors &nbsp; <a href="mailto:yinboliu@whu.edu.cn">Yinbo Liu · yinboliu@whu.edu.cn</a> &nbsp; &nbsp; <a href="mailto:zhangw@fau.edu">Wen Zhang · zhangw@fau.edu</a></sub>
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
| 10 | Department of Electrical Engineering and Computer Science | Florida Atlantic University |
| 11 | Center for Omics Technologies and Data Engineering | Florida Atlantic University |

</details>

# LLM2Bio

How far can a generalist model go in spatiotemporal transcriptomics? **LLM2Bio** asks a multimodal language model to read images and tables directly across [38 biological tasks](docs/inputs/). It predicts a missing tissue plane, ranks genes by their time dependence, or forecasts a live cell’s fluorescence. We compare those answers with measured or annotated outcomes and local controls.

[**Read the article** · 15 pages](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-38-Main.pdf) · [Full manuscript and appendices · 144 pages](https://code2bioinformatics.github.io/LLM2Bio/manuscript.pdf?v=r31) · [Seven selected plates](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-38-Highlights.pdf)

## Task tokenization

A model can read the same experiment in different ways. We call the choice of visible measurements, representation and answer format **task tokenization**. Each task has one selected format, one reusable English example and a separate recorded prediction.

| Start with a question | What the model receives | What it returns |
|:---|:---|:---|
| [T02 · How far has each cell progressed?](docs/inputs/t02/) | Daily reference profiles and 48 cells on three sheets | A progress score per cell |
| [T11 · Which gene follows a spatial pattern?](docs/inputs/t11/) | Two cortex sections, six anatomical markers and anonymous gene pairs | One gene per pair |
| [T12 · Which genes vary with time?](docs/inputs/t12/) | Four-day expression and detection curves with exact values | A time-effect score per gene |
| [T18 · What lies between two known planes?](docs/inputs/t18/) | Ordered brain sections and row intervals | Occupied intervals for missing planes |
| [T37 · How will fluorescence change?](docs/inputs/t37/) | Four hourly readings of two reporters and four examples | Both levels one and two hours later |

[**Explore all 38 inputs**](https://code2bioinformatics.github.io/LLM2Bio/#inputs) · [Browse example files](docs/inputs/) · [Download the input table](docs/task-tokenization.csv) · [Read the 40-page guide](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf)

Filter the [input directory](https://code2bioinformatics.github.io/LLM2Bio/#inputs) by format or search by dataset. Choose **All 38 inputs ZIP** for the complete collection. Open a task and choose **Download input ZIP** to get its prompt and any required images. There are 17 examples with images and tables, 12 with images, and nine with tables. All include written instructions. The original measurements and image pixels are preserved. The English instructions have been adapted for reuse.

The [38-task research report](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-38-Research-Report.pdf) and [full-precision scores](docs/results-38.csv) cover the current evaluation. The gallery numbers the 38 tasks consecutively. Spatial ion direction appears as T38 in the gallery and T39 in the original research records.

In one experiment, we asked for the cortical layer of the same 192 spots twice. Adding a whole-section map to the table corrected **35** labels and introduced **8** errors. In another, a simple average of two time points reconstructed the intervening tissue maps about as well as the model did. The input and the comparison both matter.

[Rotate the mouse brain](https://code2bioinformatics.github.io/LLM2Bio/#volume) · [Watch tissue dynamics](https://code2bioinformatics.github.io/LLM2Bio/#motion) · [Inspect the 217 spatial bins](https://code2bioinformatics.github.io/LLM2Bio/#resolution)

[Explore ten panels from the five main figures](https://code2bioinformatics.github.io/LLM2Bio/#figures) at full resolution, or [follow three experiments](https://code2bioinformatics.github.io/LLM2Bio/#workflow) from the maps and tables the model saw to the measurements used for scoring.

<sub>Cover and motion study derived from [ARTISTA](SOURCES.md#artista), [Wei et al., Science](https://doi.org/10.1126/science.abp9444). Each sampling day uses a different section.</sub>

## Who makes the prediction?

We used **GPT-6.3-Astra** as our multimodal language model. The [experiment rules](https://code2bioinformatics.github.io/LLM2Bio/#protocol) required the model to reason over supplied figures and tables and generate its own predictions offline.

- **Allowed.** Preprocessing, statistical analysis and visualization could prepare and summarize the evidence.
- **Prohibited during prediction.** Web searches and external lookups were forbidden to prevent answer leakage. The model could not call other models, use specialist tools or run existing open-source methods or code to solve a task.

We ran the comparison methods separately and withheld their outputs from the model.

<a href="https://code2bioinformatics.github.io/LLM2Bio/#method"><img src="docs/assets/LLM2Bio-method.png" width="100%" alt="Four approaches to assigning a cortical layer. A traditional classifier uses features, a biological foundation model encodes expression, a bioinformatics agent runs tools and LLM2Bio gives a direct answer from the supplied maps and table."></a>

In T14, code prepared the maps and spot table and scored the answers. The generalist model could process those inputs directly, with no task-specific fine-tuning, web searches, source dataset access or specialist bioinformatics software. The first three workflows illustrate common approaches. The paper compares the same model with and without maps. The handbook also compares it with a local logistic classifier.

[Inspect 14 spots in human cortex](https://code2bioinformatics.github.io/LLM2Bio/#method) · [Download the 4K diagram](https://code2bioinformatics.github.io/LLM2Bio/assets/LLM2Bio-method.png) · [Read the method references](SOURCES.md#four-approaches-to-cortical-layer-assignment)

A [separate T14 resample](pipelines/layers/context/) compares the table, aligned and shuffled maps, and two ways to show the same grid values. [View all five figures](docs/t14-context/figures.pdf).

## A cell-level view of brain regeneration

The tissue map and enlarged view share one timeline. Watch a new path separate from its moving parent in the [medial wall](https://code2bioinformatics.github.io/LLM2Bio/#motion) or [outer rim](https://code2bioinformatics.github.io/LLM2Bio/#rim). In these two windows, the multimodal model supplied the individual connections, parent choices and split times. Select a dot to inspect its path.

Zoom out to the [whole section](https://code2bioinformatics.github.io/LLM2Bio/#whole) for **46,189 measured locations** across five sampling days. Outside the two windows, the renderer connects nearby points using model-supplied motion fields at 0.1-day intervals. Branches illustrate a continuity assumption. The separate tissue sections cannot establish lineage.

| View | Films | Reproducible inputs |
| --- | --- | --- |
| Two moving windows | [1080p](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-paths.mp4) · [4K](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-paths-4k.mp4) | [Paths and parent choices](pipelines/dynamics/paths/) |
| Whole section | [1080p](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight.mp4) · [4K](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight-4k.mp4) · [GIF](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight.gif) | [Motion fields and rendering rules](pipelines/dynamics/fields/) |

The separate T19 test hides three of these sections. Its score measures how well the reader reconstructed their spatial distributions from the two endpoints.

## The 38 tasks

<a href="https://code2bioinformatics.github.io/LLM2Bio/#gallery"><img src="docs/assets/LLM2Bio-38-tasks.png" width="100%" alt="38 illustrated tasks in five topics. Each has a separate example input."></a>

[Open the visual atlas](https://code2bioinformatics.github.io/LLM2Bio/#gallery) · [Download the 4K poster](https://code2bioinformatics.github.io/LLM2Bio/assets/LLM2Bio-38-tasks.png) · [Browse the task index](docs/task-index.csv) · [Image credits and data terms](SOURCES.md)

## Selected findings

| Task | Evaluation | Model | Control | Comparison and scope |
| :--- | :--- | ---: | ---: | :--- |
| [T02 · Single-cell time ordering](docs/inputs/t02/) | Kendall tau-b ↑ | 0.7841 | 0.7851 | First principal component on 384 held-out cells |
| [T10 · RNA velocity direction](docs/inputs/t10/) | Mean cosine ↑ | 0.4470 | 0.1776 | The model saw a spliced RNA atlas. The scVelo control used the original on-page data |
| [T12 · Temporally variable genes](docs/inputs/t12/) | Spearman rho ↑ | 0.8539 | 0.8521 | Cell-level time effect on the second 96-gene panel |
| [T14 · Spot layer assignment](docs/inputs/t14/) | Section macro F1 ↑ | 0.8043 | 0.5522 | Local logistic classifier on 192 spots. The model also saw the section map |
| [T18 · Known-order 3D reconstruction](docs/inputs/t18/) | Internal Dice ↑ | 0.8583 | 0.8582 | Distance interpolation on 112 hidden planes |
| [T19 · Spatial dynamics](docs/inputs/t19/) | JS distance ↓ | 0.2842 | 0.2839 | Endpoint mean over three hidden days |
| [T21 · Expression super-resolution](docs/inputs/t21/) | SSE reduction ↑ | 0.5760 | 0.5436 | Blocked ridge. The model received 29 guides and extra reference summaries |
| [T31 · Cell division forecasting](docs/inputs/t31/) | Pair accuracy ↑ | 0.8500 | 0.6000 | The reader saw images and motion. The held-out-field logistic model used motion |
| [T34 · Regional RNA change](docs/inputs/t34/) | Mean cosine ↑ | 0.3348 | 0.1831 | Unspliced RNA residual. The first map reading is shown. Two further readings averaged 0.2860 |
| [T35 · Double-positive sort events](docs/inputs/t35/) | AUROC ↑ | 0.8932 | 0.7934 | Scrublet on replicate 4. The label is the sorting gate |
| [T36 · Protein orientation across a boundary](docs/inputs/t36/) | Accuracy ↑ | 0.7812 | 0.7656 | Seurat anchor transfer. The two approaches got 100 and 98 orientations right out of 128 |
| [T37 · Fluorescence forecasting](docs/inputs/t37/) | Scaled MAE ↓ | 94.7917 | 101.7356 | Linear trend on 32 complete tracks from acquisition 233. History-based sampling reversed the difference |
| [T39 · Ion direction from spatial RNA](docs/inputs/t39/) | Macro balanced accuracy ↑ | 0.6481 | 0.6312 | Tangram transfer on the original three-peak panel. The model score averages two readings |

Arrows indicate the preferred direction. We reviewed 143 recorded conditions and retained one format per task. The [complete results](docs/results-38.csv) show 26 numerical differences favoring the model, six ties and six favoring the displayed control. Selection was retrospective. Samples overlap and access to references and supervision can differ. The counts summarize these evaluations only.

**Three limits matter.** Time of collection is a proxy for cell state. The T18 difference is just 0.00011653 in one atlas, and whole-brain Dice favors interpolation. T21 starts with known positions and measured bin totals. These studies establish feasibility on specific inputs. They do not establish that one model can replace a full analysis pipeline.

## Run a check in minutes

Use Python 3.11 or newer in a fresh environment.

```sh
git clone https://github.com/Code2Bioinformatics/LLM2Bio.git
cd LLM2Bio
python -m pip install -e .
llm2bio verify --edition selected
llm2bio inputs t12
python scripts/pack_input.py t12
llm2bio demo t14
```

After installation, these commands work offline without credentials.

- `llm2bio verify --edition selected` recomputes **76 scores** across the 38 selected tasks. Some tasks use saved group-level contributions.
- `llm2bio inputs` lists all formats. `llm2bio inputs t12` shows the selected design, reference method, limitations and example checksums.
- `python scripts/pack_input.py t12` creates `LLM2Bio-T12-input.zip` in the current folder using only the prompt and numbered PNGs. Use `python scripts/pack_input.py all` to package all 38 examples in separate folders. Keep historical predictions out of the reader context.

- `llm2bio verify --edition handbook` checks file hashes and recomputes **66 scores** across 33 tasks. The [released evidence](src/llm2bio/data/evidence/) contains predictions, ranks, errors or group-level contributions. Use `llm2bio results t31 --edition handbook` for a single entry.
- `llm2bio verify` preserves the paper edition and its original 46 scores. The 23 portable examples use that edition.
- `python pipelines/velocity/verify.py` checks the 87 T10 comparisons against 10,945 vector records and 720 direct answers.
- `llm2bio demo t14` prepares a **synthetic** question and scores a fixed example answer and a small local baseline. It makes no model call.
- `llm2bio results t14` prints the study population, metric, selected comparison, source and limitations.

## Earlier editions

The [71-page manuscript](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-23-Manuscript.pdf) and [brief](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-brief.pdf) describe the [first 23 tasks](reports/RESULTS.md). The [54-page handbook](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-33-Task-Handbook.pdf) covers [33 earlier comparisons](reports/HANDBOOK.md). The project also preserves [212 supplementary comparisons](docs/comparisons.csv) and a [velocity report](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Single-Cell-Velocity.pdf) with [87 paired comparisons](docs/velocity.csv). The current release updates 16 of those 33 input designs and adds five new questions.

## Replay a study

The [methods](reports/METHODS.md) explain the original 23 benchmarks. The pipelines below reconstruct experiments from earlier editions. Use the selected verifier above for the current scores.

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

Give the reader **only** `runs/t14/question.json`. Save its answer to a different file and use that path in the scoring command. Keep the reference, task notes and prior answers out of the reader context. The reader sessions ran in Codex without task-specific fine-tuning. Later runs identify GPT-6.3-Astra. Some early runs and the latest RNA velocity experiments lack an exact model version. A fresh run may differ.

## Add a spatial or virtual-cell task

The [virtual-cell example](examples/virtual_cell.py) registers a synthetic forecast using the same interface. A recipe provides `prepare`, `baseline`, `score` and `example`. Built-in packages under `benchmarks/tNN/` are discovered automatically. New research results enter the release catalog separately.

```sh
python -m pip install -e ".[test]"
python examples/virtual_cell.py
python -m pytest -q
python scripts/sync_results.py --check
python scripts/sync_inputs.py --check
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the package layout, evaluation checklist and data boundary.

## Attribution and scope

This is an exploratory software release. Code handles selection, normalization, rendering and scoring. Reader decisions and the traditional controls are separate. All comparison scores were calculated on the study samples. Several controls and input revisions were added during follow-up. The [methods appendix](reports/METHODS.md) identifies them.

Scoring checks do not reconstruct unshared raw data, establish the model's training history or repeat a model call. Cite [the software](CITATION.cff) and the [original data and methods](SOURCES.md) relevant to your analysis. Third-party materials retain their own terms.
