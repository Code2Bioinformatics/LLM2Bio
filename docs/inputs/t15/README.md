# T15 · Neighbor pair recovery

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t15) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Which of four cortical sections were consecutive in the original series?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | Four sections from one donor | DLPFC, 2 sets of 4 |

## Four anonymous marker sheets

1. **Prepare the data.** Use unsmoothed log1p counts per 10,000 UMI and cap each gene at its pooled 99.5th percentile. Center sections separately and scale each long edge to 940 units.
2. **Build the input.** Show the same four markers for sections A–D and hide the acquisition indices. Explain that a larger gap separates two pairs of consecutive sections.
3. **Request a prediction.** Group the four letters into two disjoint pairs. Also supply a plausible order, allowing reversal of the anatomical axis.
4. **Score the output.** Score the first shuffle from each donor as correct only if both pairs match the acquisition record. Ignore order within and between pairs.

## Try the English example

Send [prompt.txt](prompt.txt) and the numbered images in file order. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t15` from the repository root to package the input.

**167 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Section A](01.png)](01.png)

*Preview of 01.png · Section A*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Section A | 1200 × 1240 |
| [02.png](02.png) | Section B | 1200 × 1240 |
| [03.png](03.png) | Section C | 1200 × 1240 |
| [04.png](04.png) | Section D | 1200 × 1240 |

<details>
<summary>See the model response from the study</summary>

One donor · paired sections · `["AB","CD"]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{"pairs":["AB","CD"],"order":"ABDC"}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Perfect pairing ↑ |
|:---|---:|
| Generalist model | 1.0000 |
| Grid matching | 1.0000 |

Grid matching chose the two pairs with the lowest total registration cost across both alignment directions.

Two donors each supplied four sections. Correct pairing leaves the full sequence ambiguous. The extra shuffles test consistency on those same sections.

Run `llm2bio verify t15` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[VALIS](https://doi.org/10.1038/s41467-023-40218-9) · Literature reference

VALIS orders histology slides by visual similarity. This task asks for two disjoint pairs from four gene expression maps per donor.

[Score evidence](../../../src/llm2bio/data/evidence/t15.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=17)
