# T14 follow-up · What does a section map add?

Adding an aligned section map to the same table raised mean macro F1 from
**0.7480 to 0.8276**. Across three readings of 192 spots, the map corrected
66 calls and introduced 21 errors. That amounts to 15 more correct calls per
pass on average. Seven of the eight sections improved. R6 fell by 0.0401.

[Five figures (PDF)](../../../docs/t14-context/figures.pdf) ·
[Interactive explorer](https://code2bioinformatics.github.io/LLM2Bio/t14-context/) ·
[Paired predictions (CSV)](../../../docs/t14-context/spots.csv) ·
[Marker check (PDF)](../../../docs/t14-context/markers.pdf) ·
[Frozen design](DESIGN.md) · [Original T14 records](../)

This exploratory follow-up draws spots again from the same public DLPFC study.
The [original experiment](../) used Chinese prompts and reported 0.6739 with
the table and 0.8043 with the map. The [published example](../../../docs/inputs/t14/)
covers 14 marked spots. The original 192-spot barcode list is unavailable.
The follow-up therefore reports its scores separately from the original sample.

![One measured channel, scores in five conditions and error transitions in all six paired comparisons.](../../../docs/t14-context/overview.png)

## Reading the comparisons

Every input included the same local table with coordinates, grid indices, seven
smoothed module scores, eight expression measurements and their six-neighbour
means. The model saw the layer names and marker associations. Map colors
encoded gene expression only. Expert layer assignments were held out for scoring.
Each image included a target-position panel. I, J, B and D added information about other
locations, covering seven marker modules and three principal components.

| Input | Added to the table | Mean macro F1 | Correct / 576 | Accuracy | Repeat agreement |
| --- | --- | ---: | ---: | ---: | ---: |
| A | Nothing | 0.7480 | 434 | 75.35% | 89.06% |
| I | Aligned map of tissue spots | 0.8276 | 479 | 83.16% | 91.67% |
| J | Spatially shuffled map | 0.7139 | 412 | 71.53% | 82.64% |
| B | Numbered 16 × 16 grid image | 0.8396 | 481 | 83.51% | 89.93% |
| D | The same grids as digits | 0.8489 | 488 | 84.72% | 90.63% |

**How much did the map add?** A, I and J had byte-identical prompt text within
each page. The I − A differences were +0.0637, +0.0894 and +0.0860 over the
three passes. Across donors they were +0.0964 and +0.0629. Omitting any one
section left an improvement of +0.0645 to +0.0968. The range describes
sensitivity to omitting one of these eight sections.

**What did shuffling disrupt?** A single permutation per section moved intact
ten-channel vectors among tissue positions. Both pages and all readings reused
that permutation. The shuffled map scored below the table by 0.0341.
Consequently the 0.1138 gap between I and J includes both the aligned map's
gain and the shuffled map's loss. The shuffle also breaks agreement with local
values in the table. This contrast measures the combined change in spatial
organization and agreement with the table.

**How do the two grid formats compare?** B − D was −0.0240, −0.0198 and +0.0159 across
passes, and −0.0334 and +0.0148 across donors. Digits gave seven more correct
calls overall. The direction varied, and equivalence remains untested. In the
submitted files, all 37,700 occupied cells and 3,260 blanks matched across 16
page presentations. The two pages per section reuse grid values. Both grid
inputs included extra instructions. Graphical location cues, input lengths and
effective resolution can differ between formats.

**Could the reader simply pick the highest marker score?** The
[post hoc marker check](MARKERS.md) found 54 spots where even a tie in
either the table or the grid could not give the correct layer. Across
three passes on those spots, the table gave 87 correct calls and the
aligned map gave 111 out of 162. Donor 1 accounted for 21 of the 24 net
gains. The check uses additional [derived module scores](../../../docs/t14-context/markers.csv)
and leaves the original five-input estimates unchanged.

## Figure guide

1. **Inputs and changes in correctness.** The M1 examples show the same
   288 × 288 pixel region from each of three original input images for R1, with
   the 16 lines of D transcribed verbatim. The crop excludes axes, adjacent
   channels and the target panel. Colours and intensities are unchanged. Points
   show pass scores, diamonds their mean and lines the observed span. A positive
   difference favours the first input. A correction means the second input was
   wrong and the first was correct. Both input conditions were read independently.
2. **Section sensitivity.** Each row of the heat map compares the same
   sections. The overall mean gives equal weight to all sections. Removing
   each section in turn yields eight seven-section estimates per comparison.
3. **Errors by layer and boundary.** L4 and L5 together accounted for 29 of
   the 45 net additional correct calls in I versus A. These layers started
   with 86 errors in A. Boundary spots still accounted for 56 of 97 errors
   in I. The last two rows or columns regroup the same spots.
4. **Spots.** Counting each target once, 37 had more correct readings in I
   than A, 13 had fewer and 142 tied. Six went from zero to three correct
   readings. One changed in the reverse direction. Ties can conceal different
   wrong answers. The pale silhouettes show approximate tissue coverage from
   33,086 annotated positions, drawn as overlapping discs and downsampled.
5. **Confusion matrices and pairing.** L5 was called L6 in 28 of 96 judgments
   with A and 21 of 96 with I. The last matrix shows count changes. Across
   the six ways of matching the three passes globally, I − A corrections
   ranged from 65 to 70 and losses from 20 to 25. The net stayed at +45.

The first two figures cover the planned contrasts and sensitivity checks.
Layer, boundary, spot, confusion and alternative pairing views are descriptive
analyses of existing responses.

## Data and methods

- **Sampling.** Four spots per available reference class, including white
  matter, were selected without replacement in each section (draw seed
  `29122026`). Donor D1 contributed four 28-spot sections (R1–R4). D2
  contributed four 20-spot sections (R5–R8). These are study codes. No new
  donors were tested. The [T14 recipe](../../../benchmarks/t14/) describes
  feature preparation and the metric.
- **Collection.** A local design record was frozen before the first formal
  request in this extension, after earlier work on the same draw. There was
  no public preregistration. On 30 December 2026 the Codex 0.180.0 client
  reported `gpt-6.3-astra`, `persistent` effort and the configured provider
  label `packycode`. This identifies the client configuration. The backend
  weights and historical snapshot could not be verified. Each reading used
  a fresh single-turn session without tools or feedback. A/I/J and B/D were
  shuffled in separate blocks within a pass. All 240 first responses were
  valid. The client flagged one unrecognised configuration setting per request.
  No retries, provider changes or tool use were observed.
- **Scoring.** Join the two pages in a section before computing each class
  F1 as `2 × true positives / (predicted count + reference count)`. Average
  over classes, sections and passes in turn. Use unrounded scores for
  differences. Accuracy pools judgments. Agreement is the fraction of the
  three unordered pairs of readings per spot with the same predicted label,
  pooled over spots. Three technical readings yield 576 judgments per input.
  Sections share donors. No spot-level independence tests were used.
- **Public table.** Each row of [spots.csv](../../../docs/t14-context/spots.csv)
  gives a randomised spot code within section, normalised display coordinates
  in whole percentages (right and down), the reference layer, the boundary
  flag and 15 predictions. A boundary has a differently annotated spot among
  the six nearest neighbours. For D2, `L3` encodes the combined L2/3 annotation
  in the reference and predictions. Suffixes 1, 2 and 3 denote paired readings
  311, 607 and 911. They identify passes. The backend supplied no seed. Do not
  provide this scoring table to a blind reader.
- **Scope.** The public files support rescoring and plotting. They omit raw
  expression matrices, barcodes, original identifiers, full prompts and
  session logs. The design file is preserved verbatim from the local record.
  It describes the materials available at collection time. The later
  [14-spot example](../../../docs/inputs/t14/) is separate from the scoring
  table here. The original collection archives are outside this release.

Expression and positions come from [Maynard et al.](https://doi.org/10.1038/s41593-020-00787-0),
[spatialLIBD](https://research.libd.org/spatialLIBD/) and
[HumanPilot](https://github.com/LieberInstitute/HumanPilot/tree/044446d6bd8fc154aa74f7be62ec67effb1ec376/10X).
Reference annotations are adapted from [Hu and Zhou, ST data for ADEPT](https://doi.org/10.5281/zenodo.7591162)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Layer names
were abbreviated and sampled, and tissue positions were normalised, rounded
or aggregated for display. See the [source notes](../../../SOURCES.md#human-cortical-sections).

## Reproduce from a checkout

The scoring script uses only the Python standard library. The six output CSVs
contain scores, paired contrasts, leave-one-section-out estimates, breakdowns,
all pass pairings and confusion counts. Neither script calls a model.

```sh
python pipelines/layers/context/analysis.py --out build/t14/tables
python -m pytest -q tests/test_t14_context.py
```

To rebuild the figures, install Matplotlib, NumPy and Pillow. The exports here
used Matplotlib 3.10.8, NumPy 2.3.5, Pillow 12.0.0 and Liberation Sans. The
optional `--tiff` flag also exports 600 dpi LZW TIFFs.

```sh
python pipelines/layers/context/figures.py build/t14/figures --previews build/t14/previews
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open [the local explorer](http://127.0.0.1:8000/t14-context/). The page and
the figures use the same CSV and input examples. The checked-in figure booklet
is `build/t14/figures/T14-context.pdf` copied to `docs/t14-context/figures.pdf`.
The preview uses `build/t14/previews/01-inputs.png`.
