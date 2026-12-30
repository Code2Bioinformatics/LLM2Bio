# T34 · Regional RNA change

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t34) · [Data source](https://github.com/aristoteleo/spateo-viewer/tree/4b9552b7f1e67df5532104ab538a2a6a553ff83c/stviewer/assets/dataset) · [Attribution](../../../SOURCES.md)

**How will spliced RNA levels change in each tissue band at the next stage?**

Drosophila, 36 tissue bands · Image + table · Six tissue bands and ten genes

## Spliced and unspliced RNA by region

1. **Prepare the data.** Divide each tissue into four bands by rank of 3D ellipsoidal radius. Pool early spliced (S) and unspliced (U) counts within each band. Compute A as log2(1 + 10,000 × S / spliced library size).
2. **Build the input.** Show one map per gene and the exact S, U and A values by tissue band. Include cell count, radius and library totals. Withhold all later observations.
3. **Request a prediction.** Predict ten signed changes in A per band using grades −2 to +2. Use magnitude cutoffs of 0.10 and 0.50 for small and large changes.
4. **Score the output.** Compare with later changes for the same tissue and radius rank using vector cosine. Average the 36 band cosines in the first full map reading.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **2,390 text tokens** using `o200k_base`. The archived text for this example contains 2,372. Both counts exclude images and chat formatting.

[![lola](01.png)](01.png)

*Preview of 01.png · lola*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | lola | 1800 × 1344 |
| [02.png](02.png) | mtd | 1800 × 1344 |
| [03.png](03.png) | Obp99a | 1800 × 1344 |
| [04.png](04.png) | HmgD | 1800 × 1344 |
| [05.png](05.png) | Jupiter | 1800 × 1344 |
| [06.png](06.png) | Bsg | 1800 × 1344 |
| [07.png](07.png) | Rbfox1 | 1800 × 1344 |
| [08.png](08.png) | ed | 1800 × 1344 |
| [09.png](09.png) | pum | 1800 × 1344 |
| [10.png](10.png) | Cys | 1800 × 1344 |

<details>
<summary>Reveal the recorded model response</summary>

Band F01Q1 · signed changes · `[1,-1,-1,-1,-1,2,2,1,0,-2]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{"page": "F01", "predictions": {"F01Q1": [1, -1, -1, -1, -1, 2, 2, 1, 0, -2], "F01Q2": [1, -1, -2, -1, 1, 1, 1, 0, 1, -2], "F01Q3": [2, 1, -1, 1, -1, -1, 2, 2, 2, -2], "F01Q4": [-2, -1, -2, -2, 0, 1, 1, -2, -2, -2], "F01Q5": [-1, -1, -1, -2, -1, 0, 1, -1, -1, -2], "F01Q6": [-1, -1, -2, -1, 1, -1, 1, -2, 1, -2]}}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Mean cosine ↑ | Value |
|:---|---:|
| Generalist model | 0.33481259 |
| U/S residual | 0.18308670 |

The control estimates excess unspliced RNA from the early specimen and returns signed grades.

The two stages come from different embryos. The target is regional RNA change. Two fresh readings of the same map design averaged 0.2860.

The first complete map reading had the highest recorded score. The two later readings are reported separately as a repeatability check.

Run `llm2bio verify t34 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[scVelo](https://doi.org/10.1038/s41587-020-0591-3) · Local kinetic fit

The panel graph scored −0.1155 on the log scale. Pooled velocities from a 3D graph scored 0.3784.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t34.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=36)
