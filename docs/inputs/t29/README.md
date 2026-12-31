# T29 · Clonal RNA prediction

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t29) · [Data source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7608074/) · [Attribution](../../../SOURCES.md)

**What will a clone’s day-6 relatives express given RNA measurements from its day-2 cells?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 12 query clones | LARRY, 96 clones |

## Early cells and a reference atlas

1. **Prepare the data.** Apply log1p to normalized expression in each cell. Average the transformed values by clone and gene, multiply by 1,000 and round. Keep the day-2 cell count and set aside 664 separate reference clones.
2. **Build the input.** Show individual early cells in two aligned heatmaps of 32 genes. Add a table of nonzero values and two panels summarizing day-6 outcomes in the reference clones. Hide later query measurements.
3. **Request a prediction.** Predict eight mean day-6 expression values per query clone, rounded to integers. Include all sampled relatives regardless of later cell type.
4. **Score the output.** Compare predictions with barcode-linked means for 96 clones. Divide total squared error by the error from predicting each gene’s reference mean, then subtract that ratio from one.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t29` from the repository root to package the input.

**2,052 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Core genes](01.png)](01.png)

*Preview of 01.png · Core genes*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Core genes | 1728 × 1337 |
| [02.png](02.png) | Core reference | 1780 × 1509 |
| [03.png](03.png) | Extra genes | 1728 × 1337 |
| [04.png](04.png) | Extra reference | 1780 × 1509 |

<details>
<summary>See the model response from the study</summary>

First clone · eight means · `184,459,720,229,114,371,1870,562`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | SSE reduction ↑ |
|:---|---:|
| Generalist model | 0.1594 |
| Ridge regression | 0.0939 |

Multi-output ridge regression used early expression and clone size to predict later expression.

Day-2 and day-6 measurements come from different cells in the same clone. Some groups in the reference panels overlap.

Run `llm2bio verify t29` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[PRESCIENT](https://doi.org/10.1038/s41467-021-23518-w) · Literature reference

PRESCIENT models cell-state trajectories. This task uses 32 early genes and summaries from 664 reference clones to estimate eight day-6 clone means.

[Score evidence](../../../src/llm2bio/data/evidence/t29-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t29-control.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=31)
