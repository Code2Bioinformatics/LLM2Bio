# T23 · Cell mixture proportions

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t23) · [Data source](https://doi.org/10.1038/ncomms14049) · [Attribution](../../../SOURCES.md)

**Which cell types contributed to a pooled sample, and in what proportions?**

Zheng PBMCs, 120 pools · Table · 12 artificial blood pools

## Pooled marker counts and source means

1. **Prepare the data.** Mix cells from four sorted populations. Sum raw UMI counts for 23 markers and retain the pool size. Estimate source means from 512 separate reference cells per population.
2. **Build the input.** Group marker columns by B cell, monocyte, helper T cell and NK cell. Put mean single-cell UMI above the pooled totals, keeping the same column order.
3. **Request a prediction.** Return four nonnegative amounts in B, M, T, N order per pool. A cell type may be absent.
4. **Score the output.** Normalize each row to fractions. Compute RMSE across the 120 pools and four sources against the recorded mixing fractions.

## Try the example

Send [prompt.txt](prompt.txt). Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,316 text tokens** using `o200k_base`. The archived text for this example contains 1,401. Both counts exclude images and chat formatting.

**Query table excerpt** · The full table is in the prompt.

| ID | n | CD79A | MS4A1 | CD79B | CD74 | CD37 |
|---|---|---|---|---|---|---|
| 01 | 20 | 8 | 0 | 3 | 60 | 19 |
| 02 | 8 | 11 | 1 | 2 | 54 | 9 |
| 03 | 20 | 15 | 8 | 14 | 154 | 25 |
| 04 | 8 | 2 | 0 | 4 | 45 | 11 |
| 05 | 8 | 0 | 0 | 1 | 108 | 9 |
| 06 | 20 | 40 | 15 | 29 | 195 | 41 |

<details>
<summary>Reveal the recorded model response</summary>

Pool 01 · source amounts · `[2,0,15,3]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
[
  [2,0,15,3],
  [1,4,1,2],
  [6,7,1,6],
  [1,3,3,1],
  [0,5,2,1],
  [9,2,7,2],
  [1,7,0,0],
  [2,13,4,1],
  [1,5,1,1],
  [4,4,0,0],
  [4,1,1,2],
  [5,2,1,0]
]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Proportion RMSE ↓ | Value |
|:---|---:|
| Generalist model | 0.06892024 |
| Poisson with fixed n | 0.08522330 |

The Poisson model also knew the exact pool size.

These are constructed mixtures. Both the prompt and the Poisson comparison have access to pool size.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t23 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[CIBERSORT](https://doi.org/10.1038/nmeth.3337) · Not run, adaptation needed

CIBERSORT estimates mixture composition from expression signatures. The local pools have four sources, 23 markers and known sizes of 8 or 20 cells.

[Score evidence](../../../src/llm2bio/data/evidence/t23.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=25)
