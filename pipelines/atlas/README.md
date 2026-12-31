# T18 · Can ordered atlas sections recover missing brain structures?

The [T18 study](../../docs/inputs/t18/) holds out 112 planes from a single
mouse brain atlas. The model and a geometric interpolation control have
similar mean Dice scores across five internal structures. The whole-brain
outline is scored separately. Larger values mean greater overlap.

| Masks scored on hidden planes | Model | Signed-distance interpolation |
| --- | ---: | ---: |
| Five internal structures, equal weight | 0.85827577 | 0.85815924 |
| Whole-brain outline | 0.96789578 | 0.96863762 |

## Recompute the comparison offline

From the repository root with the package installed, verify the five
regional contributions or recalculate the overlaps from the masks.

```sh
python -m llm2bio verify t18
python pipelines/atlas/replay.py
```

The second command reads the masks used by the interactive project page
without running JavaScript or accessing the network. Add `--export atlas.npz`
to write an array archive. The script never overwrites an existing export.

## Which planes and regions count?

The section sequence, orientation and positions are known. The stack holds
129 coronal planes, with axes AP, DV and ML and shape 129 by 80 by 114.
Resolution is 100 micrometers. The first plane is index 2 in the 2017 atlas
grid. The 17 anchor indices are 0, 8, ..., 128. They are excluded from
scoring. The other 112 planes share a single reference volume.

The model read 17 known sections and supplied intervals for 16 midpoints.
For each remaining group of three planes, it saw two measured endpoints
and an estimated midpoint. A fixed decoder expanded the 20 by 57 half-brain
grid, mirrored it and clipped the internal masks to the proposed brain.
The model estimated every hidden plane. The geometric control interpolates
signed distance fields between the anchor planes and assigns −6 voxels to
structures absent from an anchor. This convention can affect the overlap.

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
the region order above. The scorer computes overlap directly
from these arrays without querying a model.

## Attribution

Derived from the Allen Institute for Brain Science, Allen Mouse Brain Common
Coordinate Framework v3, 2017 annotation. See [Wang et al., Cell, 2020](https://doi.org/10.1016/j.cell.2020.04.007)
and the [source atlas](https://download.alleninstitute.org/informatics-archive/current-release/mouse_ccf/annotation/ccf_2017/).
Use of these derivatives is subject to the Allen Institute
[Terms of Use](https://alleninstitute.org/legal/terms-of-use) and
[Citation Policy](https://alleninstitute.org/legal/citation-policy).
This example is provided for noncommercial research.
