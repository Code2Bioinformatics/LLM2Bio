# T16 · Segmentation quality control

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t16) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Which of two maps better matches the reference layers?**

DLPFC, 16 comparisons · Image · Two independent comparisons

## Two candidate maps beside expression

1. **Prepare the data.** Smooth log-normalized spot values at 1.15 spot spacings and stretch channels between the 1st and 99th percentiles. Generate two candidates by smoothly displacing annotated regions.
2. **Build the input.** Place the PC1–3 and MBP–CUX2–PCP4 RGB composites above candidate layer maps A and B. Use consistent colors across maps and hide the original annotation.
3. **Request a prediction.** Choose A or B in each image based on the agreement with expression and tissue anatomy.
4. **Score the output.** Score the choice against the candidate with the higher adjusted Rand index relative to expert layers. Report accuracy over 16 comparisons.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **150 text tokens** using `o200k_base`. The archived text for this example contains 191. Both counts exclude images and chat formatting.

[![First comparison](01.png)](01.png)

*Preview of 01.png · First comparison*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | First comparison | 1250 × 1290 |
| [02.png](02.png) | Second comparison | 1250 × 1290 |

<details>
<summary>Reveal the recorded model response</summary>

Two comparisons · `["A","A"]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
["A","A"]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Pair accuracy ↑ | Value |
|:---|---:|
| Generalist model | 0.81250000 |
| Smoothness | 0.50000000 |

The smoother candidate was correct in 8 of 16 by design.

The alternatives are constructed perturbations with balanced smoothness. The task measures selection between two candidates.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t16 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[SACCELERATOR](https://doi.org/10.1038/s41592-026-03194-8) · Not run, adaptation needed

SACCELERATOR evaluates spatial clustering with multiple metrics. T16 forces a choice between two distorted maps without reference labels.

[Score evidence](../../../src/llm2bio/data/evidence/t16.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=18)
