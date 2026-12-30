# T14 · What changed when a map was added?

Run `python pipelines/layers/replay.py` from the checkout. This checks all 16 endpoints
in the [section plot](https://code2bioinformatics.github.io/LLM2Bio/#approach) against
the paired predictions. It also reports three other controls, boundary errors and
the effect of omitting one section at a time. The script does not train a classifier
or query a model.

[labels.csv](labels.csv) records one row per spot, with a randomized order within
each section. Each record contains the section code, a boundary flag, the annotated
layer and five predicted labels. S1–S4 share one donor and S5–S8 another. Each section
contributes four spots per available layer, including white matter. The six nearest
neighbors define the boundary flag. A different annotated neighbor is sufficient.

| Column | What the prediction used |
| --- | --- |
| `table` | Target coordinates, local marker expression, neighbor means and seven smoothed module scores |
| `map_table` | The same table plus maps colored by gene expression only. Expert layer labels were held out for scoring |
| `outline` | Predicted T04 layer polygons, with the original names |
| `marker` | Largest module score and a fixed module-to-layer mapping |
| `logistic` | A classifier trained on 112 earlier targets using the 23 expression features |

The section mean of macro F1 rose from 0.67392960 to 0.80433673. Both conditions
were correct on 121 spots and both missed 28. Of the remaining 43, the additional
map helped on 35 and hurt on 8. Two of the 28 joint errors changed to a different
incorrect label. Improvements appeared in seven sections. The maps changed the display format
and added expression information from other spots.

See [Maynard et al.](https://doi.org/10.1038/s41593-020-00787-0),
[spatialLIBD](https://research.libd.org/spatialLIBD/) and the [study methods](../../reports/METHODS.md).

## Follow-up with a new sample

The [five-input comparison](context/) uses a new draw from the same study.
Its [figures](../../docs/t14-context/figures.pdf) show three passes over 192 spots,
including the shuffled-map control and both grid formats. The scores above
and the archived predictions remain specific to the original experiment.
