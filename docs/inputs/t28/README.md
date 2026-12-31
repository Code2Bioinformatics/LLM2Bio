# T28 · Expression signature matching

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t28) · [Data source](https://proceedings.neurips.cc/paper_files/paper/2024/hash/24c4d51f3ef48dd2dbab78243ecb26a1-Abstract-Datasets_and_Benchmarks_Track.html) · [Attribution](../../../SOURCES.md)

**Can a generalist model match the same expression response across four cell populations?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | Four independent quartets | Open Problems, 80 records |

## Profile traces and sign strips

1. **Prepare the data.** Choose eight features on a reference subset and hide their names. Give each negative log10 p-value the sign of its log fold change and round to two decimals.
2. **Build the input.** For each record, show three source profiles and their mean. Add four shuffled candidates from a fourth population. Combine asinh-scaled traces, sign strips and the original numerical values.
3. **Request a prediction.** Assign W, X, Y and Z to rows 1–4 with no repeated candidates. Treat each quartet independently.
4. **Score the output.** Use the shared record identifiers to score individual assignments across 80 profiles in 20 quartets.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t28` from the repository root to package the input.

**3,834 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Group 1](01.png)](01.png)

*Preview of 01.png · Group 1*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Group 1 | 1320 × 1160 |
| [02.png](02.png) | Group 2 | 1320 × 1160 |
| [03.png](03.png) | Group 3 | 1320 × 1160 |
| [04.png](04.png) | Group 4 | 1320 × 1160 |

<details>
<summary>See the model response from the study</summary>

Group G01 · `G01,WZYX`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
G01,WZYX
G02,WZXY
G03,WYXZ
G04,WZXY
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Match accuracy ↑ |
|:---|---:|
| Generalist model | 0.8750 |
| Three-source mean | 0.8875 |

Matching by the mean profile of the three source populations recovered 71 of 80 assignments.

The features encode the sign and statistical significance of a response. Their magnitude also depends on measurement uncertainty.

Run `llm2bio verify t28` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Connectivity Map (L1000)](https://doi.org/10.1016/j.cell.2017.10.049) · Literature reference

Connectivity Map ranks database signatures against a query. This task requires one-to-one matching of eight-feature signatures within quartets.

[Score evidence](../../../src/llm2bio/data/evidence/t28-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t28-control.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=30)
