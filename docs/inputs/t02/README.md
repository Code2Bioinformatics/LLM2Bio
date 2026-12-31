# T02 · Single-cell time ordering

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t02) · [Data source](https://doi.org/10.1038/s41467-020-14457-z) · [Attribution](../../../SOURCES.md)

**Can a generalist model order cells by developmental progress using marker profiles and daily reference averages?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 48 cells on three sheets | Cuomo iPSCs, 384 cells |

## Marker traces with day references

1. **Prepare the data.** Express each nonzero measurement as a within-gene percentile and keep zeros. Average the query cell and 14 unlabeled neighbors for intensity. Compute detection in the query alone. Group 32 markers into four developmental programs.
2. **Build the input.** Show traces across genes and bars for intensity and detection for 16 cells per sheet. Place four daily reference profiles from 32 other donors above them. Repeat the module values in a table.
3. **Request a prediction.** Give each cell a progress score from 0 to 100. Use one scale across all sheets and allow ties.
4. **Score the output.** Pool the 384 query cells from 32 held-out donors. Measure agreement between progress scores and collection days with Kendall’s τ-b.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t02` from the repository root to package the input.

**1,647 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Page A](01.png)](01.png)

*Preview of 01.png · Page A*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Page A | 1824 × 1369 |
| [02.png](02.png) | Page B | 1824 × 1369 |
| [03.png](03.png) | Page C | 1824 × 1369 |

<details>
<summary>See the model response from the study</summary>

Sheet A · first four cells · `[74,3,68,34]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{
  "A": [74, 3, 68, 34, 60, 87, 63, 21, 30, 26, 99, 70, 100, 67, 34, 20],
  "B": [58, 1, 97, 74, 40, 99, 66, 29, 43, 39, 4, 3, 27, 66, 1, 3],
  "C": [64, 77, 99, 80, 5, 35, 5, 1, 59, 17, 84, 89, 1, 24, 99, 67]
}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Kendall tau-b ↑ |
|:---|---:|
| Generalist model | 0.7841 |
| HVG PC1 | 0.7851 |

The control ranked cells by the first principal component of highly variable genes across 1,536 cells. An early-to-late marker contrast set its direction.

Sampling day approximates developmental progress. Marker intensities borrow information from neighboring cells, and the daily references supply stage labels.

Run `llm2bio verify t02` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Diffusion pseudotime (DPT)](https://doi.org/10.1038/nmeth.3971) · Local implementation

Diffusion pseudotime places cells on a graph. The generalist model saw four day-labeled profiles from 32 other donors alongside marker summaries for the query cells.

[Score evidence](../../../src/llm2bio/data/evidence/t02-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t02.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=4)
