# Seven views of gene expression

[Open Section 02](https://code2bioinformatics.github.io/LLM2Bio/#studies) · [Input examples](../inputs/) · [Data sources](../../SOURCES.md) · [Results](../../reports/RESULTS.md)

The seven interactive figures replay saved model responses. The controls change what the reader sees. They make no model calls. Each figure links to an example input and to the complete task score. The paper links identify related work in the field.

| Figure | What the model received | How to read the figure |
| --- | --- | --- |
| [2.1 · T03](https://code2bioinformatics.github.io/LLM2Bio/#study-t03) | Four unsmoothed expression maps per [human cortex section](../../SOURCES.md#human-cortical-sections) | **Original maps** shows the input images and the response for the selected pair. The first pair aligns section 151510 to 151509. The rotation control uses a transformed copy of section 151669. Its position error is in grid units. The six pairs of distinct sections use nearest-neighbor agreement with expert layer labels. |
| [2.2 · T06](https://code2bioinformatics.github.io/LLM2Bio/#study-t06) | A table of 32 RNA markers per [human islet cell](../../SOURCES.md#human-islets) | The plot uses the first two principal components of the 96 profiles for navigation. Select a cell to compare its predicted and published labels. Select a gene to recolor the cells. |
| [2.3 · T04](https://code2bioinformatics.github.io/LLM2Bio/#study-t04) | Six marker maps, two RNA composites and layer names for each [cortical section](../../SOURCES.md#human-cortical-sections) | Outlines follow the model’s polygon vertices. Spot values in the viewer are scaled color intensities. The adjusted Rand index uses spots with expert labels. |
| [2.4 · T17](https://code2bioinformatics.github.io/LLM2Bio/#study-t17) | H&E windows from [six breast tumors](../../SOURCES.md#breast-visium) and eight gene names | The overview locates the input crops. Compare a 0–100 score with mean log-normalized Visium expression. The bar chart standardizes each series across the same 16 windows. |
| [2.5 · T21](https://code2bioinformatics.github.io/LLM2Bio/#study-t21) | Positions, cell areas, eight guide maps, 29 guide counts, reference summaries and four [osmFISH](../../SOURCES.md#osmfish) target totals | Disc positions and areas represent the measured cells. For each gene with a positive total, the model’s four weights are normalized to shares and multiplied by the total. |
| [2.6 · T38](https://code2bioinformatics.github.io/LLM2Bio/#study-t38) | A table of differences in ten RNA panels and 73 examples of [paired RNA and ion measurements](../../SOURCES.md#spatial-ion-gradients) | The two maps locate blocks A and B. Two readings of the same 61 pairs predict whether each of three MALDI peaks increases or decreases. H&E and gene images provide spatial context for the reader. |
| [2.7 · T19](https://code2bioinformatics.github.io/LLM2Bio/#motion) | [ARTISTA](../../SOURCES.md#artista) heatmaps and grids from days 2 and 20 | The grid comparison shows predictions for days 5, 10 and 15. The [cell animation](../../pipelines/dynamics/) illustrates inferred paths between five independently sampled sections. Its RNA colors summarize measured expression in 21-cell neighborhoods. |

## Reading the registration example

The control starts with a copy of section 151669. It rotates 31° counterclockwise, scales by 0.89 and shifts by (+39, −24). The model returned a clockwise rotation of 30.9°, a scale of 1.126 and a shift of (−52, 0). Both transformations use the same center (500, 500) in a 0–1,000 frame with positive y pointing down. The animation separates the maps for inspection and then applies the answer in that coordinate frame. Intermediate frames illustrate the transform. The separate [T03 score](../../src/llm2bio/data/evidence/t03.json) covers the six section pairs.

## Sources and maintenance

The human cortex figures use [Maynard et al.](https://doi.org/10.1038/s41593-020-00787-0) and layer labels adapted from [Hu and Zhou](https://doi.org/10.5281/zenodo.7591162) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The T38 maps adapt [Andrew Causer’s SpaMTP dataset](https://doi.org/10.5281/zenodo.17246900) under the same license. We rescaled the color ranges and added interactive region markers. See [SOURCES.md](../../SOURCES.md) for all datasets and attribution.

Each study has a local stylesheet and a deferred script. Its markup is in [index.html](../index.html). Keep selectors scoped to the study and update the ten-character SHA-256 version in the page after editing a script or stylesheet. From the repository root, run `python -m pytest tests/test_studies.py tests/test_gallery.py` to verify the figures against the archived results.
