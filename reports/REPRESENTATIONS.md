# Biological data representation

What does a picture add to a table? A map of human cortex showed a multimodal language model how far bands of gene expression extended beyond each sampled spot. The model assigned **27 more spots** to the correct layer or white matter. In a separate task, curves traced numbers already in the table. With the same instructions and row order, the model made **two corrections and two new errors**.

These comparisons ask two questions. What biological information does a representation make available? How much does it help to redraw information the model already has?

![Paired counts of errors corrected and new errors. Islet markers corrected 43 and introduced 1, cortical maps 35 and 8, microscopy 24 and 4, and profile curves 2 and 2.](figures/paired-inputs.svg)

Each row follows the same targets across two readings. Bars count new errors (left) and corrections (right). The [paired counts](paired-inputs.csv) also include targets missed both times. In T14, two spots changed from one wrong layer to another.

## Which genes distinguish an islet cell?

In [T06](../docs/inputs/t06/), we hid four hormone genes (*GCG*, *INS*, *SST* and *PPY*). From each islet cell’s 20 most abundant remaining genes, the model matched the published cell-type label for **53 of 96 cells**. A common panel of 32 standardized markers raised that count to **95**. Of the 43 corrections, 22 came from pancreatic polypeptide cells and 19 from delta cells.

The panel changed both the genes and their scale. Did the model need the markers grouped by cell type? Shuffling columns and removing group headings and averages left **all 96 predictions unchanged**. The model and a nearest-centroid classifier trained on other donors both mistook the same alpha cell for a pancreatic polypeptide cell.

## What lies beyond the target?

In [T14](../docs/inputs/t14/), both readings supplied coordinates, local RNA measurements, neighborhood means and seven marker scores in the same order. Only the second included expression maps of the full section. Expert layer labels stayed hidden.

Correct assignments rose from **129 to 156 of 192 spots** across two donors. Layers 4 and 5 accounted for 14 of the 27 additional correct calls. Mean macro F1, weighting sections equally, rose from **0.6739 to 0.8043**. Seven of eight sections improved. On the remaining section, both inputs gave 21 correct calls out of 28. The [distribution of errors across layers](../pipelines/layers/labels.csv) shifted and F1 fell slightly.

In [T31](../docs/inputs/t31/), the model predicted which of two U87 cells would divide in the next hour. Both readings reversed the original A and B labels and used identical instructions, trajectories, neighborhood tables and page layouts. Adding phase-contrast and nuclear images taken 120, 60 and 15 minutes before the cutoff raised the correct count from **31 to 51 of 60 pairs**. All four microscope fields showed gains. The 60 pairs included 48 distinct branching lineages.

Images alone gave **46 of 60** in a different layout with a shorter prompt. That comparison leaves the contribution of motion uncertain. With both inputs, exchanging A and B and shuffling the pairs preserved the model’s choice of physical cell in 58 of 60 pairs.

## How stable are the differences across readings?

In [T28](../docs/inputs/t28/), the model matched four anonymous response profiles to four CD4 T cell candidates in each of 20 groups. One comparison gave **65 of 80** with tables and **70 of 80** with curves and sign strips added. The instructions also changed, and each session covered four groups instead of two.

The display control held the instructions, values and shuffled order fixed across conditions. With and without the plots, the model recovered **68 of 80** matches and solved 15 groups in full. The plots gained two matches in one group and lost two in another. Each candidate could be used only once, so the four matches within a group depend on one another.

In [T24](../docs/inputs/t24/), the model predicted surface protein levels from RNA. With 16 cells per page, adding RNA and protein distributions from 4,158 reference cells lowered mean Spearman correlation across eight proteins from **0.4963 to 0.4833**. With the same 96 query cells regrouped into pages of 24, the correlation rose from **0.5048 to 0.5253**. Separate sessions read each input, so we cannot isolate the effect of page size.

## Does a representation carry over to another study?

Repeated readings measure sensitivity to the input on particular cases. [T02](../docs/inputs/t02/) also tested a representation across two independent time courses. We compared bars for 16 genes with summaries of 32 markers grouped by developmental stage. Each summary combined expression smoothed over neighboring cells with the fraction of markers detected in the cell itself.

| Cells ordered by developmental progress | Marker bars | Stage summaries |
|:---|---:|---:|
| 578 held-out H9 cells from the Chu study | 0.7265 | 0.8503 |
| 384 induced pluripotent stem cells from 32 donors in the Cuomo study | 0.7294 | 0.7671 |

Values are Kendall’s τ-b against collection time. In the independent Cuomo study, most of the gain in pairwise ordering came from distinguishing days 2 and 3. Correct ordering rose from **66.0% to 77.8%** for those pairs, with half credit for ties.

An exploratory extension combined marker traces and stage summaries with daily reference profiles from 32 other donors. It reached **0.7841** on the same 384 cells. This comparison measures sensitivity to the input within the Cuomo sample.

## Evidence and scope

The [38-task results](RESULTS.md) use each task’s own metric. The [condition table](representations.csv) lists 143 inputs evaluated for that summary. This analysis also draws on controls outside the table, including the grouped islet panel and the top-20 gene lists. The [methods](METHODS.md) describe sampling and scoring.

The [preprint](https://doi.org/10.13140/RG.2.2.24864.42240) covers islet markers on S12, time courses on S17 and E4, layers on S28–S30, response matching and division on S58–S59, and reference profiles on E63–E64. The matched T28 shuffle is a separate control in the [paired data](paired-inputs.csv).
