# How do regional displacements illustrate changes across forebrain sections?

[Open the viewer](https://code2bioinformatics.github.io/LLM2Bio/#motion) · [Download the 4K film](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight-4k.mp4) · [Data source](../../../SOURCES.md#artista)

This film illustrates a possible motion pattern across five independently sampled sections. No cell was tracked across days. The separate [T19 experiment](../README.md) scores predictions for the three intermediate dates using the two endpoints.

## What the multimodal reader saw

The input was a panel of five annotated point clouds, centered on each section's bounding box at one common scale. The x axis runs right and y runs down. The injured side is on the right. Plot coordinates are the original positions divided by 6.8 after centering, then translated by (500, 400). The same annotation colors and the same 12 reference crosses appear on each plot.

A general-purpose multimodal reader inspected the five panels and supplied the regional displacements and the arriving section's weight **for every 0.1-day step**. Four separate readings cover days 2–5, 5–10, 10–15 and 15–20. The rows in these four CSV files were authored directly by the readers. No image generator, diffusion model, transport solver or trained tissue model produced these fields. The renderers apply the numbers with fixed arithmetic. We do not have evidence about the underlying neural architecture of the reader.

## Read a row

Each CSV has 26 integer columns, without a header.

| Column | Contents |
| --- | --- |
| 1 | Day in tenths. For example, 77 denotes day 7.7. |
| 2 | Progress in thousandths, originally supplied as the arriving section's display weight. |
| 3–26 | Twelve pairs of cumulative x and y displacement in tenths of a plot unit. Positive y points down. |

Read across x = 180, 350, 650, 820 at each of y = 170, 400, 630, in that order. The first row resets displacement and weight to zero. In the last row the arriving section is fully visible. Consecutive intervals share their boundary day. The 184 rows therefore represent 181 distinct times, with five measured sections and 176 intermediate frames.

## Draw a frame

The [display data](../../../docs/assets/particles.js) contain rounded plot coordinates, nine annotation groups, four quantized colors and a copy of the response rows. Each point has a fixed set of weights across the 12 controls. They are proportional to a Gaussian with horizontal and vertical scales of 100 and 135 plot units. Divide by the sum of the weights at that point.

The [whole-section renderer](../whole.py) reserves the points from both [moving windows](../paths/) first. Those paths and their split times come directly from the reader. The renderer projects them into section coordinates using the moving window centers. It connects other points with a deterministic drawing rule. The reader supplied regional motion for those points and did not assign their individual parents.

1. Apply the final displacement to the earlier points. For each remaining target, find the 48 closest displaced sources. Visit candidate pairs in order of distance and link free endpoints. A source without a continuation exits.
2. Give each remaining target a continuing parent with an unused branch slot, processing the most distant targets first. Search the same neighborhood, then all eligible parents if needed. A parent continues and can have one additional branch per interval. This constraint can produce long moves in regions where the number of sampled cells changes sharply.
3. For a source at `X` with displacement `D(t)`, target `Y` and final tick `b`, draw `P(t) = X + D(t) + q(t) × (Y − X − D(b))`. Progress `q(t)` is column 2 divided by 1,000. Return the original measured coordinates at all five anchors.
4. At split tick `s`, start the child at `P(s)` with zero radius. Until tick `b`, draw it at `P(t) + (t − s) / (b − s) × (Y_child − Y)`. Area grows over five ticks. A fixed rule spreads split, exit and color change times across the progress curve, with longer branches starting earlier. These timing rules control the illustration.

The [browser table](../../../docs/assets/whole-data.js) stores one row per earlier point in each interval. Its four integers are the continuation index, child index, split or exit tick, and color switch tick. Indices are zero-based. A missing destination uses −1. An event tick of zero indicates an uninterrupted path.

| Days | Continuations | Branches | Exits |
| --- | ---: | ---: | ---: |
| 2–5 | 6,480 | 1,626 | 1,188 |
| 5–10 | 7,535 | 1,901 | 571 |
| 10–15 | 7,357 | 2,306 | 2,079 |
| 15–20 | 8,307 | 3,009 | 1,356 |

These counts describe how the renderer connects points across independent sections, including both local windows. Division, differentiation and death remain unobserved. The [field-only renderer](../particles.py) retains the two-layer blending convention for comparison.

The color options show the source annotation group, neighborhood density or one of three marker groups. We use the 21 nearest measured locations including the query. Density is proportional to the inverse squared distance to the last neighbor. The marker channels summarize the mean of log-transformed counts for ATF3/TNC/S100A10, SOX2/NES/SLC1A3 and DCX/GAP43/NPTX1. Channels are clipped at their pooled 98th percentiles and quantized for display. The viewer uses a square-root color scale. The labels and marker values travel with their source points. They are not predictions of expression at unobserved times.

## Check the measured positions and illustrated paths

Run the following from the repository root.

```sh
python pipelines/dynamics/particles.py
python pipelines/dynamics/paths.py
python pipelines/dynamics/whole.py
python -m unittest pipelines.dynamics.test_particles pipelines.dynamics.test_whole
```

Run `python pipelines/dynamics/whole.py --build` to regenerate the browser table from the released inputs. The tests compare the regenerated tables, verify the five measured sections and check that each of the 8,842 branches starts exactly on a moving parent.

## Attribution

[Wei et al., Science (2022)](https://doi.org/10.1126/science.abp9444) released ARTISTA. We followed the sampling days in [Peng, Zhou and Li's ARTISTA tutorial](https://github.com/QiangweiPeng/stVCR/blob/26aa79a63eba7a5e21726b1eb95bf6bb61cfe699/tutorial/03_ARTISTA_dynamics.ipynb) and the 0.1-day display step in their [video code](https://github.com/QiangweiPeng/stVCR/blob/26aa79a63eba7a5e21726b1eb95bf6bb61cfe699/src/stvcr/downstream/video.py). Their [published method](https://doi.org/10.1038/s41592-026-03010-3) models growth and velocity with learned functions. LLM2Bio uses this sampling convention with displacements supplied by the multimodal reader.
