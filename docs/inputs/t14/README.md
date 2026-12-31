# T14 · Spot layer assignment

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t14) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Which cortical layer contains each marked spot given its local RNA values and the whole-section maps?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | 14 marked spots | DLPFC, 192 spots |

## Full section with local RNA values

1. **Prepare the data.** Take log1p counts per 10,000 spot UMI. Keep the target and the six-neighbor mean separate. Average three standardized smoothed markers per module and rescale section percentiles 1–99 to 0–100.
2. **Build the input.** Mark the query spots on whole-section expression maps. Supply their coordinates and seven module scores. For eight genes, show each spot’s expression alongside the mean of its six nearest neighbors.
3. **Request a prediction.** Return one of the layer labels listed for the section or WM for white matter at every numbered spot. Labels may repeat.
4. **Score the output.** Compare with expert labels for 192 spots. Average F1 over layers in each section, then weight all eight sections equally.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t14` from the repository root to package the input.

**1,754 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Section and targets](01.png)](01.png)

*Preview of 01.png · Section and targets*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Section and targets | 1660 × 1480 |

<details>
<summary>See the model response from the study</summary>

Spots 01–04 · `["L6","L3","L5","L2"]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
["L6","L3","L5","L2","L1","L6","L2","L4","L2","L4","L1","L2","WM","L3"]
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Section macro F1 ↑ |
|:---|---:|
| Generalist model | 0.8043 |
| Local logistic | 0.5522 |

Logistic regression used local expression features and labels from 112 spots in a different donor.

The map adds tissue context beyond the local table. Changing the display also changes how much of the tissue the model can see.

Run `llm2bio verify t14` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[CeLEry](https://doi.org/10.1038/s41467-023-39895-3) · Literature reference

CeLEry reports top-1 and top-2 layer accuracy. This task scores one label per spot with macro F1 across 192 spots from two held-out donors.

[Score evidence](../../../src/llm2bio/data/evidence/t14-paired.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=16)
