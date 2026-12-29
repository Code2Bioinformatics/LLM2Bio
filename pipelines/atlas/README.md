# Replay T18 from the masks

Run `python pipelines/atlas/replay.py` at the repository root. The script reads
the masks used by the interactive project page without running JavaScript or
accessing the network. Add `--export atlas.npz` to write an array archive to a
new file. The script never overwrites an existing export.

## What is measured

The section sequence, orientation and positions are known. The stack holds
129 coronal planes, with axes AP, DV and ML and shape 129 by 80 by 114.
Resolution is 100 micrometers. The first plane is index 2 in the 2017 atlas
grid. Anchor indices in this release are 0, 8, ..., 128. They are excluded from
scoring. The other 112 planes share a single reference volume.

The model read 17 known sections and supplied intervals for 16 midpoints.
For each remaining group of three planes, it saw two measured endpoints
and an estimated midpoint. A fixed decoder expanded the 20 by 57 half-brain
grid, mirrored it and clipped the internal masks to the proposed brain.
Every hidden plane in this branch contains a model estimate. The comparison
interpolates signed distance fields between the known coarse planes, using
-6 voxels when a structure is empty. This was a sensitivity control.

For each region, the program computes volumetric Dice over all held-out
planes together. The internal score gives equal weight to the olfactory areas,
striatum, hippocampal formation, thalamus and cerebellum. The whole-brain
score is reported separately. Region masks can overlap. The web preview
uses a color priority when displaying overlaps. The scorer evaluates each bit.

## Format

In [volume.js](../../docs/assets/volume.js), `atlas` is the reduced reference,
`model` the decoded volume and `field` the geometric comparison.
The arrays use run-length encoding as pairs of unsigned bytes (run length,
bit field), then base64. Bit zero is the whole brain. Bits one to five follow
the region order above. These arrays are enough to replay the published
overlap scores. They do not reissue the reader calls.

## Attribution

Derived from the Allen Institute for Brain Science, Allen Mouse Brain Common
Coordinate Framework v3, 2017 annotation. See [Wang et al., Cell, 2020](https://doi.org/10.1016/j.cell.2020.04.007)
and the [source atlas](https://download.alleninstitute.org/informatics-archive/current-release/mouse_ccf/annotation/ccf_2017/).
Use of these derivatives is subject to the Allen Institute
[Terms of Use](https://alleninstitute.org/legal/terms-of-use) and
[Citation Policy](https://alleninstitute.org/legal/citation-policy).
This example is provided for noncommercial research.
