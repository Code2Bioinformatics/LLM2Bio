# T10 · Which way is RNA changing?

[Read the illustrated study](../docs/LLM2Bio-Single-Cell-Velocity.pdf) · [Inspect the input](../docs/inputs/t10/) · [Download the paired scores](velocity-study.csv) · [Recompute them](../pipelines/velocity/)

An RNA profile describes a cell at a single moment. To ask where a pre-endocrine cell might be heading, we gave a generalist model its spliced RNA levels alongside the distribution of those levels in 3,392 other cells from the developing mouse pancreas. The model returned a signed change for each of eight genes. We compared this direction with the expression difference between the cell and a nearby group of alpha or beta cells.

![An expression atlas of the developing mouse pancreas, highlighting 25 query cells in orange against a blue background](../docs/inputs/t10/02.png)

*The first page of the atlas. Each plot shows coexpression at one age. Orange markers indicate query cells, and darker blue bins contain more background cells. The plots contain no time labels or directional arrows.*

## The comparison depends on what each method sees

We scored the generalist model and three scVelo variants on the same 145 [mouse pancreas cells](../SOURCES.md#mouse-pancreas). For each cell, we computed the cosine between the predicted direction and the eight-gene displacement. A cosine of one means the directions agree, zero indicates perpendicular directions or a zero prediction, and minus one means opposite directions. We then averaged these scores across cells.

| Method | Measurements and context | Mean cosine |
|---|---|---:|
| Generalist model | Spliced RNA for eight targets and eight marker genes, plus an unlabeled atlas | **0.4470** |
| Deterministic scVelo | Rounded spliced and unspliced values for the eight targets, fitted in four groups | 0.1776 |
| Deterministic scVelo | Smoothed values for the full library of 3,696 cells | 0.2958 |
| Deterministic scVelo | Full fit with each coordinate scaled to the units of the reference | 0.3509 |

The grouped scVelo fits used 193 input rows across four pages. Only the 145 query cells shared with the atlas contributed to the score. The atlas prediction aligned more closely with the reference in 108 cells and the grouped fit in 37. With the full fit on the reference scale, those counts were 94 and 51. The scoring target uses expression differences at one age. It has no time unit and gives no direct observation of a cell's subsequent trajectory.

## What changes when the model gets more context?

The atlas and table share the same gene panel and measured values on the query cells. For both sets of cells with unsplit counts, the instructions also differed between the table and atlas. The spliced and unspliced atlas adds a second RNA measurement and a set of phase plots.

| Predicted from | Main 145 | Separate 159 | Split counts, same 159 |
|---|---:|---:|---:|
| Spliced table | 0.2901 | 0.5918 | 0.5284 |
| Spliced atlas | 0.4470 | 0.6743 | 0.6247 |
| Spliced and unspliced atlas | 0.2884 | 0.5316 | — |

The two cell sets come from the same mouse library. The main reference uses neighborhoods defined by the target genes. The other 159 cells use neighborhoods found after excluding displayed genes. Rescoring the original 145 answers with that second definition changes the atlas mean from 0.4470 to 0.6370. Comparisons across input types make sense **within a column**.

For the count split, we used one half of the molecules for the input and the other for scoring. With identical instructions, adding the spliced atlas increased mean cosine by 0.0963. All six pages showed a positive change. A display control varied only the opacity of the background bins. The darker atlas increased the mean by 0.0093, with higher scores for 57 cells, lower scores for 57 and ties for 45.

A separate prompt on those same 159 split-count cells gave explicit developmental stage cues with the spliced table. This is the comparison illustrated on the project page. It scored 0.5810 against 0.5155 for the rescaled scVelo fit. The atlas comparison above used a different prompt shared by its table and image conditions.

How specific is the resulting direction to a particular destination? We kept each query and prediction fixed, then averaged over possible destinations within its assigned branch. The resulting atlas mean was 0.6323, close to the observed 0.6247. Broad cell state and branch identity can therefore explain much of the agreement.

## Do other references give a similar result?

The [cell-cycle experiments](../SOURCES.md#single-cell-direction-controls-and-extensions) use different reference directions. For 96 human RPE1 cells, a curve fitted to other cells provided a direction at each query cell’s fluorescence-derived phase. Adding eight ordered profiles increased mean cosine from 0.3710 to 0.6336. Gaussian matching to the same profiles reached 0.6867.

For 96 mouse embryonic stem cells, differences between groups defined by DNA content supplied three reference directions. The model scored 0.0696 with no profiles, 0.0472 with eight human profiles and 0.2073 with three mouse profiles. In a separate simulation with known derivatives, the model and a calibrated residual scored 0.9175 and 0.9205.

The [replay guide](../pipelines/velocity/) explains these distinct references, the row mapping and the scoring rules. The [study methods](METHODS.md) describe how the task summaries relate to the representation comparisons.
