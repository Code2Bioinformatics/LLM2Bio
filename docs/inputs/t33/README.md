# T33 · Live-seq pair ordering

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t33) · [Data source](https://www.nature.com/articles/s41586-022-05046-9) · [Attribution](../../../SOURCES.md)

**Which of two paired RNA records was collected later?**

Live-seq, 9 pair IDs · Image · Nine pairs and 25 references

## Paired columns with stage references

1. **Prepare the data.** Choose 48 genes by the reference-stage contrast. Take log1p counts per 10,000, standardize by reference means and SDs, round twice each z-score and clip to ±4.
2. **Build the input.** Shuffle and anonymize genes. Show twelve early and thirteen day-2 references on the left of the heatmap. Show both columns A and B of each query pair on the right.
3. **Request a prediction.** Choose the later sample in each pair and give confidence from 50 to 100. Do not impose a quota on A or B.
4. **Score the output.** Check the chosen column against the recorded stage and sampling order. Score accuracy over the nine archive pair identifiers.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **233 text tokens** using `o200k_base`. The archived text for this example contains 498. Both counts exclude images and chat formatting.

[![References and pairs](01.png)](01.png)

*Preview of 01.png · References and pairs*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | References and pairs | 1512 × 1404 |

<details>
<summary>Reveal the recorded model response</summary>

First pair · later sample and confidence · `01,A,98`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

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

## Evaluation across the study

| Pair accuracy ↑ | Value |
|:---|---:|
| Generalist model | 1.00000000 |
| Stage centroid | 1.00000000 |

Nearest stage centroid, 9 of 9 correct.

The paper confirms eight individually tracked pairs. The nine archive identifiers are the evaluation units here.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t33 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[scmap](https://doi.org/10.1038/nmeth.4644) · Not run, adaptation needed

Reference projection gives a label per cell. The task forces a choice within each pair. The source paper confirmed eight pairs by barcode.

[Score evidence](../../../src/llm2bio/data/evidence/handbook-t33.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=35)
