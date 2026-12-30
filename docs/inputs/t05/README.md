# T05 · Histology to expression retrieval

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t05) · [Data source](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE351843) · [Attribution](../../../SOURCES.md)

**Which of four RNA profiles matches the tissue image?**

Breast Visium, 96 windows · Image + table · Eight windows per sheet

## H&E with four RNA candidates

1. **Prepare the data.** Extract tissue windows and resize crops to 294 pixels per side. Average log1p-normalized RNA over the window and each of eight gene modules. Standardize each module within slide.
2. **Build the input.** Show eight lettered histology windows. For each, provide four candidate profiles from that slide with epithelial, stromal, immune, adipose, vascular, myeloid, plasma and cycling scores.
3. **Request a prediction.** Rank A–D for each window in descending order of plausibility. Each ranking uses all four letters once.
4. **Score the output.** Use the registered tissue coordinates as the key. Score the first choice on 96 windows from six patients.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,348 text tokens** using `o200k_base`. The archived text for this example contains 1,357. Both counts exclude images and chat formatting.

This page was read alongside other pages in the original experiment. The example contains one page and its corresponding answer.

[![H&E windows](01.png)](01.png)

*Preview of 01.png · H&E windows*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | H&E windows | 1226 × 678 |

<details>
<summary>Reveal the recorded model response</summary>

Window A · ranked candidates · `DCAB`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{"01":["DCAB","DABC","BDCA","ACDB","BADC","CADB","BDCA","BDCA"]}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Top-1 accuracy ↑ | Value |
|:---|---:|
| Generalist model | 0.56250000 |
| Ridge retrieval | 0.45833333 |

Leave one patient out, then retrieve by cosine similarity.

This is four-way retrieval within a slide. A candidate may appear in several questions.

Selected retrospectively from 2 eligible conditions for this endpoint.

Run `llm2bio verify t05 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Loki Retrieve (OmiCLIP)](https://doi.org/10.1038/s41592-025-02707-1) · Not run, adaptation needed

Loki retrieves ranked gene lists from a large collection. T05 provides four same-slide candidates with eight module scores each.

[Score evidence](../../../src/llm2bio/data/evidence/t05.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=7)
