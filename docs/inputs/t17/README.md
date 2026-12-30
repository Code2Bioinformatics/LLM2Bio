# T17 · Expression from histology

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t17) · [Data source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843) · [Attribution](../../../SOURCES.md)

**How do relative RNA levels vary across tissue images?**

Breast Visium, 96 windows · Image · Eight H&E windows

## Histology windows alone

1. **Prepare the data.** Crop a square seven spot spacings wide around each target in the released image. Enlarge the original 49–141 pixel crops to 294 pixels per side. Hold back the RNA measurements.
2. **Build the input.** Present H&E windows A–H and the names of eight genes in fixed order. The model receives no candidate RNA values.
3. **Request a prediction.** Score relative expression from 0 to 100 for every window and gene, keeping one scale per gene across windows.
4. **Score the output.** Average spot log1p counts per 10,000 UMI within each window. Compute Pearson’s r across windows for each patient and gene. Average genes, then six patients equally.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **160 text tokens** using `o200k_base`. The archived text for this example contains 191. Both counts exclude images and chat formatting.

This page was read alongside other pages in the original experiment. The example contains one page and its corresponding answer.

[![Windows A–H](01.png)](01.png)

*Preview of 01.png · Windows A–H*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Windows A–H | 1226 × 678 |

<details>
<summary>Reveal the recorded model response</summary>

Window A · eight gene scores · `[7,9,48,56,10,7,49,54]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{"01":[[7,9,48,56,10,7,49,54],[65,68,53,45,27,23,2,3],[24,26,26,23,21,15,4,5],[62,65,44,39,44,38,3,4],[38,43,57,50,82,77,2,3],[61,65,27,23,38,30,2,2],[78,80,24,20,51,44,1,2],[38,41,73,68,32,27,4,5]]}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Mean Pearson r ↑ | Value |
|:---|---:|
| Generalist model | 0.57535235 |
| Extra Trees | 0.48475071 |

Supervised ensemble of extremely randomized trees.

The score measures relative variation within slides. It does not evaluate recovery of absolute transcript counts.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t17 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[ST-Net](https://doi.org/10.1038/s41551-020-0578-x) · Not run, adaptation needed

ST-Net predicted expression in a different breast cohort. T17 uses eight genes in 96 windows from six patients.

[Score evidence](../../../src/llm2bio/data/evidence/t17.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=19)
