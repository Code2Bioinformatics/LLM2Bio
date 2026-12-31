# T08 · Lymphoid structure detection

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t08) · [Data source](https://doi.org/10.5281/zenodo.18917100) · [Attribution](../../../SOURCES.md)

**Can histology and nearby RNA distinguish tertiary lymphoid structures from ordinary lymphocyte aggregates?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | Ten tissue centers on this page | Breast Visium, 74 centers |

## H&E and RNA at three spatial scales

1. **Prepare the data.** Center each crop on an immune-rich spot. Normalize RNA per spot, take log1p and summarize eight modules at the center and over seven and nineteen spots. Standardize each scale within the slide.
2. **Build the input.** Pair each 248-pixel H&E crop with eight RNA module scores at three scales. Each triplet describes the central spot, its seven-spot neighborhood and its nineteen-spot neighborhood.
3. **Request a prediction.** Assign each center a 0–100 score for an organized tertiary lymphoid structure relative to an ordinary lymphocyte aggregate.
4. **Score the output.** Use pathology labels to calculate an AUROC separately for each patient. Average the four AUROCs across the 74 eligible centers.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t08` from the repository root to package the input.

**1,268 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

This page was read alongside other pages in the original experiment. The example contains one page and its corresponding answer.

[![Tissue centers](01.png)](01.png)

*Preview of 01.png · Tissue centers*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Tissue centers | 1300 × 586 |

<details>
<summary>See the model response from the study</summary>

Center B · ranking score · `88`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"01":[9,88,84,74,76,98,97,79,34,49]}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Mean AUROC ↑ |
|:---|---:|
| Generalist model | 0.6772 |
| Image + RNA ridge | 0.6107 |

Ridge regression used image and RNA features with one patient held out at a time.

The 74 sites comprise 37 examples of each finding. Neighborhoods can overlap, and performance on unfiltered whole slides remains unknown.

Run `llm2bio verify t08` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[HookNet-TLS](https://doi.org/10.1038/s43856-023-00421-7) · Literature reference

HookNet-TLS segments tertiary lymphoid structures in histology images from other cancers. This evaluation ranks immune-rich sites in breast tumors using both histology and RNA.

[Score evidence](../../../src/llm2bio/data/evidence/t08-paired.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=10)
