# T23 · Cell mixture proportions

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t23) · [Data source](https://doi.org/10.1038/ncomms14049) · [Attribution](../../../SOURCES.md)

**What proportions of four blood cell types produced each pooled RNA profile?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Table | 12 artificial blood pools | Zheng PBMCs, 120 pools |

## Pooled marker counts and source means

1. **Prepare the data.** Mix cells from four sorted populations. Sum raw UMI counts for 23 markers and retain the pool size. Estimate source means from 512 separate reference cells per population.
2. **Build the input.** Group markers by B cell, monocyte, helper T cell and natural killer cell. Place each source’s mean single-cell UMI counts above the pooled totals, keeping the column order fixed.
3. **Request a prediction.** Return four nonnegative amounts in B, M, T, N order per pool. A cell type may be absent.
4. **Score the output.** Normalize each row to fractions. Compute RMSE across the 120 pools and four sources against the recorded mixing fractions.

## Try the English example

Send [prompt.txt](prompt.txt). Keep the response and evaluation files separate. Run `python scripts/pack_input.py t23` from the repository root to package the input.

**1,316 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
<summary>See the model response from the study</summary>

Pool 01 · source amounts · `[2,0,15,3]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | Proportion RMSE ↓ |
|:---|---:|
| Generalist model | 0.0689 |
| Poisson with fixed n | 0.0852 |

The Poisson fit used the same rounded reference means and constrained the four source counts to sum to the known pool size.

These mixtures combine measured cells from four enriched libraries. Both methods know how many cells each pool contains.

Run `llm2bio verify t23` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[CIBERSORT](https://doi.org/10.1038/nmeth.3337) · Literature reference

CIBERSORT estimates mixture composition from expression signatures. These constructed pools have four sources, 23 markers and known sizes of 8 or 20 cells.

[Score evidence](../../../src/llm2bio/data/evidence/t23.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=25)
