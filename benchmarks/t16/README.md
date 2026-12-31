# T16 | Choose the better of two cortical segmentations

The [T16 study](../../docs/inputs/t16/) generated 144 candidate distortions per section from manual
labels on 33,086 annotated spots across eight sections and two donors.
In each of 16 questions, **both candidates were distorted**. The correct
choice had the higher adjusted Rand index (ARI) against the hidden labels.
The ARI gap was at least 0.08. Smoothness was the fraction of directed links
to the six nearest neighbors that joined spots with the same candidate
label. The absolute smoothness gap was positive and at most 0.002.

Each section supplied two pairs with no candidate reused. The smoother
candidate won once and lost once, giving the smoothness control 8/16 by
design. These distortions of measured data provide no estimate of how often
segmentation pipelines fail on new tissue. Restricting the display to
annotated spots also reveals the extent of the annotation.

Supply data.xy, data.features (PC1 PC2 PC3 MBP CUX2 PCP4, using log1p
counts per 10,000 for genes) and two candidate integer arrays A and B
using the same set of codes and spot order. Smoothed, percentile-scaled
numeric channels replace RGB panels. For offline construction, call
warp(xy, labels, amplitude, angle, phase) twice on integer annotations.
It uses sinusoidal displacement in spot spacings, angles in radians and
Gaussian voting among up to 16 nearest spots. Randomize side assignment.
The portable generator uses orthogonal wave and displacement directions
with no constant offset. It omits the original pool matching, class-size
and change filters. Two calls do not guarantee an eligible pair.

Reference repeats A and B with manual labels in spot order. Predict
choice as A or B. The scorer rejects ARI margins below 0.08. It has no
coordinates to check smoothness matching or balance. Average accuracy
across pairs in the balanced design. The baseline
chooses larger within-region agreement over up to six nearest neighbors,
breaking ties toward A. The synthetic test includes one perfect candidate.
In the study both candidates contained distortions.

## Data and scope

Public background and section annotations come from the human DLPFC
Visium [spatialLIBD project](https://research.libd.org/spatialLIBD/)
and [reference archive](https://zenodo.org/records/7591162).
Use distinct [x,y] rows on a 0-1000 square with y increasing downward.
This portable reference implementation scores one section or item at
a time. The example is synthetic and carries no experimental result.
Invalid or missing predictions raise ValueError.
