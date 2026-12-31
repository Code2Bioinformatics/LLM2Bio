# T13 · Subcellular RNA localization

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t13) · [Data source](https://pmc.ncbi.nlm.nih.gov/articles/PMC11289963/) · [Attribution](../../../SOURCES.md)

**Can a generalist model recognize where RNA molecules concentrate from dot maps and cell outlines?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | 20 cell–gene pairs | Bento, 380 cell–gene pairs |

## RNA dots and a schematic key

1. **Prepare the data.** Fit measured molecule positions and cell and nuclear outlines into 332-pixel squares. Preserve aspect ratio and reduce the dot radius for denser cells.
2. **Build the input.** Illustrate five patterns with artificial points at three densities. On two query sheets, mark measured molecules in red and the nucleus in pale blue. Hide gene and platform names.
3. **Request a prediction.** Score cell edge, cytoplasm, no preference, nuclear interior and nuclear edge independently from 0 to 100. Allow more than one label.
4. **Score the output.** Count each pattern scoring at least 50 as present. Compute a binary F1 score for each pattern across 380 cell–gene pairs and average the five scores.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t13` from the repository root to package the input.

**349 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

Start with the instructions in prompt.txt. The preview opens on a query sheet. All reference sheets are included.

[![Queries 1–10](02.png)](02.png)

*Preview of 02.png · Queries 1–10*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Schematic key | 1660 × 1035 |
| [02.png](02.png) | Queries 1–10 | 1680 × 740 |
| [03.png](03.png) | Queries 11–20 | 1680 × 740 |

<details>
<summary>See the model response from the study</summary>

Query A · five pattern scores · `[36,56,53,8,24]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | Macro F1 ↑ |
|:---|---:|
| Generalist model | 0.7016 |
| Geometry classifier | 0.6964 |

An unweighted logistic classifier used geometric features and held out all genes from one cell at a time.

The 403 annotation records reduce to 380 distinct cell–gene pairs from just 30 cells. Multiple views share the same cell boundaries.

Run `llm2bio verify t13` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[RNAforest (Bento)](https://doi.org/10.1186/s13059-024-03217-7) · Literature reference

RNAforest classifies localization patterns from spatial features. Here the model used a schematic key and molecule maps, and the scored comparison used a separate logistic classifier.

[Score evidence](../../../src/llm2bio/data/evidence/t13-model.json) · [Control evidence](../../../src/llm2bio/data/evidence/t13.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=15)
