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
  <a href="https://code2bioinformatics.github.io/LLM2Bio/manuscript.pdf?v=19fde702ee6a"><img src="docs/assets/icons/paper.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Paper · 152 pages</strong></a>
  &nbsp; &nbsp; &nbsp;
  <a href="https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf"><img src="docs/assets/icons/book.svg" width="17" height="17" alt="" align="absmiddle"> <strong>Input guide</strong></a>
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

# LLM2Bio · A generalist model in spatiotemporal transcriptomics

**Can a multimodal language model put brain sections in anatomical order from cell density alone?** We shuffled 147 sections from one mouse and showed the model [ten sheets of cell-density maps](docs/inputs/t20/) in a common orientation. We withheld gene expression and section numbers. In the first shuffle, the model placed **10,678 of 10,731 pairs (99.5%)** in the correct anterior-to-posterior order. Across two mice and two shuffles per mouse, mean Kendall’s τ was **0.9903**.

LLM2Bio studies what a generalist model can infer about cells, tissues and biological change across [38 single-cell, spatial and spatiotemporal tasks](#the-38-tasks). We also examine how **biological data representation** shapes those predictions. A list of abundant transcripts, a marker profile and a tissue map reveal different properties of the same cell.

[Explore the inputs](https://code2bioinformatics.github.io/LLM2Bio/#inputs) · [Compare representations](reports/REPRESENTATIONS.md) · [Inspect all 38 results](reports/RESULTS.md) · [Verify the scores](#verify-the-scores)

## How biological data representation shapes the answer

Can the model identify an islet cell type without its signature hormone gene? We masked *INS*, *GCG*, *SST* and *PPY* in [96 human islet cells](docs/inputs/t06/). The model assigned the correct type to **53 of 96** cells from the 20 most abundant remaining transcripts. With standardized expression values for 32 markers from the literature, it classified **95 of 96** correctly.

The two inputs differed in gene identity, panel size and expression scale. In a control, we shuffled the 32 marker columns and removed group labels and averages. All 96 predictions stayed the same.

We use **task tokenization** to describe how we turn measurements into a question. It specifies which observations the model receives, how we present them and what form the answer takes.

| Question | What changed for the same cases? | Correct answers |
|:---|:---|:---|
| [T14 · Which cortical layer contains a spot?](docs/inputs/t14/) | **Spatial context.** We compared a local table alone with the same table plus whole-section expression maps. Expert labels stayed hidden. | **129 → 156** of 192 spots |
| [T28 · Which profiles match across cell populations?](docs/inputs/t28/) | **Representation.** We displayed the same values as a table alone or with curves and sign strips. Both formats used identical instructions and the same shuffled order. | **68 → 68** of 80 profiles |
| [T31 · Which cell will divide in the next hour?](docs/inputs/t31/) | **Microscopy ablation.** We compared motion and neighborhood data alone with the same data plus microscopy. The page layout and reversed A/B labels stayed fixed. | **31 → 51** of 60 pairs |

In [T28](reports/REPRESENTATIONS.md#how-stable-are-the-differences-across-readings), the plots corrected two matches and introduced two errors under the shared shuffle. In a separate comparison, the model matched 65 of 80 profiles with tables and 70 with tables and plots. The instructions also differed, and each session covered two groups with tables alone and four with plots.

[Explore Figure 6](https://code2bioinformatics.github.io/LLM2Bio/#fig-6a) · [Read the paired analyses](reports/REPRESENTATIONS.md) · [Check the paired counts](reports/paired-inputs.csv) · [Compare the six study designs](reports/METHODS.md#biological-data-representations)

## Who makes the prediction?

We used **GPT-6.3-Astra** in OpenAI Codex as the primary multimodal model. Given a brief question and an answer format, the model refined its own prompts and made predictions directly from the supplied material. We used no task-specific training, dedicated biological foundation model or bioinformatics agent.

1. **Prepare the evidence.** We used preprocessing, statistical analysis and visualization to construct maps, profiles and tables. We withheld the target measurements or labels.
2. **Ask the model.** The [offline protocol](https://code2bioinformatics.github.io/LLM2Bio/#protocol) prohibited web searches, external lookups, access to the underlying datasets and use of other models, specialist tools, scripts or open-source solvers to generate answers.
3. **Evaluate predictions.** We withheld accuracy feedback and ran the [comparison methods](reports/METHODS.md#comparison-methods) separately. We scored both sets of predictions on the same cases with the same metric.

<a href="https://code2bioinformatics.github.io/LLM2Bio/#method"><img src="docs/assets/LLM2Bio-method.png" width="100%" alt="Four approaches to assigning a cortical layer. A classifier uses local features, a biological foundation model encodes expression, an agent runs tools and LLM2Bio answers from supplied maps and a table."></a>

In [T14](https://code2bioinformatics.github.io/LLM2Bio/#workflow), map colors encode **gene expression only**. Circles identify the query spots. Adding the maps to the local table corrected 35 assignments and introduced eight errors. Mean section-level macro F1 rose from 0.6739 to 0.8043. [Inspect the spot labels](pipelines/layers/labels.csv) or [compare five views of a separate sample](https://code2bioinformatics.github.io/LLM2Bio/t14-context/).

## The 38 tasks

<a href="https://code2bioinformatics.github.io/LLM2Bio/#gallery"><img src="docs/assets/LLM2Bio-38-tasks.png" width="100%" alt="Illustrated atlas of 38 tasks, each with a separate example input."></a>

[Open the visual atlas](https://code2bioinformatics.github.io/LLM2Bio/#gallery) · [Download the 4K poster](https://code2bioinformatics.github.io/LLM2Bio/assets/LLM2Bio-38-tasks.png) · [Browse the task index](docs/task-index.csv) · [Inspect input formats](docs/task-tokenization.csv)

| Try a question | What the model receives | What it returns |
|:---|:---|:---|
| [T02 · How far has each cell progressed?](docs/inputs/t02/) | Daily reference profiles and marker measurements for individual cells | A differentiation score for each cell |
| [T11 · Which gene follows a spatial pattern?](docs/inputs/t11/) | Two cortex sections, six anatomical markers and anonymous gene pairs | A prediction of which gene varies more by layer in new donors |
| [T12 · Which genes vary with time?](docs/inputs/t12/) | Expression and detection curves over four days with their numerical values | A time-effect score per gene |
| [T18 · What lies between two known planes?](docs/inputs/t18/) | Ordered brain sections and row intervals | Occupied intervals for missing planes |
| [T37 · How will fluorescence change?](docs/inputs/t37/) | Four hourly readings of two reporters and four examples | Both reporter levels one and two hours ahead |
| [T38 · Which ion signals rise or fall?](docs/inputs/t38/) | RNA differences between neighboring blocks and 73 paired examples | A direction for each of three mass peaks |

### From tissue sections to a moving view of regeneration

The model planned the [LLM2Bio animation](https://code2bioinformatics.github.io/LLM2Bio/#motion) from five independently sampled axolotl forebrain sections. In two close-ups it proposed individual connections, parents and branch times. Across the whole section it supplied motion fields at 0.1-day intervals. The renderer used these fields to connect nearby locations. Each path depicts a hypothesis about movement between samples.

| View | Films | Model output |
|:---|:---|:---|
| Two moving windows | [1080p](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-paths.mp4) · [4K](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-paths-4k.mp4) | [Paths and parent choices](pipelines/dynamics/paths/) |
| Whole section | [1080p](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight.mp4) · [4K](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight-4k.mp4) · [GIF](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight.gif) | [Motion fields and rendering rules](pipelines/dynamics/fields/) |

The [T19 prediction test](docs/inputs/t19/) showed days 2 and 20 and asked for spatial distributions on days 5, 10 and 15. The score covers 12 maps across those three hidden days. The cover and animation use [ARTISTA data](https://doi.org/10.1126/science.abp9444) from Wei et al.

## Reading the results

Each row compares the model with a baseline or control on the same cases. Arrows indicate whether higher or lower values are preferable. The methods can differ in the measurements and reference data available to them.

| Task | Metric | Model | Comparison | Evidence and comparison method |
|:---|:---|---:|---:|:---|
| [T02 · Cell ordering](docs/inputs/t02/) | Kendall’s τ-b ↑ | 0.7841 | 0.7851 | Collection day served as a proxy for progress in 384 cells. The model used 32 markers and daily reference profiles. The first principal component used a larger gene set. |
| [T10 · RNA velocity direction](docs/inputs/t10/) | Mean cosine ↑ | 0.4470 | 0.1776 | The model saw spliced RNA for 16 genes and an atlas of 3,392 other cells. The scVelo baseline used spliced and unspliced RNA for eight genes on each of four pages. Both methods used the same eight-gene displacement proxy for scoring. |
| [T14 · Cortical layers](docs/inputs/t14/) | Section macro F1 ↑ | 0.8043 | 0.5522 | The model saw local measurements and whole-section maps. Logistic regression used local features and learned from 112 labeled spots in a separate donor. |
| [T18 · 3D reconstruction](docs/inputs/t18/) | Internal Dice ↑ | 0.8583 | 0.8582 | Both methods knew the section order. Signed-distance interpolation and the model differed by 0.00012 across five regions on 112 hidden planes. |
| [T19 · Spatial dynamics](docs/inputs/t19/) | JS distance ↓ | 0.2842 | 0.2839 | The control used the mean of the two visible endpoint maps for every hidden day. |
| [T21 · Expression super-resolution](docs/inputs/t21/) | SSE reduction ↑ | 0.5760 | 0.5436 | Both methods received the target totals for 217 bins. The model saw 29 guide genes and summaries from 302 reference cells. Ridge regression used eight guides and cell area, holding out each spatial band in turn. |

The generalist model performed better on 26 tasks, the comparison method performed better on six and the two tied on six. Across the [143 input conditions](reports/representations.csv), 13 tasks had one condition and 25 had multiple conditions. The [methods](reports/METHODS.md#task-level-summaries) explain how we summarized performance across conditions for each task. A [sensitivity analysis](reports/controls.csv) holds the model scores fixed and changes the comparison method for 14 tasks.

[All 38 comparisons](reports/RESULTS.md) · [Full-precision CSV](docs/results-38.csv) · [Research report](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-38-Research-Report.pdf) · [RNA velocity study](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Single-Cell-Velocity.pdf)

### How consistent were five models?

In a [repeatability study](https://code2bioinformatics.github.io/LLM2Bio/#five-model-results), each of five models answered two fixed text prompts ten times. The prompts covered three tasks with the same examples in every run. Across 50 runs, the models correctly classified **394/400** islet cells and **400/400** cortical regions. They ordered **724/750** pairs of time points correctly and recovered the full six-stage sequence in **24/50** runs. [Figure](docs/assets/five-models/figure.png) · [Scores](docs/assets/five-models/scores.csv)

## Verify the scores

Use Python 3.11 or newer in a fresh environment.

```sh
git clone https://github.com/Code2Bioinformatics/LLM2Bio.git
cd LLM2Bio
python -m pip install -e .
llm2bio list
llm2bio verify
llm2bio results t14
```

After installation, these commands run offline without credentials. `llm2bio verify` recomputes **76 scores** from [recorded predictions, ranks, errors or group summaries](src/llm2bio/data/evidence/). To check a single pair of scores, run `llm2bio verify t14`. Verification makes no model calls.

### Try an input

The [input directory](https://code2bioinformatics.github.io/LLM2Bio/#inputs) contains **38 English examples and 95 images**. Each example includes a prompt. Seventeen combine images and tables, twelve use images and nine use tables. We adapted instructions for reuse and kept the recorded responses separate. An example can cover one page of a larger evaluation.

```sh
llm2bio inputs t12
python scripts/pack_input.py t12
python scripts/pack_input.py all
```

The first command describes the task. The next two create ZIP files with the prompt and any numbered images for T12 or all 38 examples. Send the contents of one task’s input ZIP to the model in file order. Keep the study response, metadata and scores out of the request.

### Build a new spatial or virtual-cell task

Use `llm2bio list --recipes` to see the [synthetic teaching examples](benchmarks/). Run `llm2bio demo t14` to prepare a question and score a fixed answer and a local comparison. The [virtual-cell example](examples/virtual_cell.py) illustrates how to register a new prediction task. [Contributing guide](CONTRIBUTING.md)

## Outlook

Designing how to present biological evidence may become as important as designing a model. We believe that advances in generalist models could eventually remove the need to build or train dedicated spatial transcriptomics models.

## Citation

Yinbo Liu, Handi Gao, Shun Chen, Xiaodi Yan, Peiting Shi, Ningfeng Que, Kun Qian, Shigui Li, Hong Wang and Wen Zhang (2026). **[General-purpose multimodal LLMs directly tackle diverse spatiotemporal transcriptomics tasks](https://doi.org/10.13140/RG.2.2.24864.42240).** ResearchGate preprint.

[Full preprint (PDF, 94 MB)](https://code2bioinformatics.github.io/LLM2Bio/manuscript.pdf?v=19fde702ee6a) · [DOI 10.13140/RG.2.2.24864.42240](https://doi.org/10.13140/RG.2.2.24864.42240) · [Copy BibTeX](https://code2bioinformatics.github.io/LLM2Bio/#cite) · [Download BibTeX](docs/LLM2Bio.bib) · [Software citation](docs/LLM2Bio-software.bib)

Please cite the [original data and methods](SOURCES.md) relevant to your analysis. [Citation metadata](CITATION.cff) covers the project and its preprint. Third-party materials retain their own terms.
