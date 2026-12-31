# T11 · Spatially variable genes

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t11) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Which gene in each pair will vary more across cortical layers in other donors?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | Eight comparisons on two sections | DLPFC, 64 gene pairs |

## Gene pairs with cortical landmarks

1. **Prepare the data.** Normalize to 10,000 UMI per spot and take log1p. For each gene and section, plot the measured spots and Gaussian averages at 1.5 and 3.5 spot spacings. Match the color scales within each comparison.
2. **Build the input.** Show six anatomical markers and a total RNA map. For each pair, plot genes L and R on both sections. Include the fraction of variation remaining after smoothing and profiles along three directions.
3. **Request a prediction.** Choose L or R for the gene expected to show stronger cortical layer dependence in new donors.
4. **Score the output.** Measure the fraction of expression variance explained by layer (η²) in the hidden sections. Report the fraction of correct choices across 64 pairs.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t11` from the repository root to package the input.

**410 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

Start with the instructions in prompt.txt. The preview opens on a query sheet. All reference sheets are included.

[![Pairs A–D](02.png)](02.png)

*Preview of 02.png · Pairs A–D*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Landmarks | 1760 × 765 |
| [02.png](02.png) | Pairs A–D | 1846 × 1810 |
| [03.png](03.png) | Pairs E–H | 1846 × 1810 |

<details>
<summary>See the model response from the study</summary>

Pairs A–D · `["L","R","L","R"]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
["L", "R", "L", "R", "R", "L", "L", "L"]
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Pair accuracy ↑ |
|:---|---:|
| Generalist model | 0.7656 |
| Moran's I | 0.7656 |

Moran’s I ranked the two genes by spatial autocorrelation and identified the correct gene in 49 of 64 pairs.

The two validation donors favored the same gene in only 39 of 64 pairs. Genes can also vary spatially in ways unrelated to cortical layers.

Run `llm2bio verify t11` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[SpatialDE](https://doi.org/10.1038/nmeth.4636) · Literature reference

SpatialDE tests for spatial dependence within a section. Here the model uses anatomical markers to predict agreement with cortical layers in other donors.

[Score evidence](../../../src/llm2bio/data/evidence/t11-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t11.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=13)
