# T10 · RNA velocity direction

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t10) · [Data source](https://doi.org/10.1038/s41587-020-0591-3) · [Attribution](../../../SOURCES.md)

**Do RNA changes inferred from spliced expression and a population atlas point toward a terminal cell state?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 25 cells on this page | Pancreas, 145 cells |

## Spliced RNA for 16 genes and a coexpression atlas

1. **Prepare the data.** Scale locally averaged spliced counts so each gene’s library mean is 100. Include eight target genes and eight contextual markers. Build the atlas from 3,392 other cells in the same library.
2. **Build the input.** Show spliced RNA for 16 genes as a cell-by-gene image and a table. Highlight the queries on coexpression plots against the reference population. Withhold unspliced counts from the model.
3. **Request a prediction.** Give eight signed grades from −2 to +2 per cell, in target order from Gcg to Syt13. Zero means stable or uncertain.
4. **Score the output.** For each of 145 pancreatic cells, compare the eight signed grades with the expression displacement toward a nearby terminal population. Average the cosine similarities.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t10` from the repository root to package the input.

**1,765 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Spliced RNA](01.png)](01.png)

*Preview of 01.png · Spliced RNA*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Spliced RNA | 1816 × 1321 |
| [02.png](02.png) | Coexpression atlas | 1840 × 1224 |

<details>
<summary>See the model response from the study</summary>

Query 01 · eight signed grades · `Q01,0,1,1,2,0,1,0,1`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | Mean cosine ↑ |
|:---|---:|
| Generalist model | 0.4470 |
| Page-wise scVelo | 0.1776 |

Deterministic scVelo used rounded spliced and unspliced values for eight genes on each page.

The two methods received different inputs. The target is a direction inferred from other cells in the same snapshot. No later measurement of the query cell establishes its actual velocity.

Run `llm2bio verify t10` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[scVelo (deterministic)](https://doi.org/10.1038/s41587-020-0591-3) · Local package run

Both methods scored the same 145 cells. The generalist model saw six pages of spliced RNA for 16 named genes and an atlas of 3,392 other cells. Deterministic scVelo fitted eight genes separately on each of four pages using rounded spliced and unspliced values.

[Score evidence](../../../src/llm2bio/data/evidence/t10-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t10-control.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=12)
