# T11 · Spatially variable genes

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t11) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Which gene in each pair varies more across cortical layers?**

DLPFC, 64 gene pairs · Image · Eight comparisons on two sections

## Gene pairs with cortical landmarks

1. **Prepare the data.** Normalize to 10,000 UMI per spot and take log1p. For each gene and section, plot the measured spots and Gaussian averages at 1.5 and 3.5 spot spacings. Match the color scales within each comparison.
2. **Build the input.** Start with six anatomical markers and a total RNA map. Show two anonymous genes L and R on both sections. Include the variation retained after smoothing and profiles along three directions.
3. **Request a prediction.** Choose L or R for the gene expected to show stronger cortical layer dependence in new donors.
4. **Score the output.** In the hidden sections, measure the fraction of variance explained by layer (η²). Count correct pair choices over 64 pairs.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **410 text tokens** using `o200k_base`. The archived text for this example contains 526. Both counts exclude images and chat formatting.

Start with the instructions in prompt.txt. The preview opens on a query sheet. All reference sheets are included.

[![Pairs A–D](02.png)](02.png)

*Preview of 02.png · Pairs A–D*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Landmarks | 1760 × 765 |
| [02.png](02.png) | Pairs A–D | 1846 × 1810 |
| [03.png](03.png) | Pairs E–H | 1846 × 1810 |

<details>
<summary>Reveal the recorded model response</summary>

Pairs A–D · `["L","R","L","R"]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
["L", "R", "L", "R", "R", "L", "L", "L"]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Pair accuracy ↑ | Value |
|:---|---:|
| Generalist model | 0.76562500 |
| Moran's I | 0.76562500 |

Spatial autocorrelation statistic, 49 of 64 correct.

The two validation donors agree on only 39 of the 64 pairs. The prompt includes anatomical markers and capture depth.

Selected retrospectively from 4 eligible conditions for this endpoint.

Run `llm2bio verify t11 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[SpatialDE](https://doi.org/10.1038/nmeth.4636) · Not run, adaptation needed

SpatialDE measures within-section spatial dependence. T11 asks which gene has stronger layer association in other donors. The selected reader also saw anatomical markers.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t11.json) · [Control evidence](../../../src/llm2bio/data/evidence/t11.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=13)
