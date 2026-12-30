# T02 · Single-cell time ordering

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t02) · [Data source](https://doi.org/10.1038/s41467-020-14457-z) · [Attribution](../../../SOURCES.md)

**Can it order individual cells along endoderm differentiation?**

Cuomo iPSCs, 384 cells · Image + table · 48 cells on three sheets

## Marker traces with day references

1. **Prepare the data.** Convert detected expression to within-gene percentiles and keep zeros. Average the cell and 14 unlabeled neighbors for intensity. Compute detection in the query alone. Group 32 markers into four developmental programs.
2. **Build the input.** Show marker traces, intensity bars and detection bars for 16 cells per sheet. Put four labeled daily means from 32 separate discovery donors above the queries. Repeat module values as text. The trace runs across genes.
3. **Request a prediction.** Give each cell a progress score from 0 to 100. Use one scale across all sheets and allow ties.
4. **Score the output.** Pool 384 held-out cells from 32 donors. Compare scores with collection day using Kendall’s τ-b. Cross-day pairs were ordered correctly 94.79% of the time with half credit for ties.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,647 text tokens** using `o200k_base`. The archived text for this example contains 1,618. Both counts exclude images and chat formatting.

[![Page A](01.png)](01.png)

*Preview of 01.png · Page A*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Page A | 1824 × 1369 |
| [02.png](02.png) | Page B | 1824 × 1369 |
| [03.png](03.png) | Page C | 1824 × 1369 |

<details>
<summary>Reveal the recorded model response</summary>

Sheet A · first four cells · `[74,3,68,34]`

This is the model’s recorded answer for the example above. The study scores follow below.

```text
{
  "A": [74, 3, 68, 34, 60, 87, 63, 21, 30, 26, 99, 70, 100, 67, 34, 20],
  "B": [58, 1, 97, 74, 40, 99, 66, 29, 43, 39, 4, 3, 27, 66, 1, 3],
  "C": [64, 77, 99, 80, 5, 35, 5, 1, 59, 17, 84, 89, 1, 24, 99, 67]
}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Kendall tau-b ↑ | Value |
|:---|---:|
| Generalist model | 0.78413886 |
| HVG PC1 | 0.78513807 |

PC1 used highly variable genes and a 1,536-cell background.

Sampling day is a proxy for progress. The model saw day labels for the discovery cells and predicted progress for the unlabeled query cells. PC1 used more genes.

Selected retrospectively from 5 eligible conditions for this endpoint.

Run `llm2bio verify t02 --edition selected` to recompute both reported scores across the full evaluation from the saved evidence.

### Related published method

[Diffusion pseudotime (DPT)](https://doi.org/10.1038/nmeth.3971) · Local implementation

The selected reader saw summary profiles by day from 32 other donors. The original eight-feature DPT graph pooled query pages. The broader DPT analysis used 1,536 cells.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t02.json) · [Control evidence](../../../src/llm2bio/data/evidence/t02.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=4)
