# T13 - Subcellular RNA localization

[Bento annotations](https://github.com/ckmah/bento-manuscript/tree/main/data/multilabel_annotations)
and the [study](https://doi.org/10.1186/s13059-024-03217-7) describe
human consensus for MERFISH and seqFISH+. The [T13 study](../../docs/inputs/t13/) reduced 403
consensus rows to 380 platform-cell-gene combinations across 30 cells. Repeated
cells and consensus filtering limit generalization. The study comparator
was unweighted logistic regression on geometric features, holding out all
genes of one cell at a time. Separate controls held out an entire platform
or used only platform and molecule count. These require training labels.

Each data.cases item contains cell and nucleus outlines as ordered xy vertices
and points as RNA xy pairs for one gene. Supply simple polygons without holes,
a nucleus inside the cell and at least one molecule inside the cell. Verify
containment and segmentation upstream. The study shows a schematic key and maps of RNA dots.
The teaching recipe supplies numerical coordinates. The untrained baseline compares nuclear occupancy with
area fraction and measures boundary occupancy within 0.15 equivalent radii.
Its scores can be unstable with few molecules or irregular outlines.

Use binary reference.labels and prediction.scores from 0 to 100, one row per
case in this order: cell_edge, cytoplasmic, none, nuclear, nuclear_edge.
Missing or invalid scores fail. Scores >= 50 count as positive. To compute
the study metric, pool both platforms before calculating F1 for each
pattern and averaging the five scores. Macro and micro F1 use zero for
undefined F1. Exact match requires all five decisions.
Macro AP and AUROC include only labels with both classes and are null when
none qualify. No bootstrap or platform stratification is performed here.
The synthetic example demonstrates the interface only.
