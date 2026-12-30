# T32 · Cell cycle from microscopy

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t32) · [Data source](https://doi.org/10.5281/zenodo.14774038) · [Attribution](../../../SOURCES.md)

**What fraction of a cell’s cycle has elapsed at the last visible frame?**

RPE1, 96 complete tracks · Image · 12 cells and six references

## Microscopy strips with radial summaries

1. **Prepare the data.** Center 25 frames on the target nucleus at five-minute intervals. Standardize brightfield and nuclear H2B fluorescence frame by frame. Use a two-hour window ending at the query.
2. **Build the input.** Show six labeled examples, then five views per cell and a close-up. Add radial strips for all frames and summaries of nuclear area, peak signal and image texture on the same sheet.
3. **Request a prediction.** Estimate the percentage of each cell’s division-to-division cycle that has elapsed. Use a linear 0–100 scale with distinct endpoints.
4. **Score the output.** Use the complete annotated track to calculate elapsed time as a fraction of cycle length. Average absolute errors in percentage points over 96 tracks.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **417 text tokens** using `o200k_base`. The archived text for this example contains 435. Both counts exclude images and chat formatting.

Start with the instructions in prompt.txt. The preview opens on a query sheet. All reference sheets are included.

[![Cells 01–06](02.png)](02.png)

*Preview of 02.png · Cells 01–06*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Six references | 1460 × 1575 |
| [02.png](02.png) | Cells 01–06 | 1460 × 1575 |
| [03.png](03.png) | Cells 07–12 | 1460 × 1575 |

<details>
<summary>Reveal the recorded model response</summary>

First four cells · percent · `[56,50,56,84]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
[56,50,56,84,39,65,33,60,36,63,32,34]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| MAE (points) ↓ | Value |
|:---|---:|
| Generalist model | 13.03948477 |
| Extra Trees | 12.70975606 |

Extremely randomized trees trained on 262 tracks.

Only completed cycles were evaluated. This endpoint differs from the circular phase in T07.

Selected retrospectively from 4 eligible conditions for this endpoint.

Run `llm2bio verify t32 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[DeepCycle](https://doi.org/10.15252/msb.20209474) · Not run, adaptation needed

DeepCycle estimates cyclic position. T32 estimates elapsed time between divisions with distinct endpoints, using a 25-frame history and five full views.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t32.json) · [Control evidence](../../../src/llm2bio/data/evidence/handbook-t32.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=34)
