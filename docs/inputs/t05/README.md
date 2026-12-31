# T05 · Histology to expression retrieval

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t05) · [Data source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843) · [Attribution](../../../SOURCES.md)

**Which of four RNA profiles from the same slide matches a breast tumor image?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | Eight windows per sheet | Breast Visium, 96 windows |

## H&E with four RNA candidates

1. **Prepare the data.** Extract tissue windows and resize crops to 294 pixels per side. Average log1p-normalized RNA over the window and each of eight gene modules. Standardize each module within slide.
2. **Build the input.** Show eight lettered histology windows. For each, provide four candidate profiles from that slide with epithelial, stromal, immune, adipose, vascular, myeloid, plasma and cycling scores.
3. **Request a prediction.** Rank A–D for each window in descending order of plausibility. Each ranking uses all four letters once.
4. **Score the output.** Use the registered tissue coordinates to identify the matching profile. Compute top-choice accuracy within each patient, then average the six patient scores.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t05` from the repository root to package the input.

**1,348 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

This page was read alongside other pages in the original experiment. The example contains one page and its corresponding answer.

[![H&E windows](01.png)](01.png)

*Preview of 01.png · H&E windows*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | H&E windows | 1226 × 678 |

<details>
<summary>See the model response from the study</summary>

Window A · ranked candidates · `DCAB`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"01":["DCAB","DABC","BDCA","ACDB","BADC","CADB","BDCA","BDCA"]}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Top-1 accuracy ↑ |
|:---|---:|
| Generalist model | 0.5625 |
| Ridge retrieval | 0.4583 |

Ridge regression predicted module scores with one patient held out at a time. Cosine similarity ranked the four candidates.

Each question offers four candidates from one slide. A candidate may appear in several questions.

Run `llm2bio verify t05` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Loki Retrieve (OmiCLIP)](https://doi.org/10.1038/s41592-025-02707-1) · Literature reference

Loki retrieves ranked gene lists from a large collection. This task offers four profiles from the same slide, each with eight module scores.

[Score evidence](../../../src/llm2bio/data/evidence/t05.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=7)
