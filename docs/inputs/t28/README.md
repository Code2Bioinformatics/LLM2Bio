# T28 · Expression signature matching

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t28) · [Data source](https://proceedings.neurips.cc/paper_files/paper/2024/hash/24c4d51f3ef48dd2dbab78243ecb26a1-Abstract-Datasets_and_Benchmarks_Track.html) · [Attribution](../../../SOURCES.md)

**Which expression signatures match across different cell types?**

Open Problems, 80 records · Image + table · Four independent quartets

## Profile traces and sign strips

1. **Prepare the data.** Use eight anonymous features selected on a reference subset. Give each negative log10 p-value the sign of its log fold change and round to two decimals.
2. **Build the input.** Show three source profiles, their mean and four shuffled candidates from a fourth population. Use asinh-scaled traces, sign strips and the original numerical values together.
3. **Request a prediction.** Assign W, X, Y and Z to rows 1–4 with no repeated candidates. Treat each quartet independently.
4. **Score the output.** Match to shared archive identifiers. Count correct individual assignments across 80 profiles in 20 quartets.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **3,834 text tokens** using `o200k_base`. The archived text for this example contains 3,795. Both counts exclude images and chat formatting.

[![Group 1](01.png)](01.png)

*Preview of 01.png · Group 1*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Group 1 | 1320 × 1160 |
| [02.png](02.png) | Group 2 | 1320 × 1160 |
| [03.png](03.png) | Group 3 | 1320 × 1160 |
| [04.png](04.png) | Group 4 | 1320 × 1160 |

<details>
<summary>Reveal the recorded model response</summary>

Group G01 · `G01,WZYX`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
G01,WZYX
G02,WZXY
G03,WYXZ
G04,WZXY
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Match accuracy ↑ | Value |
|:---|---:|
| Generalist model | 0.87500000 |
| Three-source mean | 0.88750000 |

Uses the average displayed source profile, 71 correct.

The features describe signed statistical significance. The task is matching measured responses across populations.

Selected retrospectively from 7 eligible conditions for this endpoint.

Run `llm2bio verify t28 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Connectivity Map (L1000)](https://doi.org/10.1016/j.cell.2017.10.049) · Context only

Connectivity Map ranks database signatures against a query. T28 matches anonymous profiles of eight signed significance scores one-to-one in quartets.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t28.json) · [Control evidence](../../../src/llm2bio/data/evidence/handbook-t28.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=30)
