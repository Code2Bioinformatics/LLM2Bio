# T16 · Segmentation quality control

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t16) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Which of two candidate layer maps agrees more closely with the hidden cortical annotation?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | Two independent comparisons | DLPFC, 16 comparisons |

## Two candidate maps beside expression

1. **Prepare the data.** Smooth log-normalized spot values at 1.15 spot spacings and stretch channels between the 1st and 99th percentiles. Generate two candidates by smoothly displacing annotated regions.
2. **Build the input.** Place the PC1–3 and MBP–CUX2–PCP4 RGB composites above candidate layer maps A and B. Use consistent colors across maps and hide the original annotation.
3. **Request a prediction.** Choose A or B in each image based on the agreement with expression and tissue anatomy.
4. **Score the output.** Score the choice against the candidate with the higher adjusted Rand index relative to expert layers. Report accuracy over 16 comparisons.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t16` from the repository root to package the input.

**150 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![First comparison](01.png)](01.png)

*Preview of 01.png · First comparison*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | First comparison | 1250 × 1290 |
| [02.png](02.png) | Second comparison | 1250 × 1290 |

<details>
<summary>See the model response from the study</summary>

Two comparisons · `["A","A"]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
["A","A"]
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Pair accuracy ↑ |
|:---|---:|
| Generalist model | 0.8125 |
| Smoothness | 0.5000 |

The smoother candidate agreed better with the annotation in exactly eight of 16 comparisons by design.

Each candidate is a synthetic distortion of an annotated map. The score measures discrimination between these paired errors, whose frequency in real segmentation pipelines is unknown.

Run `llm2bio verify t16` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[SACCELERATOR](https://doi.org/10.1038/s41592-026-03194-8) · Literature reference

SACCELERATOR evaluates spatial clustering with several metrics. This task asks for a choice between two distorted maps with similar smoothness.

[Score evidence](../../../src/llm2bio/data/evidence/t16.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=18)
