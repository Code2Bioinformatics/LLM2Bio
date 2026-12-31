# T34 · Regional RNA change

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t34) · [Data source](https://github.com/aristoteleo/spateo-viewer/tree/4b9552b7f1e67df5532104ab538a2a6a553ff83c/stviewer/assets/dataset) · [Attribution](../../../SOURCES.md)

**Can regional RNA maps predict the direction of expression change in corresponding tissue bands at the next stage?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | Six tissue bands and ten genes | Drosophila, 36 tissue bands |

## Spliced and unspliced RNA by region

1. **Prepare the data.** Divide each tissue into four bands by rank of 3D ellipsoidal radius. Pool early spliced (S) and unspliced (U) counts within each band. Compute A as log2(1 + 10,000 × S / spliced library size).
2. **Build the input.** Show one map per gene and the exact S, U and A values by tissue band. Include cell count, radius and library totals. Withhold all later observations.
3. **Request a prediction.** Predict ten signed changes in A per band using grades −2 to +2. Use magnitude cutoffs of 0.10 and 0.50 for small and large changes.
4. **Score the output.** Compare each vector of ten grades with the measured change in the corresponding tissue and radius rank. Average the 36 cosine similarities from the first complete reading of the maps.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t34` from the repository root to package the input.

**2,390 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
<summary>See the model response from the study</summary>

Band F01Q1 · signed changes · `[1,-1,-1,-1,-1,2,2,1,0,-2]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"page": "F01", "predictions": {"F01Q1": [1, -1, -1, -1, -1, 2, 2, 1, 0, -2], "F01Q2": [1, -1, -2, -1, 1, 1, 1, 0, 1, -2], "F01Q3": [2, 1, -1, 1, -1, -1, 2, 2, 2, -2], "F01Q4": [-2, -1, -2, -2, 0, 1, 1, -2, -2, -2], "F01Q5": [-1, -1, -1, -2, -1, 0, 1, -1, -1, -2], "F01Q6": [-1, -1, -2, -1, 1, -1, 1, -2, 1, -2]}}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Mean cosine ↑ |
|:---|---:|
| Generalist model | 0.3348 |
| U/S residual | 0.1831 |

The regional control estimated excess unspliced RNA in the early embryo and converted the residuals to signed grades.

The two stages come from different embryos. The target describes regional change without tracking individual cells. Two additional readings of the same maps averaged 0.2860.

Run `llm2bio verify t34` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[scVelo](https://doi.org/10.1038/s41587-020-0591-3) · Local kinetic fit

The paired control uses regional residuals. Separate scVelo fits gave a mean cosine of −0.1155 for a panel graph on the log scale and 0.3784 for velocities pooled from a 3D graph.

[Score evidence](../../../src/llm2bio/data/evidence/t34-model.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=36)
