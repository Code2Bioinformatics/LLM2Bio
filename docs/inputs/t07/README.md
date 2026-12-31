# T07 · Cell-cycle phase

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t07) · [Data source](https://pmc.ncbi.nlm.nih.gov/articles/PMC7197478/) · [Attribution](../../../SOURCES.md)

**Where is a cell in its cycle given its RNA profile and eight phase references?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 16 cells and 8 reference bins | FUCCI, 96 iPSCs |

## Phase ring and 13 RNA features

1. **Prepare the data.** Summarize 32 genes as five individual markers plus the mean and detection fraction of each of four eight-gene modules. Standardize the 13 features using the five other donors.
2. **Build the input.** Arrange eight phase averages clockwise on a ring. Pair each query heatmap row with its numerical values and the reference curves. Hide the fluorescence labels for the query cells.
3. **Request a prediction.** Predict a position from 0 to 1 turn for each cell. Positions near zero and one are neighbors.
4. **Score the output.** Measure the shorter arc between each prediction and its FUCCI fluorescence reference. Average the error in turns over 96 cells from six donors.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t07` from the repository root to package the input.

**1,904 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Phase reference and cells](01.png)](01.png)

*Preview of 01.png · Phase reference and cells*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Phase reference and cells | 1640 × 1579 |

<details>
<summary>See the model response from the study</summary>

Query 01 · turns · `01,0.421`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | Circular MAE ↓ |
|:---|---:|
| Generalist model | 0.1534 |
| Circular ridge | 0.1379 |

Circular ridge regression learned phase from labeled cells in other donors and predicted phase for each held-out donor.

The eight reference profiles supply phase labels. Phase wraps at one turn, so positions just below one and just above zero are close.

Run `llm2bio verify t07` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[peco](https://doi.org/10.1101/gr.247759.118) · Literature reference

peco estimates cell-cycle position from expression. Here the model saw 13 RNA features and eight phase averages from the other five donors in each evaluation.

[Score evidence](../../../src/llm2bio/data/evidence/t07-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t07.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=9)
