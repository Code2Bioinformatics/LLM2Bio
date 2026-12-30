# T04 | Cortical domain outlines

The original eight sections from two donors had 33,317 tissue spots. The
33,086 labeled spots entered scoring. The allowed five or seven layers
were supplied in advance. The task evaluates boundaries given the layer count.

Supply data.xy, data.layers in superficial-to-deep order and one row of
data.features per spot in this order: PC1 PC2 PC3 MBP CUX2 PCP4 RELN RORB TLE4.
Use precomputed PCs and log1p counts per 10,000. The numeric panel replaces
the original RGB and marker images. Gaussian smoothing uses 1.15 median
spot spacings and a three-sigma cutoff, followed by 1st-99th percentile scaling.

Reference repeats xy and layers and provides aligned labels (empty string
or null for unannotated spots). Prediction maps each name to an ordered
polygon. Even-odd fill includes edges. First listed layer wins overlaps.
Uncovered spots share an extra class. Primary adjusted Rand index (ARI)
ignores class names, so also inspect named accuracy, coverage and counts.
The release averages section ARIs equally and compares the polygons with
a follow-up Ward clustering control that used additional smoothing and
a spatial neighbor graph. Earlier k-means controls clustered coordinates,
30 PCs or standardized panel channels. `panel_control(data, reference)`
runs the last with a fixed seed on numeric channels. `baseline(data)`
draws equal-depth bands oriented by MBP and assumes roughly horizontal
layers. Neither portable control fits the Ward model.

## Data and scope

Public background and section annotations come from the human DLPFC
Visium [spatialLIBD project](https://research.libd.org/spatialLIBD/)
and [reference archive](https://zenodo.org/records/7591162).
Use distinct [x,y] rows on a 0-1000 square with y increasing downward.
This portable reference implementation scores one section or item at
a time. The example is synthetic and carries no experimental result.
Invalid or missing predictions raise ValueError.
