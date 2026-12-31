# T20 · Serial section ordering

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t20) · [Data source](https://doi.org/10.1038/s41586-023-06808-9) · [Attribution](../../../SOURCES.md)

**Can a generalist model recover the anatomical order of shuffled mouse brain sections from cell density alone?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | 147 sections on ten sheets | MERFISH, 213 sections |

## Shuffled section density sheets

1. **Prepare the data.** Bin cell coordinates at 40 bins per mm. Apply Gaussian smoothing with a width of 1.2 bins, clip density at 0.65 and map the normalized square root to color.
2. **Build the input.** Show up to 15 sections per sheet, dorsal side up and midline on the right. Randomize section IDs and sheet positions. Withhold the reference stack.
3. **Request a prediction.** Return every section ID once, in anterior-to-posterior order across all sheets.
4. **Score the output.** Compare with the recorded section indices using directional Kendall’s τ. Average two trials within each mouse and give each of the two mice equal weight.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t20` from the repository root to package the input.

**195 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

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
<summary>See the model response from the study</summary>

Anterior end · first six IDs · `[15,121,125,92,94,9]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
[15,121,125,92,94,9,60,83,37,4,93,66,137,97,99,81,115,123,122,134,140,36,86,33,63,90,23,28,26,126,65,61,32,111,3,62,38,113,112,139,75,131,57,1,82,25,68,108,107,88,39,48,101,53,89,74,85,45,18,70,21,64,147,76,22,19,84,91,79,78,96,56,35,102,117,31,106,69,132,133,34,16,5,49,144,2,54,13,42,120,87,138,119,116,104,130,118,55,47,29,59,30,109,128,6,110,12,17,145,51,136,10,43,135,7,114,142,71,95,100,129,77,80,105,146,27,58,141,11,44,46,41,14,40,72,127,8,124,52,67,103,73,98,143,50,24,20]
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Kendall tau ↑ |
|:---|---:|
| Generalist model | 0.9903 |
| Path heuristic | 0.7332 |

The control built nearest-neighbor paths from multiple starts, refined them with 2-opt and used the smaller endpoint area to infer direction.

The two mice contributed 147 and 66 sections. High rank agreement can coexist with local swaps, even when all sections share a known orientation.

Run `llm2bio verify t20` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[VALIS](https://doi.org/10.1038/s41467-023-40218-9) · Literature reference

VALIS orders histology sections by similarity. This task uses MERFISH cell-density maps and requires a specific anterior-to-posterior direction.

[Score evidence](../../../src/llm2bio/data/evidence/t20.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=22)
