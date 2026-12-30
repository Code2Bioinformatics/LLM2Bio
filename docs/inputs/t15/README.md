# T15 · Neighbor pair recovery

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t15) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Which two pairs of sections were neighbors?**

DLPFC, 2 sets of 4 · Image · Four sections from one donor

## Four anonymous marker sheets

1. **Prepare the data.** Use unsmoothed log1p counts per 10,000 UMI and cap each gene at its pooled 99.5th percentile. Center sections separately and scale each long edge to 940 units.
2. **Build the input.** Present the same four markers for sections A–D. Hide acquisition indices. Explain that two neighboring pairs are separated by a larger gap.
3. **Request a prediction.** Group the four letters into two disjoint pairs. Also supply a plausible order, allowing reversal of the anatomical axis.
4. **Score the output.** Require both pairs to match the acquisition record in each donor’s first presentation. Two additional shuffles per donor check consistency.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **167 text tokens** using `o200k_base`. The archived text for this example contains 183. Both counts exclude images and chat formatting.

[![Section A](01.png)](01.png)

*Preview of 01.png · Section A*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Section A | 1200 × 1240 |
| [02.png](02.png) | Section B | 1200 × 1240 |
| [03.png](03.png) | Section C | 1200 × 1240 |
| [04.png](04.png) | Section D | 1200 × 1240 |

<details>
<summary>Reveal the recorded model response</summary>

One donor · paired sections · `["AB","CD"]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{"pairs":["AB","CD"],"order":"ABDC"}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Perfect pairing ↑ | Value |
|:---|---:|
| Generalist model | 1.00000000 |
| Grid matching | 1.00000000 |

Geometric image matching, also 2 of 2 sets.

Only two independent donor sets were available. The score concerns adjacency, regardless of the full order.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t15 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[VALIS](https://doi.org/10.1038/s41467-023-40218-9) · Not run, adaptation needed

VALIS orders histology slides by visual similarity. T15 requires two disjoint pairs from four expression maps per donor.

[Score evidence](../../../src/llm2bio/data/evidence/t15.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=17)
