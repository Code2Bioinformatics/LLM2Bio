# T03 · Section registration

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t03) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Can it align neighboring sections of human cortex?**

DLPFC, 6 section pairs · Image · Two pairs on four sheets

## Four landmark maps per section

1. **Prepare the data.** Normalize each spot to 10,000 UMI and take log1p. Cap each gene at its pooled 99.5th percentile. Center sections at (500,500) with a 700-unit long edge.
2. **Build the input.** Give A and B the same 0–1,000 axes. Show MBP, CUX2, PCP4 and RELN as unsmoothed spot maps. Use tissue shape and the four landmarks to align B to A.
3. **Request a prediction.** Return clockwise degrees, isotropic scale and signed x and y shifts. Rotate and scale around the center before translating.
4. **Score the output.** Apply the transform and find the nearest reference spot. Average the fraction with matching anatomical layers across six real pairs.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **233 text tokens** using `o200k_base`. The archived text for this example contains 236. Both counts exclude images and chat formatting.

The example includes a constructed pair and a real pair. Only real pairs enter the reported score.

[![Pair 1 · A](01.png)](01.png)

*Preview of 01.png · Pair 1 · A*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Pair 1 · A | 1200 × 1240 |
| [02.png](02.png) | Pair 1 · B | 1200 × 1240 |
| [03.png](03.png) | Pair 2 · A | 1200 × 1240 |
| [04.png](04.png) | Pair 2 · B | 1200 × 1240 |

<details>
<summary>Reveal the recorded model response</summary>

Second pair · B to A · `{"angle":0,"scale":1,"dx":-2,"dy":56}`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
[
  {"angle": 18, "scale": 1.10, "dx": 66, "dy": -20},
  {"angle": 0, "scale": 1.00, "dx": -2, "dy": 56}
]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Layer agreement ↑ | Value |
|:---|---:|
| Generalist model | 0.83943858 |
| Grid search | 0.76856291 |

Search across candidate image transforms.

Four adjacent and two wider-gap pairs came from two donors. The real pair on this example page is the second one.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t03 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[PASTE](https://doi.org/10.1038/s41592-022-01459-6) · Local adapted implementation

The paper scores transport mass. V3 scored nearest spots after a rigid fit to numeric anchors. The reader could vary scale.

[Score evidence](../../../src/llm2bio/data/evidence/t03.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=5)
