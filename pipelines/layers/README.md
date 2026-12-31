# T14 · Does a whole-section expression map improve layer assignment?

The [T14 study](../../docs/inputs/t14/) scores 192 spots in eight human
prefrontal cortex sections against expert layer annotations. We compute macro F1
within each section and give all eight sections equal weight.

| Question | Comparison | Mean section macro F1 |
| --- | --- | ---: |
| How does the model compare with a supervised baseline? | Map and table vs local logistic regression | 0.80433673 vs 0.55224553 |
| What does the map add for the same model? | Map and table vs table alone | 0.80433673 vs 0.67392960 |

The model sees expression across the whole section. The logistic classifier
learns from labeled spots in a different donor. The second comparison removes
the map while keeping the local table and test spots fixed. Removing the map
changes both the display format and the spatial information available.
The [baseline sensitivity analysis](../../reports/controls.csv) separately
reports 0.7621 for spatial linear discriminant analysis.

## Recompute the baseline comparison and map ablation

From the repository root with the package installed, run either command offline.

```sh
python -m llm2bio verify t14
python pipelines/layers/replay.py
```

The first command verifies the two scores in the main comparison. The
second recalculates all five methods from [paired spot labels](labels.csv)
and checks the map and logistic scores for each section against the catalog.
It also reports the [map ablation](https://code2bioinformatics.github.io/LLM2Bio/#approach),
boundary errors and the effect of omitting each section. Both commands use
recorded predictions without fitting a classifier or querying a model.

The table contains one row per spot in randomized order within each section.
S1–S4 share one donor and S5–S8 another. Each section contributes four spots
per available layer, including white matter. A spot is on a boundary if at
least one of its six nearest neighbors has a different annotation.

| Column | What the prediction used |
| --- | --- |
| `table` | Target coordinates, local marker expression, neighbor means and seven smoothed module scores |
| `map_table` | The same table plus maps colored by gene expression only. Expert layer labels were held out for scoring |
| `outline` | Predicted T04 layer polygons with their assigned names |
| `marker` | Largest module score and a fixed module-to-layer mapping |
| `logistic` | A classifier trained on 112 labeled spots from a separate donor using 23 local expression features |

Both table and map predictions were correct on 121 spots and wrong on 28.
The map corrected 35 assignments and introduced eight errors. Two of the
28 joint errors changed to a different incorrect label. Macro F1 improved
in seven sections. Omitting one section at a time gave mean gains from
0.0853 to 0.1507.

See [Maynard et al.](https://doi.org/10.1038/s41593-020-00787-0),
[spatialLIBD](https://research.libd.org/spatialLIBD/) and the [study methods](../../reports/METHODS.md).

## Spatial shuffle control on a separate draw

The [five-input comparison](context/) uses a separate draw of 192 spots
from the same study. Its [figures](../../docs/t14-context/figures.pdf)
show three readings of the same spots, including a shuffled-map control
and two grid formats. Overlap between the two draws is unknown. We compare
inputs within each draw and report their scores separately.
