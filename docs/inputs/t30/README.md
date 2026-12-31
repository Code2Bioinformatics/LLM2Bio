# T30 · Tonsil protein mapping

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t30) · [Data source](https://www.10xgenomics.com/datasets/visium-cytassist-gene-and-protein-expression-library-of-human-tonsil-with-add-on-antibodies-h-e-6-5-mm-ffpe-2-standard) · [Attribution](../../../SOURCES.md)

**Which tissue blocks have the strongest antibody signals given their RNA maps and tonsil histology?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 12 blocks of 36 spots each | Tonsil, 96 tissue blocks |

## Registered histology and RNA maps

1. **Prepare the data.** Pool counts in matched tissue blocks. Show RNA counts per million to one decimal and total UMI in thousands. Keep the same orientation for histology and molecular data.
2. **Build the input.** Align a whole-section H&E locator, enlarged crops, spot-level maps for 12 genes and a pooled RNA table. Use square-root color scaling with a separate ceiling for each gene.
3. **Request a prediction.** Rank blocks A–L from high to low for CD20, CD3E and CD11c independently. Use all letters once per target.
4. **Score the output.** Compare each ranking with the mean isotype-normalized antibody signal per block. Average 24 Spearman correlations over eight regions and three proteins.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t30` from the repository root to package the input.

**1,092 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![H&E](01.png)](01.png)

*Preview of 01.png · H&E*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | H&E | 1520 × 1530 |
| [02.png](02.png) | RNA maps | 1640 × 1105 |

<details>
<summary>See the model response from the study</summary>

Region 1 · CD20 order · `EHLJCDAGBKFI`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
page,CD20,CD3E,CD11c
1,EHLJCDAGBKFI,AIBHCELJDKGF,IGDBFHACLJKE
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Mean Spearman ρ ↑ |
|:---|---:|
| Generalist model | 0.6250 |
| Coding RNA | 0.6664 |

The control ranked blocks for each protein by the RNA abundance of its encoding gene.

The 96 blocks all come from tonsil section B. Each block contains 36 spots, and a spot can contain multiple cell types.

Run `llm2bio verify t30` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[DGAT](https://doi.org/10.1038/s41467-026-73114-z) · Literature reference

DGAT evaluates spot-level protein correlations in both tonsil samples. This task ranks blocks within regions of test section B.

[Score evidence](../../../src/llm2bio/data/evidence/t30-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t30-control.json) · [Reference data](https://www.10xgenomics.com/datasets/gene-protein-expression-library-of-human-tonsil-cytassist-ffpe-2-standard) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=32)
