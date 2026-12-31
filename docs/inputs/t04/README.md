# T04 · Cortical domain segmentation

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t04) · [Data source](https://doi.org/10.1038/s41593-020-00787-0) · [Attribution](../../../SOURCES.md)

**Can a generalist model trace the boundaries of named cortical layers on expression maps?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image | One tissue section | DLPFC, 8 sections |

## RGB composites and marker maps

1. **Prepare the data.** Normalize spots, take log1p and calculate principal components from 1,000 variable genes. Smooth at 1.15 spot spacings and stretch each channel between its 1st and 99th percentiles.
2. **Build the input.** Align a PC1–3 RGB composite, an MBP–CUX2–PCP4 composite and six single-gene views. Supply the layer names present in this section and a common coordinate frame.
3. **Request a prediction.** Trace each named layer as an ordered polygon with at least three vertices on 0–1,000 axes.
4. **Score the output.** Assign spots to polygons, resolving overlaps in favor of shallower layers. Count uncovered spots as a separate class. Average the adjusted Rand index over eight annotated sections.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t04` from the repository root to package the input.

**221 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Cortical maps](01.png)](01.png)

*Preview of 01.png · Cortical maps*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Cortical maps | 1280 × 1280 |

<details>
<summary>See the model response from the study</summary>

Layer 3 · first three vertices · `[[0,0],[1000,0],[1000,616]]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{
  "L3": [[0,0],[1000,0],[1000,616],[907,591],[815,552],[724,503],[626,424],[540,378],[444,342],[351,338],[258,359],[168,400],[91,465],[0,537]],
  "L4": [[0,537],[91,465],[168,400],[258,359],[351,338],[444,342],[540,378],[626,424],[724,503],[815,552],[907,591],[1000,616],[1000,755],[905,726],[816,699],[729,650],[638,597],[549,547],[454,518],[359,512],[267,526],[176,557],[92,609],[0,678]],
  "L5": [[0,678],[92,609],[176,557],[267,526],[359,512],[454,518],[549,547],[638,597],[729,650],[816,699],[905,726],[1000,755],[1000,904],[899,864],[816,834],[723,786],[637,732],[551,692],[466,673],[370,665],[282,684],[206,721],[141,785],[0,937]],
  "L6": [[0,937],[141,785],[206,721],[282,684],[370,665],[466,673],[551,692],[637,732],[723,786],[816,834],[899,864],[1000,904],[1000,1000],[895,1000],[775,932],[676,865],[587,817],[498,793],[413,780],[339,790],[272,833],[202,902],[118,1000],[0,1000]],
  "WM": [[118,1000],[202,902],[272,833],[339,790],[413,780],[498,793],[587,817],[676,865],[775,932],[895,1000]]
}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | Adjusted Rand index ↑ |
|:---|---:|
| Generalist model | 0.6192 |
| Smoothed Ward | 0.5448 |

Ward clustering merged spatial neighbors after additional smoothing of the displayed features.

The prompt supplies the names and number of regions. The score measures how closely the predicted boundaries partition tissue into the annotated regions.

Run `llm2bio verify t04` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[GraphST](https://doi.org/10.1038/s41467-023-36796-3) · Literature reference

GraphST reports a median over 12 sections. This evaluation averages eight sections with a fixed tissue mask and a known number of regions.

[Score evidence](../../../src/llm2bio/data/evidence/t04.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=6)
