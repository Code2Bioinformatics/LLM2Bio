# T33 · Live-seq pair ordering

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t33) · [Data source](https://www.nature.com/articles/s41586-022-05046-9) · [Attribution](../../../SOURCES.md)

**Which RNA sample in each pair was collected later, given a heatmap of early and day-2 references?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | Nine pairs and 25 references | Live-seq, 9 pair IDs |

## Paired columns with stage references

1. **Prepare the data.** Choose 48 genes by the contrast between reference stages. Take log1p counts per 10,000, standardize each gene against its reference mean and standard deviation, then double each z-score, round and clip to ±4.
2. **Build the input.** Shuffle the anonymous gene rows. Show 12 early and 13 day-2 reference samples on the left of the heatmap and the A and B columns for each query pair on the right.
3. **Request a prediction.** Choose the later sample in each pair and give confidence from 50 to 100. Do not impose a quota on A or B.
4. **Score the output.** Compare each choice with the recorded stage and sampling order. Compute accuracy across the nine pair identifiers in the data.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t33` from the repository root to package the input.

**233 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![References and pairs](01.png)](01.png)

*Preview of 01.png · References and pairs*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | References and pairs | 1512 × 1404 |

<details>
<summary>See the model response from the study</summary>

First pair · later sample and confidence · `01,A,98`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
id,late,confidence
01,A,98
02,A,99
03,B,91
04,A,97
05,A,98
06,A,84
07,B,99
08,B,99
09,A,99
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Pair accuracy ↑ |
|:---|---:|
| Generalist model | 1.0000 |
| Stage centroid | 1.0000 |

The stage-centroid rule identified the later sample for all nine pair identifiers.

The source paper confirms eight individually tracked pairs by barcode. Their correspondence to the nine scored identifiers is unresolved. The score therefore measures sample ordering without establishing nine same-cell trajectories.

Run `llm2bio verify t33` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[scmap](https://doi.org/10.1038/nmeth.4644) · Literature reference

scmap projects individual cells onto reference labels. Here each pair requires one later sample. The source paper reports eight barcode-confirmed pairs, while the data provide nine pair identifiers for scoring.

[Score evidence](../../../src/llm2bio/data/evidence/t33-paired.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=35)
