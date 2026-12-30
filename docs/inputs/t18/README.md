# T18 · Known-order 3D reconstruction

[All 38 tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t18) · [Data source](https://doi.org/10.1016/j.cell.2020.04.007) · [Attribution](../../../SOURCES.md)

**Can the model fill in missing planes between 17 ordered brain sections?**

Allen CCFv3, 112 planes · Image + table · Three missing planes in one gap

## Ordered planes and row intervals

1. **Prepare the data.** Keep the section order fixed. Encode one brain hemisphere as 20 rows by 57 columns from the midline outward. Describe the outline and five inner structures with inclusive start and end columns.
2. **Build the input.** Show maps and occupied intervals at known planes. The first pass estimates 16 midplanes from 17 anchors. The second pass uses these estimates to fill the remaining gaps.
3. **Request a prediction.** For every missing plane, output a list of intervals for each occupied row and structure. Omit empty rows. In this example plane 6 is an earlier prediction.
4. **Score the output.** Decode the 112 predicted half-planes, mirror them and stack the masks. Average volumetric Dice over the five internal structures on missing planes only.

## Try the example

Send [prompt.txt](prompt.txt) and the numbered images below in file order. Keep the recorded answer and evaluation files separate. The website offers the same input as a ZIP file.

The English prompt contains **587 text tokens** using `o200k_base`. The archived text for this example contains 632. Both counts exclude images and chat formatting.

[![Planes 2, 6 and 10](01.png)](01.png)

*Preview of 01.png · Planes 2, 6 and 10*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Planes 2, 6 and 10 | 1750 × 494 |

<details>
<summary>Reveal the recorded model response</summary>

Plane 3 · brain outline, row 7 · `[5,8]`

The file below contains the model’s historical answer to this example. Individual predictions can be wrong.

```text
{
  "3": {
    "Brain": {
      "7": [5, 8],
      "8": [1, 13],
      "9": [1, 15],
      "10": [1, 16],
      "11": [1, 16],
      "12": [1, 15],
      "13": [3, 13],
      "14": [6, 12]
    },
    "OLF": {
      "7": [5, 8],
      "8": [1, 13],
      "9": [1, 15],
      "10": [1, 15],
      "11": [1, 13],
      "12": [2, 11],
      "13": [6, 8]
    }
  },
  "4": {
    "Brain": {
      "7": [3, 10],
      "8": [1, 15],
      "9": [0, 16],
      "10": [0, 17],
      "11": [0, 17],
      "12": [1, 16],
      "13": [2, 14],
      "14": [4, 13],
      "15": [8, 10]
    },
    "OLF": {
      "7": [3, 10],
      "8": [1, 15],
      "9": [1, 16],
      "10": [1, 16],
      "11": [1, 14],
      "12": [2, 12],
      "13": [5, 10]
    }
  },
  "5": {
    "Brain": {
      "7": [2, 12],
      "8": [0, 16],
      "9": [0, 17],
      "10": [0, 18],
      "11": [0, 18],
      "12": [0, 17],
      "13": [1, 15],
      "14": [3, 14],
      "15": [6, 10]
    },
    "OLF": {
      "7": [2, 12],
      "8": [1, 16],
      "9": [1, 17],
      "10": [1, 17],
      "11": [1, 15],
      "12": [2, 13],
      "13": [4, 11]
    }
  }
}
```

[Plain text](response.txt)

</details>

## Evaluation across the study

| Internal Dice ↑ | Value |
|:---|---:|
| Generalist model | 0.85827577 |
| Distance fields | 0.85815924 |

Signed-distance interpolation with absent regions at −6 voxels.

The input has known order and spacing. The score excludes the outer outline and any planes filled by conventional interpolation.

The register contains one eligible design for this endpoint.

Run `llm2bio verify t18 --edition selected` to recompute both reported scores from the saved evidence. The example alone covers only the cases in its prompt.

### Related published method

[Shape-based interpolation](https://doi.org/10.1109/42.52980) · Local implementation of principle

The local implementation represents a missing region by a distance of minus six voxels. This convention is a local sensitivity choice.

[Score evidence](../../../src/llm2bio/data/evidence/t18.json) · [All results](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=20)
