# T30 · Tonsil protein mapping

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t30) · [Data source](https://www.10xgenomics.com/datasets/visium-cytassist-gene-and-protein-expression-library-of-human-tonsil-with-add-on-antibodies-h-e-6-5-mm-ffpe-2-standard) · [Attribution](../../../SOURCES.md)

**Can RNA and histology reveal where protein signals peak in a tonsil?**

Tonsil, 96 tissue blocks · Image + table · 12 blocks of 36 spots each

## Registered histology and RNA maps

1. **Prepare the data.** Pool counts in matched tissue blocks. Show RNA counts per million to one decimal and total UMI in thousands. Keep the same orientation for histology and molecular data.
2. **Build the input.** Combine the whole-section H&E locator, enlarged crops, 12 spot-level RNA maps and a pooled RNA table. Use square-root color scaling with a separate ceiling per gene.
3. **Request a prediction.** Rank blocks A–L from high to low for CD20, CD3E and CD11c independently. Use all letters once per target.
4. **Score the output.** Compare with measured mean antibody enrichment in each block. Average 24 Spearman correlations across the eight regions and three proteins.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,092 text tokens** using `o200k_base`. The archived text for this example contains 1,069. Both counts exclude images and chat formatting.

[![H&E](01.png)](01.png)

*Preview of 01.png · H&E*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | H&E | 1520 × 1530 |
| [02.png](02.png) | RNA maps | 1640 × 1105 |

<details>
<summary>Reveal the recorded model response</summary>

Region 1 · CD20 order · `EHLJCDAGBKFI`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
page,CD20,CD3E,CD11c
1,EHLJCDAGBKFI,AIBHCELJDKGF,IGDBFHACLJKE
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Mean Spearman ρ ↑ | Value |
|:---|---:|
| Generalist model | 0.62500000 |
| Coding RNA | 0.66643964 |

Ranks each protein by its corresponding RNA value.

The 96 blocks all come from tonsil section B. A spot can contain multiple cell types.

Selected retrospectively from 7 eligible conditions for this endpoint.

Run `llm2bio verify t30 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[DGAT](https://doi.org/10.1038/s41467-026-73114-z) · Not run, adaptation needed

DGAT includes both tonsil samples but evaluates spatial protein correlations at spot level. T30 ranks blocks within regions of test section B.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t30.json) · [Control evidence](../../../src/llm2bio/data/evidence/handbook-t30.json) · [Reference data](https://www.10xgenomics.com/datasets/gene-protein-expression-library-of-human-tonsil-cytassist-ffpe-2-standard) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=32)
