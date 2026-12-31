# T19 · Spatial dynamics

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t19) · [Data source](https://doi.org/10.1126/science.abp9444) · [Attribution](../../../SOURCES.md)

**Can maps from days 2 and 20 recover spatial patterns on days 5, 10 and 15 after brain injury?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | One signal at two observed dates | ARTISTA, 3 hidden days |

## Endpoint heatmaps and integer grids

1. **Prepare the data.** Orient each section consistently, trim the coordinate ranges to percentiles 0.5–99.5 and divide the field into an 8 × 16 grid. In each bin, count cells or sum their mean log1p expression over a three-gene group. Scale each observed grid to 10,000 units.
2. **Build the input.** Show days 2 and 20 as heatmaps with their exact grids. Days 5, 10 and 15 stay hidden. The example uses ATF3, TNC and S100A10.
3. **Request a prediction.** Supply one 8 × 16 grid of nonnegative integer weights per missing day. The evaluator normalizes each predicted grid separately.
4. **Score the output.** Compute base-2 Jensen–Shannon distance from each measured distribution. Average 12 distances across three missing days and four signals covering cell density and three marker groups.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t19` from the repository root to package the input.

**741 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Observed days](01.png)](01.png)

*Preview of 01.png · Observed days*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Observed days | 1440 × 375 |

<details>
<summary>See the model response from the study</summary>

Day 5 · first row · `[0,2,5,14,28,36,10,9,18,36,205,81,588,344,94,10]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

```text
{
  "5": [
    [0, 2, 5, 14, 28, 36, 10, 9, 18, 36, 205, 81, 588, 344, 94, 10],
    [2, 10, 28, 56, 108, 129, 31, 6, 32, 61, 313, 86, 434, 181, 71, 39],
    [24, 46, 88, 106, 106, 108, 34, 5, 26, 78, 226, 189, 195, 176, 73, 50],
    [26, 43, 68, 89, 175, 51, 26, 6, 19, 74, 149, 324, 153, 86, 43, 33],
    [21, 38, 59, 89, 181, 62, 29, 7, 16, 51, 118, 303, 143, 76, 32, 27],
    [17, 29, 79, 89, 179, 141, 52, 12, 15, 56, 211, 254, 129, 68, 22, 10],
    [9, 22, 78, 108, 178, 161, 54, 19, 23, 58, 202, 166, 78, 28, 7, 0],
    [0, 3, 21, 41, 81, 71, 21, 7, 16, 21, 35, 40, 25, 9, 1, 0]
  ],
  "10": [
    [0, 1, 4, 9, 21, 20, 7, 5, 13, 42, 161, 159, 383, 306, 96, 13],
    [1, 9, 31, 58, 87, 81, 23, 6, 23, 82, 345, 186, 370, 243, 101, 38],
    [22, 54, 94, 91, 128, 89, 31, 8, 36, 92, 282, 155, 151, 202, 99, 57],
    [37, 66, 69, 60, 168, 61, 34, 12, 28, 80, 196, 269, 135, 109, 79, 42],
    [36, 78, 78, 63, 187, 77, 33, 9, 22, 63, 150, 239, 149, 101, 54, 22],
    [26, 57, 104, 81, 156, 158, 72, 20, 23, 71, 166, 224, 162, 85, 30, 7],
    [19, 29, 98, 145, 192, 145, 61, 26, 29, 50, 126, 132, 77, 31, 5, 0],
    [0, 5, 29, 58, 120, 82, 25, 15, 10, 18, 26, 24, 15, 6, 0, 0]
  ],
  "15": [
    [0, 0, 2, 6, 15, 10, 4, 3, 11, 33, 101, 167, 265, 294, 86, 13],
    [0, 6, 32, 57, 74, 47, 16, 5, 17, 84, 351, 190, 313, 268, 128, 36],
    [18, 59, 99, 86, 145, 78, 28, 10, 46, 105, 309, 91, 106, 235, 121, 64],
    [48, 89, 64, 32, 171, 69, 39, 20, 33, 83, 225, 232, 107, 126, 105, 48],
    [48, 112, 87, 39, 203, 84, 31, 9, 29, 71, 146, 179, 141, 118, 74, 16],
    [33, 81, 133, 63, 133, 167, 96, 26, 31, 88, 133, 200, 182, 100, 34, 5],
    [26, 27, 114, 179, 198, 135, 64, 39, 32, 39, 77, 110, 74, 29, 2, 0],
    [1, 5, 33, 67, 152, 94, 27, 22, 5, 14, 16, 13, 9, 2, 0, 0]
  ]
}
```

[Plain text](response.txt)

</details>

## Full evaluation

| Method | JS distance ↓ |
|:---|---:|
| Generalist model | 0.2842 |
| Endpoint mean | 0.2839 |

The control used the unweighted mean of the two endpoint distributions for every missing day.

Each day comes from a different tissue section. The separate animation illustrates inferred motion and contributes no score. The measurements cannot establish individual cell trajectories.

Run `llm2bio verify t19` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[stVCR](https://doi.org/10.1038/s41592-026-03010-3) · Literature reference

The stVCR example uses five cell-level snapshots from ARTISTA. Here only gridded measurements from days 2 and 20 are visible.

[Score evidence](../../../src/llm2bio/data/evidence/t19.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=21)
