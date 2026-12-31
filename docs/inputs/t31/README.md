# T31 · Cell division forecasting

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t31) · [Data source](https://doi.org/10.5281/zenodo.20186357) · [Attribution](../../../SOURCES.md)

**Which of two cells will divide in the next hour given earlier microscopy and motion histories?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | Three pairs from matched fields | LFCT U87, 60 pairs |

## Paired microscopy and motion histories

1. **Prepare the data.** Pair two tracks from the same field and time. Center phase-contrast and nuclear crops at −120, −60 and −15 min. Round positions to a two-pixel grid and keep nine observations through minute zero.
2. **Build the input.** Place A and B on consecutive rows. Add a wider field with trajectories, a distance plot and a table of motion and neighbor summaries inside the image. Hide all future frames.
3. **Request a prediction.** Estimate the probability from 0 to 1 that track A will divide during the next four 15-minute intervals. Exactly one track in each pair divides.
4. **Score the output.** Use the curated lineages to identify which track branched. Give half credit for a probability of 0.5 and average accuracy over 60 pairs.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t31` from the repository root to package the input.

**511 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Paired histories](01.png)](01.png)

*Preview of 01.png · Paired histories*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Paired histories | 1660 × 1754 |

<details>
<summary>See the model response from the study</summary>

Three probabilities for track A · `[0.94,0.63,0.22]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
[0.94, 0.63, 0.22]
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Pair accuracy ↑ |
|:---|---:|
| Generalist model | 0.8500 |
| Logistic regression | 0.6000 |

Logistic regression used motion features alone, training on the other fields and identifying the dividing cell in 36 of 60 pairs.

Images end 15 minutes before the cutoff. Motion extends through the cutoff. Pairing one dividing cell with one nondividing cell fixes the number of events.

Run `llm2bio verify t31` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Sequential Bayesian division-time prediction](https://doi.org/10.1038/srep32962) · Literature reference

The cited study models zebrafish cell shape. This task shows earlier microscopy and motion histories for paired U87 cells. The fitted logistic control uses motion alone.

[Score evidence](../../../src/llm2bio/data/evidence/t31-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t31-control.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=33)
