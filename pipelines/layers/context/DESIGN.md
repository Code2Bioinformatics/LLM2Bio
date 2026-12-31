# T14 · How much spatial context helps assign cortical layers?

This exploratory study compares five inputs on a separate draw from the
[human cortical sections](../../../SOURCES.md#human-cortical-sections).
The design was documented locally after exploratory work on the same draw.
There was no public preregistration. The main T14 barcode list is unavailable,
so overlap with the [main sample](../) is unknown. All paired comparisons
below use only the 192 spots in [this sample](../../../docs/t14-context/spots.csv).

## Sample and pairing

The draw used seed `29122026` and sampled four spots per available reference
class from each of eight sections in two donors. Each section contributed
two pages sharing one feature field, for a total of 16 pages. The targets
and row order stayed fixed across all five inputs and all three readings.

| Input | Information supplied | Scientific role |
| --- | --- | --- |
| A | Coordinates, local and neighboring expression, and smoothed module scores | Table-only baseline for the map ablation |
| I | A plus the aligned full-section expression map | Spatial context |
| J | A plus the spatially shuffled full-section map | Spatial alignment control |
| B | A plus a numbered 16 × 16 grid image for each of ten channels | Grid representation |
| D | A plus the same grid values and masks as text | Matched numerical representation |

A, I and J used identical English wording within a page. For J, one
permutation per section moved intact ten-channel vectors among tissue
locations. The tissue footprint and marked targets stayed fixed. Both
pages and all three readings reused that permutation.

## Which differences answer each question?

- **Map ablation.** I − A measures what adding the aligned map contributes
  beyond the table. The map adds information about other locations.
- **Spatial control.** I − J compares aligned and shuffled maps. J − A
  measures the effect of showing a disrupted map. Shuffling changes both
  spatial organization and agreement with the local measurements.
- **Representation.** B − D compares an image with text at matched grid
  values. B showed target positions graphically and D gave coordinates and
  indices. Token counts and effective resolution can differ. B − A and D − A
  measure each grid's contribution beyond the table.

## Reader and response checks

The client reported `gpt-6.3-astra` with `persistent` effort and the provider
label `packycode`. Those labels describe the client configuration. The serving
weights and equivalence to the main study's model snapshot remain unverified.

Each reading used a separate single-turn request with a generic instruction.
The model had no tools, earlier conversation, examples, answer feedback,
reference labels, barcodes or donor identifiers. Images were lossless PNGs
supplied at high detail. The service could preprocess them. Within a pass,
the 48 A/I/J requests and 32 B/D requests were shuffled in two separate
blocks. The pass identifiers 311, 607 and 911 describe the pairing. The
backend supplied no decoding seed.

We used the first completed response to each request. A valid answer gave
one permitted digit per target in order, separated by commas. An invalid
answer would count as an error for every target on the page, without partial
credit or repair. All 240 pages had valid answers.

## Scoring and repeatability

Join each section's two pages before computing F1 for every available class.
For a class, divide twice the true positives by the sum of predicted and
reference counts. Average equally over classes, sections and readings.
Accuracy weights targets equally. For each contrast, examine paired changes
in correctness, each section, each donor and each reading. Repeat agreement
compares predictions across all three pairs of readings at each spot.

The three readings yield 576 judgments per input on 192 spots from two
donors. They measure repeatability on the sampled spots. Omitting one
section at a time assesses sensitivity to section composition. Neither
analysis establishes effects in a donor population.
