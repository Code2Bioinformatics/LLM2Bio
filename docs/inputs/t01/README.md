# T01 · Section time ordering

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t01) · [Data source](https://doi.org/10.1126/science.abp9444) · [Attribution](../../../SOURCES.md)

**Can a generalist model order five axolotl brain sections by time since injury from cell positions alone?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | Five sections per shuffle | ARTISTA, 5 sections |

## Cell-density maps without gene labels

1. **Prepare the data.** Center each section separately with the dorsal side up and the injured side on the right. Draw one point per cell at a fixed size and spatial scale. Omit dates, section names and expression values.
2. **Build the input.** Show the five sections in a single strip labeled A–E. Each dot marks one cell, so both local density and tissue outline remain visible.
3. **Request a prediction.** Return a JSON object with the key “order” and a five-letter sequence from earliest to latest. Use each letter once.
4. **Score the output.** Compare the whole string with the recorded order of days 2, 5, 10, 15 and 20. Average exact matches over three shuffles.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t01` from the repository root to package the input.

**167 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Sections A–E](01.png)](01.png)

*Preview of 01.png · Sections A–E*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Sections A–E | 2160 × 424 |

<details>
<summary>See the model response from the study</summary>

Full sequence · `{"order":"ECBAD"}`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"order":"ECBAD"}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Exact order ↑ |
|:---|---:|
| Generalist model | 1.0000 |
| Count order | 1.0000 |

In an exploratory control, sorting the sections from fewest to most cells recovered the full sequence.

The three shuffles reuse the same five sections, one per day. Cell count alone recovers the order, so the score cannot isolate recognition of regeneration.

Run `llm2bio verify t01` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Spectral seriation](https://doi.org/10.1137/s0097539795285771) · Local adaptation, different input

Spectral seriation used expression maps. The generalist model saw only cell positions, which also reveal tissue shape and density.

[Score evidence](../../../src/llm2bio/data/evidence/t01-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t01.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=3)
