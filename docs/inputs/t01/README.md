# T01 · Section time ordering

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t01) · [Data source](https://doi.org/10.1126/science.abp9444) · [Attribution](../../../SOURCES.md)

**Can the model order five brain sections by time since injury?**

ARTISTA, 5 sections · Image · Five sections per shuffle

## Density maps

1. **Prepare the data.** Center each section separately with dorsal side up and the injured side on the right. Draw one point per cell at the same size and spatial scale. Remove dates, section names and expression.
2. **Build the input.** Place five anonymous sections A–E in a single strip. Density, tissue outline and the extent of the injury remain visible.
3. **Request a prediction.** Return all five letters once in one JSON order string, earliest to latest.
4. **Score the output.** Compare the whole string with the recorded order of days 2, 5, 10, 15 and 20. Average exact matches over three shuffles.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **167 text tokens** using `o200k_base`. The archived text for this example contains 230. Both counts exclude images and chat formatting.

[![Sections A–E](01.png)](01.png)

*Preview of 01.png · Sections A–E*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Sections A–E | 2160 × 424 |

<details>
<summary>Reveal the recorded model response</summary>

Full sequence · `{"order":"ECBAD"}`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{"order":"ECBAD"}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Exact order ↑ | Value |
|:---|---:|
| Generalist model | 1.00000000 |
| Count order | 1.00000000 |

A post hoc check sorted sections by total cell count.

All three shuffles used the same five sections. Total cell count alone also recovered this order.

Selected retrospectively from 4 eligible conditions for this endpoint.

Run `llm2bio verify t01 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Spectral seriation](https://doi.org/10.1137/s0097539795285771) · Local adaptation, different input

The selected reader saw density. The local spectral method used expression maps. Total count alone sorts the five sections.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t01.json) · [Control evidence](../../../src/llm2bio/data/evidence/t01.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=3)
