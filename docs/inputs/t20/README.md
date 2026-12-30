# T20 · Serial section ordering

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t20) · [Data source](https://doi.org/10.1038/s41586-023-06808-9) · [Attribution](../../../SOURCES.md)

**What is the anatomical order of the shuffled mouse brain sections?**

MERFISH, 213 sections · Image · 147 sections on ten sheets

## Shuffled section density sheets

1. **Prepare the data.** Bin cell coordinates at 40 bins per mm. Apply Gaussian smoothing with a width of 1.2 bins, clip density at 0.65 and map the normalized square root to color.
2. **Build the input.** Show up to 15 sections per sheet, dorsal side up and midline on the right. Randomize section IDs and sheet positions. Withhold the reference stack.
3. **Request a prediction.** Return every section ID once, in anterior-to-posterior order across all sheets.
4. **Score the output.** Compare with the recorded section indices using directional Kendall’s τ. Average two trials within each mouse and give each of the two mice equal weight.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **195 text tokens** using `o200k_base`. The archived text for this example contains 130. Both counts exclude images and chat formatting.

[![Sheet 1](01.png)](01.png)

*Preview of 01.png · Sheet 1*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Sheet 1 | 1566 × 840 |
| [02.png](02.png) | Sheet 2 | 1566 × 840 |
| [03.png](03.png) | Sheet 3 | 1566 × 840 |
| [04.png](04.png) | Sheet 4 | 1566 × 840 |
| [05.png](05.png) | Sheet 5 | 1566 × 840 |
| [06.png](06.png) | Sheet 6 | 1566 × 840 |
| [07.png](07.png) | Sheet 7 | 1566 × 840 |
| [08.png](08.png) | Sheet 8 | 1566 × 840 |
| [09.png](09.png) | Sheet 9 | 1566 × 840 |
| [10.png](10.png) | Sheet 10 | 1566 × 840 |

<details>
<summary>Reveal the recorded model response</summary>

Anterior end · first six IDs · `[15,121,125,92,94,9]`

This is the model’s recorded answer for the example above. The study scores follow below.

```text
[15,121,125,92,94,9,60,83,37,4,93,66,137,97,99,81,115,123,122,134,140,36,86,33,63,90,23,28,26,126,65,61,32,111,3,62,38,113,112,139,75,131,57,1,82,25,68,108,107,88,39,48,101,53,89,74,85,45,18,70,21,64,147,76,22,19,84,91,79,78,96,56,35,102,117,31,106,69,132,133,34,16,5,49,144,2,54,13,42,120,87,138,119,116,104,130,118,55,47,29,59,30,109,128,6,110,12,17,145,51,136,10,43,135,7,114,142,71,95,100,129,77,80,105,146,27,58,141,11,44,46,41,14,40,72,127,8,124,52,67,103,73,98,143,50,24,20]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Kendall tau ↑ | Value |
|:---|---:|
| Generalist model | 0.99030611 |
| Path heuristic | 0.73317211 |

Multistart nearest-neighbor paths with 2-opt refinement.

The two stacks contain 213 sections. Kendall’s tau measures the overall order. The adjacency analysis tracks local swaps.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t20 --edition selected` to recompute both reported scores across the full evaluation from the saved evidence.

### Related published method

[VALIS](https://doi.org/10.1038/s41467-023-40218-9) · Literature reference, adaptation required for local evaluation

VALIS orders H&E sections by similarity. MERFISH density maps require a direction, which similarity alone leaves ambiguous.

[Score evidence](../../../src/llm2bio/data/evidence/t20.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=22)
