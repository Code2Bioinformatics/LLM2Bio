# Task tokenization for 38 biological questions

[Browse all formats](https://code2bioinformatics.github.io/LLM2Bio/#inputs) · [Illustrated guide](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf) · [All input descriptions](../task-tokenization.csv) · [All results](../results-38.csv)

**What can a generalist model infer from biological measurements? How does the way we present them shape its answers?** A cell can appear as a row of gene expression values, a point in a tissue map or a series of microscopy frames. Each view reveals different evidence about its identity, location or future behavior.

We call the conversion of a biological question into model inputs and a scorable answer **task tokenization**. Each task page shows what the model saw, what we held back for evaluation and how we interpreted its answer.

## How we present biological data matters

In [T06](t06/) we hid the hormone genes *INS*, *GCG*, *SST* and *PPY* in 96 pancreatic islet cells. The model recognized **53 of 96** cells from the 20 most abundant remaining transcripts and **95 of 96** from a panel of 32 markers. The two views changed the genes, the panel size and the way expression was encoded.

Three other tasks illustrate different ways to change the input.

| Study | What changed | Question |
|:---|:---|:---|
| [T28](t28/) | The same values appear as numbers, traces and sign strips. | Can visual cues help match expression signatures across cell types? |
| [T14](t14/) | A tissue map places local RNA values in their cortical context. | Does the surrounding tissue help identify a spot’s layer? |
| [T31](t31/) | Microscopy images accompany motion histories. | Can the model anticipate which of two cell tracks will branch? |

## Try a task

Each folder includes written instructions. 17 examples combine images and tables, 12 use images and 9 use tables. Values embedded in a figure count as part of the image.

Use the [interactive directory](https://code2bioinformatics.github.io/LLM2Bio/#inputs) to filter examples by format, or run these commands from the repository root to create local ZIP files. The first packages T12 and the second packages all tasks. Both ZIP files contain prompts and input images only.

```bash
python scripts/pack_input.py t12
python scripts/pack_input.py all
```

| ID | Biological question | Representation | PNGs | Text tokens |
|:---|:---|:---|---:|---:|
| [T01](t01/) | Can a generalist model order five axolotl brain sections by time since injury from cell positions alone? | [Cell-density maps without gene labels](https://code2bioinformatics.github.io/LLM2Bio/#input-t01) | 1 | 167 |
| [T02](t02/) | Can a generalist model order cells by developmental progress using marker profiles and daily reference averages? | [Marker traces with day references](https://code2bioinformatics.github.io/LLM2Bio/#input-t02) | 3 | 1,647 |
| [T03](t03/) | Can four gene maps reveal how to align two sections of human cortex? | [Four landmark maps per section](https://code2bioinformatics.github.io/LLM2Bio/#input-t03) | 4 | 233 |
| [T04](t04/) | Can a generalist model trace the boundaries of named cortical layers on expression maps? | [RGB composites and marker maps](https://code2bioinformatics.github.io/LLM2Bio/#input-t04) | 1 | 221 |
| [T05](t05/) | Which of four RNA profiles from the same slide matches a breast tumor image? | [H&E with four RNA candidates](https://code2bioinformatics.github.io/LLM2Bio/#input-t05) | 1 | 1,348 |
| [T06](t06/) | Can a generalist model identify islet cell types from 32 RNA markers when the four major hormone genes are hidden? | [Ungrouped marker table](https://code2bioinformatics.github.io/LLM2Bio/#input-t06) | 0 | 3,856 |
| [T07](t07/) | Where is a cell in its cycle given its RNA profile and eight phase references? | [Phase ring and 13 RNA features](https://code2bioinformatics.github.io/LLM2Bio/#input-t07) | 1 | 1,904 |
| [T08](t08/) | Can histology and nearby RNA distinguish tertiary lymphoid structures from ordinary lymphocyte aggregates? | [H&E and RNA at three spatial scales](https://code2bioinformatics.github.io/LLM2Bio/#input-t08) | 1 | 1,268 |
| [T09](t09/) | How well do early RNA profiles predict the monocyte fraction among a clone’s later monocytes and neutrophils? | [Early clone expression and detection](https://code2bioinformatics.github.io/LLM2Bio/#input-t09) | 0 | 1,196 |
| [T10](t10/) | Do RNA changes inferred from spliced expression and a population atlas point toward a terminal cell state? | [Spliced RNA for 16 genes and a coexpression atlas](https://code2bioinformatics.github.io/LLM2Bio/#input-t10) | 2 | 1,765 |
| [T11](t11/) | Which gene in each pair will vary more across cortical layers in other donors? | [Gene pairs with cortical landmarks](https://code2bioinformatics.github.io/LLM2Bio/#input-t11) | 3 | 410 |
| [T12](t12/) | Which genes show the strongest time dependence in a separate group of donors? | [Four-day curves and exact summaries](https://code2bioinformatics.github.io/LLM2Bio/#input-t12) | 3 | 1,918 |
| [T13](t13/) | Can a generalist model recognize where RNA molecules concentrate from dot maps and cell outlines? | [RNA dots and a schematic key](https://code2bioinformatics.github.io/LLM2Bio/#input-t13) | 3 | 349 |
| [T14](t14/) | Which cortical layer contains each marked spot given its local RNA values and the whole-section maps? | [Full section with local RNA values](https://code2bioinformatics.github.io/LLM2Bio/#input-t14) | 1 | 1,754 |
| [T15](t15/) | Which of four cortical sections were consecutive in the original series? | [Four anonymous marker sheets](https://code2bioinformatics.github.io/LLM2Bio/#input-t15) | 4 | 167 |
| [T16](t16/) | Which of two candidate layer maps agrees more closely with the hidden cortical annotation? | [Two candidate maps beside expression](https://code2bioinformatics.github.io/LLM2Bio/#input-t16) | 2 | 150 |
| [T17](t17/) | How well can a generalist model estimate relative expression of eight genes from breast tumor histology alone? | [Histology windows alone](https://code2bioinformatics.github.io/LLM2Bio/#input-t17) | 1 | 160 |
| [T18](t18/) | Can a generalist model reconstruct missing brain structures between 17 ordered atlas planes? | [Ordered planes and row intervals](https://code2bioinformatics.github.io/LLM2Bio/#input-t18) | 1 | 587 |
| [T19](t19/) | Can maps from days 2 and 20 recover spatial patterns on days 5, 10 and 15 after brain injury? | [Endpoint heatmaps and integer grids](https://code2bioinformatics.github.io/LLM2Bio/#input-t19) | 1 | 741 |
| [T20](t20/) | Can a generalist model recover the anatomical order of shuffled mouse brain sections from cell density alone? | [Shuffled section density sheets](https://code2bioinformatics.github.io/LLM2Bio/#input-t20) | 10 | 195 |
| [T21](t21/) | Given the total count for each target gene, how should a generalist model divide it among four cells? | [Guide maps, reference counts and bin totals](https://code2bioinformatics.github.io/LLM2Bio/#input-t21) | 6 | 15,886 |
| [T22](t22/) | Can a generalist model predict which cells have detectable RNA for four hidden genes without knowing any target totals? | [Guide maps and reference detection rates](https://code2bioinformatics.github.io/LLM2Bio/#input-t22) | 6 | 15,188 |
| [T23](t23/) | What proportions of four blood cell types produced each pooled RNA profile? | [Pooled marker counts and source means](https://code2bioinformatics.github.io/LLM2Bio/#input-t23) | 0 | 1,316 |
| [T24](t24/) | How well do a cell’s RNA profile and paired reference data predict its eight surface protein signals? | [RNA heatmaps and paired distributions](https://code2bioinformatics.github.io/LLM2Bio/#input-t24) | 2 | 3,437 |
| [T25](t25/) | Which of four shuffled antibody profiles belongs to each cell’s RNA record? | [Shuffled RNA and antibody rows](https://code2bioinformatics.github.io/LLM2Bio/#input-t25) | 0 | 2,458 |
| [T26](t26/) | Can chromatin accessibility reveal which groups of nuclei have higher RNA expression? | [Promoter and flank accessibility](https://code2bioinformatics.github.io/LLM2Bio/#input-t26) | 0 | 2,542 |
| [T27](t27/) | Can a generalist model recover missing expression differences between two conditions for the same donor and blood cell population? | [Anonymous expression differences](https://code2bioinformatics.github.io/LLM2Bio/#input-t27) | 0 | 1,326 |
| [T28](t28/) | Can a generalist model match the same expression response across four cell populations? | [Profile traces and sign strips](https://code2bioinformatics.github.io/LLM2Bio/#input-t28) | 4 | 3,834 |
| [T29](t29/) | What will a clone’s day-6 relatives express given RNA measurements from its day-2 cells? | [Early cells and a reference atlas](https://code2bioinformatics.github.io/LLM2Bio/#input-t29) | 4 | 2,052 |
| [T30](t30/) | Which tissue blocks have the strongest antibody signals given their RNA maps and tonsil histology? | [Registered histology and RNA maps](https://code2bioinformatics.github.io/LLM2Bio/#input-t30) | 2 | 1,092 |
| [T31](t31/) | Which of two cells will divide in the next hour given earlier microscopy and motion histories? | [Paired microscopy and motion histories](https://code2bioinformatics.github.io/LLM2Bio/#input-t31) | 1 | 511 |
| [T32](t32/) | What fraction of a cell’s division cycle has elapsed at the end of a two-hour microscopy sequence? | [Microscopy strips with radial summaries](https://code2bioinformatics.github.io/LLM2Bio/#input-t32) | 3 | 417 |
| [T33](t33/) | Which RNA sample in each pair was collected later, given a heatmap of early and day-2 references? | [Paired columns with stage references](https://code2bioinformatics.github.io/LLM2Bio/#input-t33) | 1 | 233 |
| [T34](t34/) | Can regional RNA maps predict the direction of expression change in corresponding tissue bands at the next stage? | [Spliced and unspliced RNA by region](https://code2bioinformatics.github.io/LLM2Bio/#input-t34) | 10 | 2,390 |
| [T35](t35/) | Which sorting events fall in the double-positive gate given marker counts at equal sequencing depth? | [Depth-matched marker counts](https://code2bioinformatics.github.io/LLM2Bio/#input-t35) | 0 | 796 |
| [T36](t36/) | Which orientation across a tonsil boundary gives the larger product of PD-L1 and PD-1 antibody signals? | [Twelve RNA maps, strip counts and aligned histology](https://code2bioinformatics.github.io/LLM2Bio/#input-t36) | 13 | 1,423 |
| [T37](t37/) | Can four hourly measurements predict two fluorescence signals in the same cell one and two hours later? | [Two-reporter time series](https://code2bioinformatics.github.io/LLM2Bio/#input-t37) | 0 | 898 |
| [T38](t38/) | Can RNA differences between neighboring brain regions predict which mass-spectral peaks rise or fall? | [RNA differences and paired ion examples](https://code2bioinformatics.github.io/LLM2Bio/#input-t38) | 0 | 6,461 |

## From examples to study scores

Each example illustrates one input. The [results table](../results-38.csv) pairs the model and comparison scores over the full evaluation for each task. The study register covers 143 conditions, with more than one condition for 25 tasks. The [methods](../../reports/METHODS.md) describe how these comparisons inform the task summaries and where the model and comparator used different information.

## Reusing the inputs

The input files are portable English editions of the research examples. We translated instructions where needed, removed local paths and execution instructions, and renamed the images. Numerical observations and image pixels are preserved. A few grouped sessions are represented by one page. Responses were recorded during the original experiments and are stored separately from the prompts.

Token counts use `o200k_base` on the English prompt file. The CSV also records the sum over the corresponding original text files. Images, chat wrappers, shared instructions outside those files, reasoning and responses are excluded. These figures describe the length of the prompt text. Image costs depend on the model and detail settings.

Use the [source credits](../../SOURCES.md) for dataset terms and provenance. The [machine-readable catalog](../../src/llm2bio/data/selected.json) includes file hashes, image sizes and the mapping between task numbers and source evidence IDs.
