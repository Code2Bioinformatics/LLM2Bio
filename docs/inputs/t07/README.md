# T07 · Cell-cycle phase

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t07) · [Data source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7197478/) · [Attribution](../../../SOURCES.md)

**Where is a cell in its cycle, based on RNA alone?**

FUCCI, 96 iPSCs · Image + table · 16 cells and 8 reference bins

## Phase ring and 13 RNA features

1. **Prepare the data.** From 32 genes, retain five individual markers and the means and detection fractions of four eight-gene modules. Standardize the 13 features using the five other donors.
2. **Build the input.** Arrange the eight donor-derived phase averages on a clockwise ring. Pair each heatmap row with its exact values and reference curves. Each query provides RNA measurements with the fluorescence labels held out.
3. **Request a prediction.** Predict a position from 0 to 1 turn for each cell. Positions near zero and one are neighbors.
4. **Score the output.** Compare with FUCCI fluorescence in 96 held-out cells. Average the shorter of the two arcs separating each prediction and its reference.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,904 text tokens** using `o200k_base`. The archived text for this example contains 1,949. Both counts exclude images and chat formatting.

[![Phase reference and cells](01.png)](01.png)

*Preview of 01.png · Phase reference and cells*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Phase reference and cells | 1640 × 1579 |

<details>
<summary>Reveal the recorded model response</summary>

Query 01 · turns · `01,0.421`

This is the model’s recorded answer for the example above. The study scores follow below.

```text
01,0.421
02,0.347
03,0.457
04,0.486
05,0.694
06,0.552
07,0.397
08,0.469
09,0.507
10,0.438
11,0.201
12,0.163
13,0.168
14,0.464
15,0.363
16,0.216
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Circular MAE ↓ | Value |
|:---|---:|
| Generalist model | 0.15335838 |
| Circular ridge | 0.13788686 |

A supervised model evaluated on held-out donors.

The reference profiles carry phase labels. A quarter-turn error corresponds to one fourth of a cycle.

Selected retrospectively from 4 eligible conditions for this endpoint.

Run `llm2bio verify t07 --edition selected` to recompute both reported scores across the full evaluation from the saved evidence.

### Related published method

[peco](https://doi.org/10.1101/gr.247759.118) · Literature reference, adaptation required for local evaluation

The 96-cell test spans six donors. The selected display includes eight phase summaries from other donors. The 144-cell, five-gene transfer test is separate.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t07.json) · [Control evidence](../../../src/llm2bio/data/evidence/t07.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=9)
