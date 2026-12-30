# T31 · Cell division forecasting

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t31) · [Data source](https://doi.org/10.5281/zenodo.20186357) · [Attribution](../../../SOURCES.md)

**Which of two cell tracks will branch in the next hour?**

LFCT U87, 60 pairs · Image · Three pairs from matched fields

## Paired microscopy and motion histories

1. **Prepare the data.** Pair two tracks from the same field and time. Center phase-contrast and nuclear crops at −120, −60 and −15 min. Round positions to a two-pixel grid and keep nine observations through minute zero.
2. **Build the input.** Place A and B on consecutive rows. Add a wider field with trajectories, a distance plot and a table of motion and neighbor summaries inside the image. Hide all future frames.
3. **Request a prediction.** Estimate the probability from 0 to 1 that A is the one track that will branch in the next four 15-minute intervals.
4. **Score the output.** Use the curated lineages to identify which track branched. Give half credit for 0.5 and average across 60 pairs.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **511 text tokens** using `o200k_base`. The archived text for this example contains 526. Both counts exclude images and chat formatting.

[![Paired histories](01.png)](01.png)

*Preview of 01.png · Paired histories*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Paired histories | 1660 × 1754 |

<details>
<summary>Reveal the recorded model response</summary>

Three probabilities for track A · `[0.94,0.63,0.22]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
[0.94, 0.63, 0.22]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Pair accuracy ↑ | Value |
|:---|---:|
| Generalist model | 0.85000000 |
| Logistic regression | 0.60000000 |

Logistic regression on the other fields, 36 correct.

Images end 15 minutes before cutoff. Motion extends through cutoff. The logistic comparison used motion alone.

Selected retrospectively from 5 eligible conditions for this endpoint.

Run `llm2bio verify t31 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Sequential Bayesian division-time prediction](https://doi.org/10.1038/srep32962) · Context only

The cited study models zebrafish cell shape. The selected U87 reader sees microscopy before the cutoff and past motion. The existing fitted comparator sees motion alone.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t31.json) · [Control evidence](../../../src/llm2bio/data/evidence/handbook-t31.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=33)
