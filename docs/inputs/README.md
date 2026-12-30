# Task tokenization

[Browse all formats](https://code2bioinformatics.github.io/LLM2Bio/#inputs) · [Illustrated guide](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf) · [All input descriptions](../task-tokenization.csv) · [All results](../results-38.csv)

Task tokenization is how we turn a biological measurement into a question that a generalist model can answer. A tissue can become a sequence of anonymous maps. A cell can become a row of marker values. The format also defines what stays hidden and how to read the answer.

**Choose a task below.** Each folder contains one English prompt, its numbered input images when needed, and a separate historical response. Each task page explains the preparation, visible references, output format, metric and comparison. There are 17 image-and-table examples, 12 image examples and 9 table examples. Every example includes written instructions. Values printed inside an image count as part of the image.

The interactive directory lets you search by task or dataset, filter by format and download all 38 inputs together. For one example, use its ZIP download in the example or run the first command below from the repository root. The second builds the full collection.

```bash
python scripts/pack_input.py t12
python scripts/pack_input.py all
```

| ID | Question | Selected input | PNGs | Text tokens |
|:---|:---|:---|---:|---:|
| [T01](t01/) | Can the model order five brain sections by time since injury? | [Density maps](https://code2bioinformatics.github.io/LLM2Bio/#input-t01) | 1 | 167 |
| [T02](t02/) | Can it order individual cells along endoderm differentiation? | [Marker traces with day references](https://code2bioinformatics.github.io/LLM2Bio/#input-t02) | 3 | 1,647 |
| [T03](t03/) | Can it align neighboring sections of human cortex? | [Four landmark maps per section](https://code2bioinformatics.github.io/LLM2Bio/#input-t03) | 4 | 233 |
| [T04](t04/) | Can it trace cortical layers across a tissue section? | [RGB composites and marker maps](https://code2bioinformatics.github.io/LLM2Bio/#input-t04) | 1 | 221 |
| [T05](t05/) | Which of four RNA profiles matches the tissue image? | [H&E with four RNA candidates](https://code2bioinformatics.github.io/LLM2Bio/#input-t05) | 1 | 1,348 |
| [T06](t06/) | Which of four endocrine cell types does each RNA profile represent? | [Ungrouped marker table](https://code2bioinformatics.github.io/LLM2Bio/#input-t06) | 0 | 3,856 |
| [T07](t07/) | Where is a cell in its cycle, based on RNA alone? | [Phase ring and 13 RNA features](https://code2bioinformatics.github.io/LLM2Bio/#input-t07) | 1 | 1,904 |
| [T08](t08/) | Which sites contain a tertiary lymphoid structure? | [H&E with three RNA radii](https://code2bioinformatics.github.io/LLM2Bio/#input-t08) | 1 | 1,268 |
| [T09](t09/) | What fraction of a clone’s later monocytes and neutrophils will be monocytes? | [Early clone expression and detection](https://code2bioinformatics.github.io/LLM2Bio/#input-t09) | 0 | 1,196 |
| [T10](t10/) | How closely do predicted RNA changes agree with a proxy for direction? | [Spliced RNA and a coexpression atlas](https://code2bioinformatics.github.io/LLM2Bio/#input-t10) | 2 | 1,765 |
| [T11](t11/) | Which gene in each pair varies more across cortical layers? | [Gene pairs with cortical landmarks](https://code2bioinformatics.github.io/LLM2Bio/#input-t11) | 3 | 410 |
| [T12](t12/) | Which genes vary most over time in new donors? | [Four-day curves and exact summaries](https://code2bioinformatics.github.io/LLM2Bio/#input-t12) | 3 | 1,918 |
| [T13](t13/) | Where do RNA molecules concentrate inside each cell? | [RNA dots and a schematic key](https://code2bioinformatics.github.io/LLM2Bio/#input-t13) | 3 | 349 |
| [T14](t14/) | Which layer contains the marked spot? | [Full section with local RNA values](https://code2bioinformatics.github.io/LLM2Bio/#input-t14) | 1 | 1,754 |
| [T15](t15/) | Which two pairs of sections were neighbors? | [Four anonymous marker sheets](https://code2bioinformatics.github.io/LLM2Bio/#input-t15) | 4 | 167 |
| [T16](t16/) | Which of two maps better matches the reference layers? | [Two candidate maps beside expression](https://code2bioinformatics.github.io/LLM2Bio/#input-t16) | 2 | 150 |
| [T17](t17/) | How do relative RNA levels vary across tissue images? | [Histology windows alone](https://code2bioinformatics.github.io/LLM2Bio/#input-t17) | 1 | 160 |
| [T18](t18/) | Can the model fill in missing planes between 17 ordered brain sections? | [Ordered planes and row intervals](https://code2bioinformatics.github.io/LLM2Bio/#input-t18) | 1 | 587 |
| [T19](t19/) | What do the spatial distributions look like on the missing days? | [Endpoint heatmaps and integer grids](https://code2bioinformatics.github.io/LLM2Bio/#input-t19) | 1 | 741 |
| [T20](t20/) | What is the anatomical order of the shuffled mouse brain sections? | [Shuffled section density sheets](https://code2bioinformatics.github.io/LLM2Bio/#input-t20) | 10 | 195 |
| [T21](t21/) | How should the four pooled gene counts be divided among the cells in each bin? | [Whole section, local fields and totals](https://code2bioinformatics.github.io/LLM2Bio/#input-t21) | 6 | 15,886 |
| [T22](t22/) | Which cells have at least one measured molecule of a hidden gene? | [Masked fields and detection references](https://code2bioinformatics.github.io/LLM2Bio/#input-t22) | 6 | 15,188 |
| [T23](t23/) | Which cell types contributed to a pooled sample, and in what proportions? | [Pooled marker counts and source means](https://code2bioinformatics.github.io/LLM2Bio/#input-t23) | 0 | 1,316 |
| [T24](t24/) | How well do RNA profiles predict eight surface protein signals? | [RNA heatmaps and paired distributions](https://code2bioinformatics.github.io/LLM2Bio/#input-t24) | 2 | 3,437 |
| [T25](t25/) | Which antibody profile belongs to the same cell as each RNA profile? | [Shuffled RNA and antibody rows](https://code2bioinformatics.github.io/LLM2Bio/#input-t25) | 0 | 2,458 |
| [T26](t26/) | Can chromatin accessibility predict the relative abundance of RNA? | [Promoter and flank accessibility](https://code2bioinformatics.github.io/LLM2Bio/#input-t26) | 0 | 2,542 |
| [T27](t27/) | How do expression changes differ between two blood cell types? | [Anonymous expression differences](https://code2bioinformatics.github.io/LLM2Bio/#input-t27) | 0 | 1,326 |
| [T28](t28/) | Which expression signatures match across different cell types? | [Profile traces and sign strips](https://code2bioinformatics.github.io/LLM2Bio/#input-t28) | 4 | 3,834 |
| [T29](t29/) | What will relatives of the day 2 cells express on day 6? | [Early cells and a reference atlas](https://code2bioinformatics.github.io/LLM2Bio/#input-t29) | 4 | 2,052 |
| [T30](t30/) | Can RNA and histology reveal where protein signals peak in a tonsil? | [Registered histology and RNA maps](https://code2bioinformatics.github.io/LLM2Bio/#input-t30) | 2 | 1,092 |
| [T31](t31/) | Which of two cell tracks will branch in the next hour? | [Paired microscopy and motion histories](https://code2bioinformatics.github.io/LLM2Bio/#input-t31) | 1 | 511 |
| [T32](t32/) | What fraction of a cell’s cycle has elapsed at the last visible frame? | [Microscopy strips with radial summaries](https://code2bioinformatics.github.io/LLM2Bio/#input-t32) | 3 | 417 |
| [T33](t33/) | Which of two paired RNA records was collected later? | [Paired columns with stage references](https://code2bioinformatics.github.io/LLM2Bio/#input-t33) | 1 | 233 |
| [T34](t34/) | How will spliced RNA levels change in each tissue band at the next stage? | [Spliced and unspliced RNA by region](https://code2bioinformatics.github.io/LLM2Bio/#input-t34) | 10 | 2,390 |
| [T35](t35/) | Which measured events came from the double-positive sorting gate? | [Depth-matched marker counts](https://code2bioinformatics.github.io/LLM2Bio/#input-t35) | 0 | 796 |
| [T36](t36/) | Which side of the tissue boundary has the stronger PD-L1 × PD-1 orientation? | [Twelve RNA maps and aligned histology](https://code2bioinformatics.github.io/LLM2Bio/#input-t36) | 13 | 1,423 |
| [T37](t37/) | What will two fluorescence reporters read one and two hours later? | [Two-reporter time series](https://code2bioinformatics.github.io/LLM2Bio/#input-t37) | 0 | 898 |
| [T38](t39/) | Which mass peaks rise or fall between neighboring brain regions? | [RNA differences and paired ion examples](https://code2bioinformatics.github.io/LLM2Bio/#input-t38) | 0 | 6,461 |

## What the selection means

Tasks follow gallery order. The last task, T38, uses study ID T39 in the manuscript and evidence files. We reviewed 143 recorded conditions for 38 endpoints. For T01–T33, we selected the best recorded value on each original endpoint across 126 eligible conditions in total. Seventeen designs were retained and sixteen were updated. The five additional studies use one defined evaluation per question. Repeated readings of the original T39 panel are averaged. T34 shows the first complete map reading, with the two later readings reported separately. A tie in T36 favors fewer assays.

These choices are retrospective. Different samples, targets, access to reference data and training procedures limit comparisons. A selected format can still lose to its control. A score describes the full evaluation for that task. It does not estimate the accuracy of one new prompt.

## Reuse and counts

The input files are portable English editions of the research examples. We translated instructions where needed, removed local paths and execution instructions, and renamed the images. Numerical observations and image pixels are preserved. A few grouped sessions are represented by one page. Responses were recorded during the original experiments. They are predictions and may contain errors.

Token counts use `o200k_base` on the English prompt file. The CSV also records the sum over the corresponding original text files. Images, chat wrappers, shared instructions outside those files, reasoning and responses are excluded. These figures describe example text length only. Image costs depend on the model and detail settings.

Use the [source credits](../../SOURCES.md) for dataset terms and provenance. The [machine-readable catalog](../../src/llm2bio/data/selected.json) includes file hashes and image sizes. The [23 executable examples](../../benchmarks/) and [33-task handbook](../LLM2Bio-33-Task-Handbook.pdf) describe earlier editions.
