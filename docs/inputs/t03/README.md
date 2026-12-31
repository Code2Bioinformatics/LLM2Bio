# T03 · Section registration

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t03) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Can four gene maps reveal how to align two sections of human cortex?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | Two pairs on four sheets | DLPFC, 6 section pairs |

## Four landmark maps per section

1. **Prepare the data.** Normalize each spot to 10,000 UMI and take log1p. Cap each gene at its pooled 99.5th percentile. Center sections at (500,500) with a 700-unit long edge.
2. **Build the input.** Give A and B the same 0–1,000 axes. Show MBP, CUX2, PCP4 and RELN as unsmoothed spot maps. Use tissue shape and the four landmarks to align B to A.
3. **Request a prediction.** Return clockwise degrees, isotropic scale and signed x and y shifts. Rotate and scale around the center before translating.
4. **Score the output.** Transform each labeled spot in B and find its nearest labeled spot in A. Calculate the fraction with matching layers for each pair, then average the six fractions.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t03` from the repository root to package the input.

**233 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

The example includes a constructed pair and a real pair. The reported score covers the six real pairs.

[![Pair 2 · A](03.png)](03.png)

*Preview of 03.png · Pair 2 · A*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Pair 1 · A | 1200 × 1240 |
| [02.png](02.png) | Pair 1 · B | 1200 × 1240 |
| [03.png](03.png) | Pair 2 · A | 1200 × 1240 |
| [04.png](04.png) | Pair 2 · B | 1200 × 1240 |

<details>
<summary>See the model response from the study</summary>

Second pair · B to A · `{"angle":0,"scale":1,"dx":-2,"dy":56}`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
[
  {"angle": 18, "scale": 1.10, "dx": 66, "dy": -20},
  {"angle": 0, "scale": 1.00, "dx": -2, "dy": 56}
]
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Layer agreement ↑ |
|:---|---:|
| Generalist model | 0.8394 |
| Grid search | 0.7686 |

A grid search aligned spot density and marker intensity maps, then refined the transformation locally.

Two donors contributed four adjacent pairs and two pairs spanning wider gaps. A spot can move within a layer without changing the agreement score.

Run `llm2bio verify t03` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[PASTE](https://doi.org/10.1038/s41592-022-01459-6) · Local adaptation

PASTE evaluates a transport plan. The local adaptation fitted a rigid transform to numerical anchors and scored nearest spots. The generalist model could also change the scale.

[Score evidence](../../../src/llm2bio/data/evidence/t03.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=5)
