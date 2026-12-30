# T29 · Clonal RNA prediction

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t29) · [Data source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7608074/) · [Attribution](../../../SOURCES.md)

**What will relatives of the day 2 cells express on day 6?**

LARRY, 96 clones · Image + table · 12 query clones

## Early cells and a reference atlas

1. **Prepare the data.** Apply log1p to normalized expression per cell, average by clone and gene, multiply by 1,000 and round. Retain the number of day-2 cells. Reserve 664 separate clones for reference.
2. **Build the input.** Show individual early cells in two aligned heatmaps of 32 genes. Add their nonzero values and two panels summarizing the day-6 outcomes of development clones. Hide later query measurements.
3. **Request a prediction.** Predict eight mean day-6 expression values per query clone, rounded to integers. Include all sampled relatives regardless of later cell type.
4. **Score the output.** Compare with barcode-linked means for 96 clones. Compute 1 − SSE / SSE of the gene-specific development means. Zero means no improvement over those means.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **2,052 text tokens** using `o200k_base`. The archived text for this example contains 2,017. Both counts exclude images and chat formatting.

[![Core genes](01.png)](01.png)

*Preview of 01.png · Core genes*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Core genes | 1728 × 1337 |
| [02.png](02.png) | Core reference | 1780 × 1509 |
| [03.png](03.png) | Extra genes | 1728 × 1337 |
| [04.png](04.png) | Extra reference | 1780 × 1509 |

<details>
<summary>Reveal the recorded model response</summary>

First clone · eight means · `184,459,720,229,114,371,1870,562`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
184,459,720,229,114,371,1870,562
280,698,886,241,177,508,1245,706
205,440,939,263,132,612,434,810
315,827,574,163,214,384,383,534
189,417,673,238,106,369,2480,559
15,39,171,83,9,82,502,129
211,502,949,273,155,698,308,874
83,195,708,223,54,369,1785,530
325,882,610,151,270,436,214,574
168,343,1035,282,110,695,336,890
16,43,178,72,12,114,267,149
194,425,859,234,144,595,264,761
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| SSE reduction ↑ | Value |
|:---|---:|
| Generalist model | 0.15938642 |
| Ridge regression | 0.09393980 |

Supervised multi-output model using early expression and size.

Later measurements come from other cells in the same clone. Several groups in the reference panels overlap.

Selected retrospectively from 3 eligible conditions for this endpoint.

Run `llm2bio verify t29 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[PRESCIENT](https://doi.org/10.1038/s41467-021-23518-w) · Not run, adaptation needed

PRESCIENT models cell-state trajectories. The selected reader uses 32 early genes and summaries from 664 development clones to estimate eight day-6 clone means.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t29.json) · [Control evidence](../../../src/llm2bio/data/evidence/handbook-t29.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=31)
