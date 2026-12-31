# T32 · Cell cycle from microscopy

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t32) · [Data source](https://doi.org/10.5281/zenodo.14774038) · [Attribution](../../../SOURCES.md)

**What fraction of a cell’s division cycle has elapsed at the end of a two-hour microscopy sequence?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | 12 cells and six references | RPE1, 96 complete tracks |

## Microscopy strips with radial summaries

1. **Prepare the data.** Center 25 frames on the target nucleus at five-minute intervals. Standardize brightfield and nuclear H2B fluorescence frame by frame. Use a two-hour window ending at the query.
2. **Build the input.** Show six labeled examples, then five views per cell and a close-up. Add radial strips for all frames and summaries of nuclear area, peak signal and image texture on the same sheet.
3. **Request a prediction.** Estimate the percentage of each cell’s division-to-division cycle that has elapsed. Use a linear 0–100 scale with distinct endpoints.
4. **Score the output.** Use the complete annotated track to calculate elapsed time as a fraction of cycle length. Average absolute errors in percentage points over 96 tracks.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t32` from the repository root to package the input.

**417 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

Start with the instructions in prompt.txt. The preview opens on a query sheet. All reference sheets are included.

[![Cells 01–06](02.png)](02.png)

*Preview of 02.png · Cells 01–06*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Six references | 1460 × 1575 |
| [02.png](02.png) | Cells 01–06 | 1460 × 1575 |
| [03.png](03.png) | Cells 07–12 | 1460 × 1575 |

<details>
<summary>See the model response from the study</summary>

First four cells · percent · `[56,50,56,84]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
[56,50,56,84,39,65,33,60,36,63,32,34]
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | MAE (points) ↓ |
|:---|---:|
| Generalist model | 13.0395 |
| Extra Trees | 12.7098 |

An ensemble of extremely randomized trees learned from 262 labeled tracks.

Only complete tracks provide the full interval between divisions. This scale treats 0% and 100% as distinct endpoints, whereas the RNA phase task uses a circular scale.

Run `llm2bio verify t32` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[DeepCycle](https://doi.org/10.15252/msb.20209474) · Literature reference

DeepCycle estimates cyclic position. This task measures elapsed time between distinct divisions from five full views and radial summaries of 25 frames.

[Score evidence](../../../src/llm2bio/data/evidence/t32-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t32-control.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=34)
