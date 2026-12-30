# T12 · Temporally variable genes

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t12) · [Data source](https://doi.org/10.1038/s41467-020-14457-z) · [Attribution](../../../SOURCES.md)

**Which genes vary most over time in new donors?**

Cuomo, 96 genes · Image + table · 24 genes across three sheets

## Four-day curves and exact summaries

1. **Prepare the data.** Use 384 discovery cells per day from 32 donors. Normalize each cell to 10,000 counts and take log1p. Summarize mean, sample SD and detection at each of four days.
2. **Build the input.** Give each anonymous gene a green curve for centered expression in units of within-day variation and a purple curve for detection. Repeat all daily values in a table on a common scale.
3. **Request a prediction.** Estimate the strength of the time effect from 0 to 100 for every gene across the three pages. A transient peak can also score highly.
4. **Score the output.** Pool 12 cells per validation donor and day. Normalize, take log1p and subtract each donor’s four-day mean. Compare the 96 scores with the fraction of variance explained by day using Spearman’s ρ.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,918 text tokens** using `o200k_base`. The archived text for this example contains 1,889. Both counts exclude images and chat formatting.

[![Page X](01.png)](01.png)

*Preview of 01.png · Page X*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Page X | 1020 × 1598 |
| [02.png](02.png) | Page Y | 1020 × 1598 |
| [03.png](03.png) | Page Z | 1020 × 1598 |

<details>
<summary>Reveal the recorded model response</summary>

Page X · genes A–D · `[8.5,50.2,39.4,17.7]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{"X":[8.5,50.2,39.4,17.7,44.1,9.3,18.1,4.7],"Y":[16.2,67.1,33.6,61.9,13.3,19.5,16.7,3.8],"Z":[12.8,29.3,53.7,46.6,30.5,3.5,55.1,20.2]}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Spearman rho ↑ | Value |
|:---|---:|
| Generalist model | 0.85394143 |
| Cell-level eta squared | 0.85210255 |

Variance explained by day at the cell level.

The model saw discovery cells only. These results refer to the second gene panel.

Selected retrospectively from 10 eligible conditions for this endpoint.

Run `llm2bio verify t12 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[tradeSeq](https://doi.org/10.1038/s41467-020-14766-3) · Not run, adaptation needed

The count model requires individual observations. Daily means, standard deviations and detection rates cannot recover those counts.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t12.json) · [Control evidence](../../../src/llm2bio/data/evidence/t12.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=14)
