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

How far can a generalist model go in spatiotemporal transcriptomics? **LLM2Bio** tests a general-purpose multimodal model on [38 tasks in spatiotemporal transcriptomics and single-cell biology](docs/inputs/). Given figures and tables, the model orders brain sections, ranks genes by how their expression changes over time and forecasts fluorescence in living cells. Each task includes an example input, a recorded answer and a comparison on the same cases.

[**Preprint DOI** · 10.13140/RG.2.2.24864.42240](https://doi.org/10.13140/RG.2.2.24864.42240) · [**Read the article** · 15 pages](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-38-Main.pdf) · [Full manuscript and appendices · 144 pages](https://code2bioinformatics.github.io/LLM2Bio/manuscript.pdf?v=r31) · [Seven selected plates](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-38-Highlights.pdf)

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

The [38-task research report](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-38-Research-Report.pdf) and [full-precision scores](docs/results-38.csv) cover the current evaluation. The gallery runs from T01 to T38. The last task, [spatial ion direction](docs/inputs/t39/), uses study ID T39 in the manuscript, data files and command line.

For [cortical layer assignment](docs/inputs/t14/), adding a section map to the same table corrected **35** labels and introduced **8** errors across 192 spots. Mean macro F1 rose from **0.6739** to **0.8043**. For [spatial dynamics](docs/inputs/t19/), mean Jensen–Shannon distance across 12 maps was **0.2842** for the model and **0.2839** for the average of the two endpoints.

[Rotate the mouse brain](https://code2bioinformatics.github.io/LLM2Bio/#volume) · [Watch tissue dynamics](https://code2bioinformatics.github.io/LLM2Bio/#motion) · [Inspect the 217 spatial bins](https://code2bioinformatics.github.io/LLM2Bio/#resolution)

[Explore ten panels from the five main figures](https://code2bioinformatics.github.io/LLM2Bio/#figures) at full resolution, or [follow three experiments](https://code2bioinformatics.github.io/LLM2Bio/#workflow) from the maps and tables the model saw to the measurements used for scoring.

<sub>Cover and motion study derived from [ARTISTA](SOURCES.md#artista), [Wei et al., Science](https://doi.org/10.1126/science.abp9444). Each sampling day uses a different section.</sub>

## Who makes the prediction?

We used **GPT-6.3-Astra** as our multimodal language model. The [experiment rules](https://code2bioinformatics.github.io/LLM2Bio/#protocol) required the model to reason over supplied figures and tables and generate its own predictions offline.

- **Input preparation** used preprocessing, statistical analysis and visualization.
- **Prediction** relied on the model’s own reasoning. The protocol prohibited web searches and external lookups to prevent answer leakage. It also prohibited calls to other models, specialist tools and existing open-source methods or code for solving the task.
- **Evaluation** used separate runs of the comparison methods. We kept their outputs hidden during prediction.

A [separate five-model study](https://code2bioinformatics.github.io/LLM2Bio/#five-models) repeated three text-only tasks ten times per model. Across the repeated runs, the models made **394/400** correct cell-type calls and **400/400** correct brain-region calls. They ordered **724/750** time pairs correctly and recovered the complete six-stage sequence in **24/50** runs. [Figure](docs/assets/five-models/figure.png) · [Scores](docs/assets/five-models/scores.csv) · [Study design](SOURCES.md#five-models-on-three-text-only-tasks)

<a href="https://code2bioinformatics.github.io/LLM2Bio/#method"><img src="docs/assets/LLM2Bio-method.png" width="100%" alt="Four approaches to assigning a cortical layer. A traditional classifier uses features, a biological foundation model encodes expression, a bioinformatics agent runs tools and LLM2Bio gives a direct answer from the supplied maps and table."></a>

The diagram compares four ways to assign a cortical layer. In [T14](https://code2bioinformatics.github.io/LLM2Bio/#workflow), map colors encode **gene expression only**. Circles mark the query spots. We held out the expert layer labels for scoring. We compared answers from the same table with and without the maps, then compared the map-assisted predictions with a local logistic classifier.

[Inspect 14 spots in human cortex](https://code2bioinformatics.github.io/LLM2Bio/#method) · [Download the 4K diagram](https://code2bioinformatics.github.io/LLM2Bio/assets/LLM2Bio-method.png) · [Read the method references](SOURCES.md#four-approaches-to-cortical-layer-assignment)

An [interactive T14 follow-up](https://code2bioinformatics.github.io/LLM2Bio/t14-context/) compares the table, aligned and shuffled maps, and two ways to show the same grid values. [Study code](pipelines/layers/context/) · [Five figures](docs/t14-context/figures.pdf)

## A cell-level view of brain regeneration

The tissue map and enlarged view share one timeline. Watch a new path separate from its moving parent in the [medial wall](https://code2bioinformatics.github.io/LLM2Bio/#motion) or [outer rim](https://code2bioinformatics.github.io/LLM2Bio/#rim). In these two windows, the multimodal model supplied the individual connections, parent choices and split times. Select a dot to inspect its path.

Zoom out to the [whole section](https://code2bioinformatics.github.io/LLM2Bio/#whole) for **46,189 measured locations** across five sampling days. Outside the two windows, the renderer connects nearby points using model-supplied motion fields at 0.1-day intervals. Each day comes from a different section. Branches show how the model connects nearby observations under a continuity assumption. These paths are inferred across sections.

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
| [T38 · Ion direction from spatial RNA (study T39)](docs/inputs/t39/) | Macro balanced accuracy ↑ | 0.6481 | 0.6312 | Tangram transfer on the original three-peak panel. The model score averages two readings |

The arrows show which direction indicates a better score. We retrospectively selected one input per task from 143 recorded conditions. Across the [38 comparisons](docs/results-38.csv), the model scored better on 26 tasks, the control on six, and six scores tied. Several tasks share samples. The reference data and training labels available to each method vary by task.

**What the scores measure** depends on the biological question. T02 uses collection day as a proxy for cell state. In T18, the model’s mean Dice across five internal regions exceeded interpolation by 0.00011653. Interpolation scored higher on whole-brain Dice. T21 measures how well the model distributes a known bin total among cells at known locations.

## Run a check in minutes

Use Python 3.11 or newer in a fresh environment.

```sh
git clone https://github.com/Code2Bioinformatics/LLM2Bio.git
cd LLM2Bio
python -m pip install -e .
llm2bio verify --edition selected
llm2bio results t14 --edition selected
llm2bio inputs t12
python scripts/pack_input.py t12
llm2bio demo t14
```

After installation, these commands work offline without credentials.

- `llm2bio verify --edition selected` recomputes **76 scores** across the 38 selected tasks. Some tasks use saved group-level contributions.
- `llm2bio results t14 --edition selected` shows the current T14 sample, metric, model score, control and evidence file.
- `llm2bio inputs` lists all 38 input formats. `llm2bio inputs t12` shows the design, reference method, evaluation scope and example checksums.
- `python scripts/pack_input.py t12` creates `LLM2Bio-T12-input.zip` in the current folder from the prompt and numbered PNGs. Use `python scripts/pack_input.py all` to package all 38 examples in separate folders. Keep historical predictions out of the reader context.
- `python pipelines/velocity/verify.py` checks the 87 T10 comparisons against 10,945 vector records and 720 direct answers.
- `llm2bio demo t14` prepares a **synthetic** question and scores a fixed example answer and a small local baseline. It makes no model call.

## Study editions

Use `--edition selected` for the current study. The `results` and `verify` commands default to the original `paper` edition for compatibility.

| Edition | Tasks | Scores | Verification command |
| :--- | ---: | ---: | :--- |
| [Current evaluation](docs/inputs/) | 38 | 76 | `llm2bio verify --edition selected` |
| [Archived handbook](reports/HANDBOOK.md) | 33 | 66 | `llm2bio verify --edition handbook` |
| [Original paper](reports/RESULTS.md) | 23 | 46 | `llm2bio verify --edition paper` |

The [71-page manuscript](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-23-Manuscript.pdf) and [brief](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-brief.pdf) describe the [first 23 tasks](reports/RESULTS.md). The [54-page handbook](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-33-Task-Handbook.pdf) covers [33 earlier comparisons](reports/HANDBOOK.md). The project also preserves [212 supplementary comparisons](docs/comparisons.csv) and a [velocity report](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Single-Cell-Velocity.pdf) with [87 paired comparisons](docs/velocity.csv). The current release updates 16 of those 33 input designs and adds five new questions.

## Replay a study

The [archived methods](reports/METHODS.md) explain the first edition. The pipelines below reconstruct experiments from earlier editions. Use the selected verifier above for the current scores.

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

Each of the [23 synthetic recipes](benchmarks/) from the first edition defines what a reader sees, how an answer is formatted, a portable baseline and a scoring rule. The examples use simplified inputs. The research runs sometimes used additional images, preprocessing or stronger comparisons.

```sh
python examples/read_one.py t14 runs/t14
llm2bio score t14 runs/t14/reference.json runs/t14/example_answer.json
llm2bio baseline t14 runs/t14/data.json
```

Send `runs/t14/question.json` to the reader. Save its answer to a different file and use that path in the scoring command. Keep the reference, task notes and prior answers out of the reader context. The experiments ran in Codex without task-specific fine-tuning. Later sessions recorded GPT-6.3-Astra. The exact version is unspecified for some early sessions and the latest RNA velocity experiments.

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

## Citation

Yinbo Liu, Handi Gao, Shun Chen, Xiaodi Yan, Peiting Shi, Ningfeng Que, Kun Qian, Shigui Li, Hong Wang and Wen Zhang (2026). **[General-purpose multimodal LLMs directly tackle diverse spatiotemporal transcriptomics tasks](https://doi.org/10.13140/RG.2.2.24864.42240).** ResearchGate preprint.

[DOI 10.13140/RG.2.2.24864.42240](https://doi.org/10.13140/RG.2.2.24864.42240) · [Copy BibTeX](https://code2bioinformatics.github.io/LLM2Bio/#cite) · [Download BibTeX](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio.bib) · [Software citation](docs/LLM2Bio-software.bib)

## Attribution and scope

We computed the comparison scores on the study samples. The [current input catalog](docs/inputs/) documents each task’s data, prediction format and scoring rule. The verifier recomputes scores from [saved predictions, ranks, errors or group summaries](src/llm2bio/data/evidence/). The [first-edition methods](reports/METHODS.md) describe the original controls and follow-up analyses.

Please cite the [original data and methods](SOURCES.md) relevant to your analysis. [Citation metadata](CITATION.cff) covers the project and its preprint. Third-party materials retain their own terms.
