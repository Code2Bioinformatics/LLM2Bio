# T14 · Spot layer assignment

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t14) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Which layer contains the marked spot?**

DLPFC, 192 spots · Image + table · 14 marked spots

## Full section with local RNA values

1. **Prepare the data.** Take log1p counts per 10,000 spot UMI. Keep the target and the six-neighbor mean separate. Average three standardized smoothed markers per module and rescale section percentiles 1–99 to 0–100.
2. **Build the input.** Mark query positions on a whole-section expression map. Supply coordinates, seven module scores and eight marker values at both local scales. Hide expert assignments.
3. **Request a prediction.** Return one of L1 through L6 or WM for every marked spot in the numbered order. Labels may repeat.
4. **Score the output.** Compare with expert labels for 192 spots. Average F1 over layers in each section, then weight all eight sections equally.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **1,754 text tokens** using `o200k_base`. The archived text for this example contains 1,756. Both counts exclude images and chat formatting.

[![Section and targets](01.png)](01.png)

*Preview of 01.png · Section and targets*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Section and targets | 1660 × 1480 |

<details>
<summary>Reveal the recorded model response</summary>

Spots 01–04 · `["L6","L3","L5","L2"]`

This is the model’s recorded answer for the example above. The study scores follow below.

```text
["L6","L3","L5","L2","L1","L6","L2","L4","L2","L4","L1","L2","WM","L3"]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Section macro F1 ↑ | Value |
|:---|---:|
| Generalist model | 0.80433673 |
| Local logistic | 0.55224553 |

A logistic classifier used local features.

Map colors represent gene expression only. Circles mark the query spots. The model also saw the spot table. We held out expert layer assignments for scoring.

Selected retrospectively from 2 eligible conditions for this endpoint.

Run `llm2bio verify t14 --edition selected` to recompute both reported scores across the full evaluation from the saved evidence.

### Related published method

[CeLEry](https://doi.org/10.1038/s41467-023-39895-3) · Literature reference, adaptation required for local evaluation

CeLEry reports top-1 and top-2 layer accuracy. T14 scores exact labels on 192 selected spots from two held-out donors.

[Score evidence](../../../src/llm2bio/data/evidence/handbook-t14.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=16)
