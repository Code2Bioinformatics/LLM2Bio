# T13 · Subcellular RNA localization

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t13) · [Data source](https://pmc.ncbi.nlm.nih.gov/articles/PMC11289963/) · [Attribution](../../../SOURCES.md)

**Where do RNA molecules concentrate inside each cell?**

Bento, 380 cell–gene pairs · Image · 20 cell–gene pairs

## RNA dots and a schematic key

1. **Prepare the data.** Fit measured molecule positions and cell and nuclear outlines into 332-pixel squares. Preserve aspect ratio and reduce the dot radius for denser cells.
2. **Build the input.** Introduce five localization patterns with drawings at three artificial densities. On the two query sheets, red dots mark real molecules and pale blue marks the nucleus.
3. **Request a prediction.** Score cell edge, cytoplasm, no preference, nuclear interior and nuclear edge independently from 0 to 100. Allow more than one label.
4. **Score the output.** Select each pattern scoring at least 50. Compare with annotations for 380 cell–gene pairs, then average the five class F1 scores.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **349 text tokens** using `o200k_base`. The archived text for this example contains 459. Both counts exclude images and chat formatting.

Start with the instructions in prompt.txt. The preview opens on a query sheet. All reference sheets are included.

[![Queries 1–10](02.png)](02.png)

*Preview of 02.png · Queries 1–10*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Schematic key | 1660 × 1035 |
| [02.png](02.png) | Queries 1–10 | 1680 × 740 |
| [03.png](03.png) | Queries 11–20 | 1680 × 740 |

<details>
<summary>Reveal the recorded model response</summary>

Query A · five pattern scores · `[36,56,53,8,24]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
[
  [36,56,53,8,24],
  [26,12,61,48,16],
  [2,8,14,42,87],
  [11,94,9,2,22],
  [31,63,46,8,30],
  [21,28,77,18,17],
  [8,27,63,20,46],
  [27,20,78,27,6],
  [10,4,19,84,40],
  [21,15,85,25,21],
  [8,32,64,23,35],
  [23,73,38,4,19],
  [9,33,45,17,63],
  [20,27,61,14,45],
  [5,32,81,13,12],
  [14,16,85,34,23],
  [44,9,55,52,14],
  [78,85,13,3,13],
  [21,16,86,23,12],
  [53,29,39,13,42]
]
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Macro F1 ↑ | Value |
|:---|---:|
| Generalist model | 0.70157367 |
| Geometry classifier | 0.69638484 |

Unweighted logistic regression left one cell out at a time.

The examples include several genes from the same cells. There are 30 distinct cells.

Selected retrospectively from 5 eligible conditions for this endpoint.

Run `llm2bio verify t13 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[RNAforest (Bento)](https://doi.org/10.1186/s13059-024-03217-7) · Not run, adaptation needed

The 403 original records yield 380 unique cell–gene pairs. The reader used illustrative diagrams. An existing classifier may have seen examples during training.

[Score evidence](../../../src/llm2bio/data/evidence/selected-t13.json) · [Control evidence](../../../src/llm2bio/data/evidence/t13.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=15)
