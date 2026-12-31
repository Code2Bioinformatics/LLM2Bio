# T17 · Expression from histology

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t17) · [Data source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843) · [Attribution](../../../SOURCES.md)

**How well can a generalist model estimate relative expression of eight genes from breast tumor histology alone?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | Eight H&E windows | Breast Visium, 96 windows |

## Histology windows alone

1. **Prepare the data.** Crop a square seven spot spacings wide around each target in the released image. Enlarge the original 49–141 pixel crops to 294 pixels per side. Hold back the RNA measurements.
2. **Build the input.** Present H&E windows A–H and the names of eight genes in fixed order. The model receives no candidate RNA values.
3. **Request a prediction.** Score relative expression from 0 to 100 for every window and gene, keeping one scale per gene across windows.
4. **Score the output.** Average log-normalized spot expression within each window. For each patient and gene, compute Pearson’s r across 16 windows. Average across genes and then equally across six patients.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t17` from the repository root to package the input.

**160 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

This page was read alongside other pages in the original experiment. The example contains one page and its corresponding answer.

[![Windows A–H](01.png)](01.png)

*Preview of 01.png · Windows A–H*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Windows A–H | 1226 × 678 |

<details>
<summary>See the model response from the study</summary>

Window A · eight gene scores · `[7,9,48,56,10,7,49,54]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"01":[[7,9,48,56,10,7,49,54],[65,68,53,45,27,23,2,3],[24,26,26,23,21,15,4,5],[62,65,44,39,44,38,3,4],[38,43,57,50,82,77,2,3],[61,65,27,23,38,30,2,2],[78,80,24,20,51,44,1,2],[38,41,73,68,32,27,4,5]]}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Mean Pearson r ↑ |
|:---|---:|
| Generalist model | 0.5754 |
| Extra Trees | 0.4848 |

An ensemble of extremely randomized trees learned from image features and RNA measurements in the other five patients.

The same 96 images appear in the RNA retrieval task. Here the model receives no candidate RNA values. Correlation measures within-patient variation and leaves absolute calibration untested.

Run `llm2bio verify t17` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[ST-Net](https://doi.org/10.1038/s41551-020-0578-x) · Literature reference

ST-Net predicts gene expression in a different breast cancer cohort. Here the targets are eight gene averages in 96 windows from six patients.

[Score evidence](../../../src/llm2bio/data/evidence/t17.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=19)
