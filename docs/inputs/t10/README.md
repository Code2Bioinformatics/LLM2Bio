# T10 · RNA velocity direction

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t10) · [Data source](https://doi.org/10.1038/s41587-020-0591-3) · [Attribution](../../../SOURCES.md)

**How closely do predicted RNA changes agree with a proxy for direction?**

Pancreas, 145 cells · Image + table · 25 cells on this page

## Spliced RNA and a coexpression atlas

1. **Prepare the data.** Express locally averaged spliced counts relative to each gene’s library mean, set to 100. Keep eight target genes and eight contextual markers. Reserve 3,392 other cells for the background.
2. **Build the input.** Show query rows, gene distributions and coexpression plots with query cells highlighted. The text repeats all 16 spliced values. This selected design uses no unspliced counts.
3. **Request a prediction.** Give eight signed grades from −2 to +2 per cell, in target order from Gcg to Syt13. Zero means stable or uncertain.
4. **Score the output.** Compare each eight-dimensional vector with expression displacement toward a terminal neighborhood. Average cosine similarity over the same 145 pancreas cells.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,765 text tokens** using `o200k_base`. The archived text for this example contains 1,738. Both counts exclude images and chat formatting.

[![Spliced RNA](01.png)](01.png)

*Preview of 01.png · Spliced RNA*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Spliced RNA | 1816 × 1321 |
| [02.png](02.png) | Coexpression atlas | 1840 × 1224 |

<details>
<summary>Reveal the recorded model response</summary>

Query 01 · eight signed grades · `Q01,0,1,1,2,0,1,0,1`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
Q01,0,1,1,2,0,1,0,1
Q02,0,1,-1,2,0,2,0,0
Q03,0,0,1,2,-1,2,1,2
Q04,0,1,-2,1,-1,1,0,-1
Q05,0,1,-1,2,-1,1,0,0
Q06,1,0,1,2,-1,1,0,1
Q07,2,0,1,2,0,1,0,1
Q08,0,1,-1,1,-1,2,-1,-2
Q09,0,1,-1,2,-1,1,-1,-1
Q10,0,1,-1,2,-1,1,0,0
Q11,0,1,-2,1,0,2,-1,-1
Q12,1,0,1,2,0,1,1,1
Q13,0,0,-1,2,0,2,0,1
Q14,0,1,-1,2,-1,2,-1,1
Q15,0,1,0,2,-1,2,1,0
Q16,0,1,0,2,-1,2,-1,0
Q17,1,0,-1,2,-1,2,0,1
Q18,0,1,0,2,-1,2,1,0
Q19,1,0,1,2,-1,1,0,1
Q20,0,1,-1,1,-1,1,0,-1
Q21,0,0,1,2,-1,2,1,2
Q22,1,0,0,2,-2,1,-1,1
Q23,1,0,0,2,-1,2,-1,2
Q24,0,1,-1,1,-1,2,0,-2
Q25,0,1,1,2,-1,1,0,1
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Mean cosine ↑ | Value |
|:---|---:|
| Generalist model | 0.44704108 |
| Same-page scVelo | 0.17759137 |

Official scVelo 0.3.4, deterministic mode, same page.

This is a directional proxy. The reader received an extra population atlas. The archived scVelo control used the original on-page data.

Selected retrospectively from 8 eligible conditions for this endpoint.

Run `llm2bio verify t10 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[scVelo (deterministic)](https://doi.org/10.1038/s41587-020-0591-3) · Local implementation, deterministic mode

Local deterministic scVelo estimates steady-state residuals. The selected reader used named spliced RNA and a same-library atlas. Neither method observed actual futures.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t10.json) · [Control evidence](../../../src/llm2bio/data/evidence/handbook-t10.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=12)
