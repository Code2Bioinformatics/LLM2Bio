# T08 · Lymphoid structure detection

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t08) · [Data source](https://doi.org/10.5281/zenodo.18917100) · [Attribution](../../../SOURCES.md)

**Which sites contain a tertiary lymphoid structure?**

Breast Visium, 74 centers · Image + table · Ten tissue centers on this page

## H&E with three RNA radii

1. **Prepare the data.** Center each crop on an immune-rich spot. Normalize RNA per spot, take log1p and summarize eight modules at the center and over seven and nineteen spots. Standardize each scale within the slide.
2. **Build the input.** Pair each 248-pixel H&E crop with eight triplets. The three entries describe the center, the immediate neighborhood and a broader region, in that order.
3. **Request a prediction.** Assign each center a 0–100 score for an organized tertiary lymphoid structure relative to an ordinary lymphocyte aggregate.
4. **Score the output.** Use pathology labels to calculate an AUROC separately for each patient. Average the four AUROCs across the 74 eligible centers.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,268 text tokens** using `o200k_base`. The archived text for this example contains 1,299. Both counts exclude images and chat formatting.

This page was read alongside other pages in the original experiment. The example contains one page and its corresponding answer.

[![Tissue centers](01.png)](01.png)

*Preview of 01.png · Tissue centers*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Tissue centers | 1300 × 586 |

<details>
<summary>Reveal the recorded model response</summary>

Center B · ranking score · `88`

This is the model’s recorded answer for the example above. The study scores follow below.

```text
{"01":[9,88,84,74,76,98,97,79,34,49]}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Mean AUROC ↑ | Value |
|:---|---:|
| Generalist model | 0.67716837 |
| Image + RNA ridge | 0.61071429 |

Ridge regression held out one patient at a time.

The evaluation measures discrimination between two types of immune-rich sites at selected centers within each patient.

Selected retrospectively from 2 eligible conditions for this endpoint.

Run `llm2bio verify t08 --edition selected` to recompute both reported scores across the full evaluation from the saved evidence.

### Related published method

[HookNet-TLS](https://doi.org/10.1038/s43856-023-00421-7) · Literature reference, adaptation required for local evaluation

HookNet-TLS segments TLS on H&E in other cancers. T08 ranks selected breast centers with both H&E and RNA.

[Score evidence](../../../src/llm2bio/data/evidence/handbook-t08.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=10)
