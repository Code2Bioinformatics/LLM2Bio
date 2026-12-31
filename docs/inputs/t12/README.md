# T12 · Temporally variable genes

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t12) · [Data source](https://doi.org/10.1038/s41467-020-14457-z) · [Attribution](../../../SOURCES.md)

**Which genes show the strongest time dependence in a separate group of donors?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 24 genes across three sheets | Cuomo, 96 genes |

## Four-day curves and exact summaries

1. **Prepare the data.** Use 384 discovery cells per day from 32 donors. Normalize each cell to 10,000 counts and take log1p. Summarize mean, sample SD and detection at each of four days.
2. **Build the input.** Draw each gene’s centered daily mean in green, scaled by the root mean square of its within-day standard deviations. Plot detection in purple. Show all daily values in a table.
3. **Request a prediction.** Score the expected strength of the time effect from 0 to 100 to one decimal place. Use a common scale across pages. A transient peak can also score highly.
4. **Score the output.** Pool 12 cells per validation donor and day. Normalize, take log1p and subtract each donor’s four-day mean. Compare the 96 scores with the fraction of variance explained by day using Spearman’s ρ.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t12` from the repository root to package the input.

**1,918 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Page X](01.png)](01.png)

*Preview of 01.png · Page X*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Page X | 1020 × 1598 |
| [02.png](02.png) | Page Y | 1020 × 1598 |
| [03.png](03.png) | Page Z | 1020 × 1598 |

<details>
<summary>See the model response from the study</summary>

Page X · genes A–D · `[8.5,50.2,39.4,17.7]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"X":[8.5,50.2,39.4,17.7,44.1,9.3,18.1,4.7],"Y":[16.2,67.1,33.6,61.9,13.3,19.5,16.7,3.8],"Z":[12.8,29.3,53.7,46.6,30.5,3.5,55.1,20.2]}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Spearman rho ↑ |
|:---|---:|
| Generalist model | 0.8539 |
| Cell-level eta squared | 0.8521 |

The control ranked genes by the fraction of single-cell expression variance explained by sampling day in the discovery cohort.

The model sees single-cell summaries from 32 discovery donors. The reference ranks genes using pooled data from 32 different donors.

Run `llm2bio verify t12` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[tradeSeq](https://doi.org/10.1038/s41467-020-14766-3) · Literature reference

tradeSeq models individual counts along a trajectory. This task shows only daily means, standard deviations and detection rates and uses sampling day as the reference.

[Score evidence](../../../src/llm2bio/data/evidence/t12-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t12.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=14)
