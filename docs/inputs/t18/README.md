# T18 · Known-order 3D reconstruction

[All tasks](../) · [Interactive example](https://code2bioinformatics.github.io/LLM2Bio/#input-t18) · [Data source](https://doi.org/10.1016/j.cell.2020.04.007) · [Attribution](../../../SOURCES.md)

**Can a generalist model reconstruct missing brain structures between 17 ordered atlas planes?**

| Input format | Example | Full evaluation |
|:---|:---|:---|
| Image + table | Three missing planes in one gap | Allen CCFv3, 112 planes |

## Ordered planes and row intervals

1. **Prepare the data.** Keep the section order fixed. Encode one brain hemisphere as 20 rows by 57 columns from the midline outward. Describe the outline and five inner structures with inclusive start and end columns.
2. **Build the input.** Show maps and occupied row intervals at known planes. First estimate 16 midplanes from 17 anchors. Then use the anchors and estimated midplanes to fill the remaining gaps in groups of three.
3. **Request a prediction.** For every missing plane, output inclusive intervals for each occupied row and structure. Omit empty rows and structures. In this example, plane 6 comes from the first pass.
4. **Score the output.** Decode and mirror 112 predicted half-planes, then stack the masks. Pool voxel counts across missing planes for each internal structure and average the five Dice coefficients.

## Try the English example

Send [prompt.txt](prompt.txt) and the image. Keep the response and evaluation files separate. Run `python scripts/pack_input.py t18` from the repository root to package the input.

**587 text tokens** in the English prompt (`o200k_base`, excluding images and chat formatting).

[![Planes 2, 6 and 10](01.png)](01.png)

*Preview of 01.png · Planes 2, 6 and 10*

| File | Content | Pixels |
|:---|:---|---:|
| [01.png](01.png) | Planes 2, 6 and 10 | 1750 × 494 |

<details>
<summary>See the model response from the study</summary>

Plane 3 · brain outline, row 7 · `[5,8]`

The response comes from the research session. We [adapted the instructions](../) for the English example.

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

## Full evaluation

| Method | Internal Dice ↑ |
|:---|---:|
| Generalist model | 0.8583 |
| Distance fields | 0.8582 |

Signed-distance interpolation assigned a distance of −6 voxels to regions absent from an anchor plane.

Order and spacing are known. The five structures come from one atlas. The score excludes the 17 anchors and the outer brain contour.

Run `llm2bio verify t18` to recompute both scores from the saved evidence. See [study methods](../../../reports/METHODS.md) for the comparison design and aggregation rules.

### Related published method

[Shape-based interpolation](https://doi.org/10.1109/42.52980) · Local implementation

The local implementation interpolates signed distances between known contours. The choice of −6 voxels for an absent region affects the result.

[Score evidence](../../../src/llm2bio/data/evidence/t18.json) · [Full-precision scores](../../results-38.csv) · [Guide PDF](https://code2bioinformatics.github.io/LLM2Bio/LLM2Bio-Task-Tokenization.pdf#page=20)
