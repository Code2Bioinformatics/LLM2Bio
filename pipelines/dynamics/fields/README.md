# Axolotl forebrain motion fields

[Open the viewer](https://code2bioinformatics.github.io/LLM2Bio/#motion) · [Download the 4K film](https://code2bioinformatics.github.io/LLM2Bio/assets/cell-flight-4k.mp4) · [Data source](../../../SOURCES.md#artista)

The film uses all five independently sampled sections. **It is a reconstruction with five anchors.** The scored [T19 experiment](../README.md) withholds the three middle dates. Its numbers do not evaluate this movie.

## What the multimodal reader saw

The input was a panel of five annotated point clouds, centered on each section's bounding box at one common scale. The x axis runs right and y runs down. The injured side is on the right. Plot coordinates are the original positions divided by 6.8 after centering, then translated by (500, 400). The same annotation colors and the same 12 reference crosses appear on each plot.

A general-purpose multimodal reader inspected the five panels and supplied the regional displacements and the arriving section's weight **for every 0.1-day step**. Four separate readings cover days 2–5, 5–10, 10–15 and 15–20. The rows in these four CSV files were authored directly by the readers. No image generator, diffusion model, transport solver or trained tissue model produced these fields. The renderers apply the numbers with fixed arithmetic. We do not have evidence about the underlying neural architecture of the reader.

## Read a row

Each CSV has 26 integer columns, without a header.

| Column | Contents |
| --- | --- |
| 1 | Day in tenths. For example, 77 denotes day 7.7. |
| 2 | Arriving section's display weight in thousandths. The earlier section receives the complement. |
| 3–26 | Twelve pairs of cumulative x and y displacement in tenths of a plot unit. Positive y points down. |

Read across x = 180, 350, 650, 820 at each of y = 170, 400, 630, in that order. The first row resets displacement and weight to zero. In the last row the arriving section is fully visible. Consecutive intervals share their boundary day. The 184 rows therefore represent 181 distinct times, with five measured sections and 176 intermediate frames.

## Draw a frame

The [display data](../../../docs/assets/particles.js) contain rounded plot coordinates, nine annotation groups, four quantized colors and a copy of the response rows. Each point has a fixed set of weights across the 12 controls. They are proportional to a Gaussian with horizontal and vertical scales of 100 and 135 plot units. Divide by the sum of the weights at that point.

For an earlier-section point add the weighted displacement at this step to its position. For a later-section point add the weighted difference between the current and final displacements. Use the two display weights from column 2. No temporal interpolation is required between frames. At every measured day the visible positions return to their recorded display coordinates. Fields at different spatial positions can produce different motion, while nearby points can move together. The shared display weight within a section cannot represent individual birth or death events.

The color options show the source annotation group, neighborhood density or one of three marker groups. We use the 21 nearest measured locations including the query. Density is proportional to the inverse squared distance to the last neighbor. The marker channels summarize the mean of log-transformed counts for ATF3/TNC/S100A10, SOX2/NES/SLC1A3 and DCX/GAP43/NPTX1. Channels are clipped at their pooled 98th percentiles and quantized for display. The viewer uses a square-root color scale. The labels and marker values travel with their source points. They are not predictions of expression at unobserved times.

## Check the replay

Run the following from the repository root.

```sh
python pipelines/dynamics/particles.py
python -m unittest pipelines.dynamics.test_particles
```

The checks cover all original response rows, the packed display coordinates, the measured sections and all intermediate positions. They verify the renderer. There is no cross-section tracking ground truth.

## Attribution

[Wei et al., Science (2022)](https://doi.org/10.1126/science.abp9444) released ARTISTA. We followed the sampling days in [Peng, Zhou and Li's ARTISTA tutorial](https://github.com/QiangweiPeng/stVCR/blob/26aa79a63eba7a5e21726b1eb95bf6bb61cfe699/tutorial/03_ARTISTA_dynamics.ipynb) and the 0.1-day display step in their [video code](https://github.com/QiangweiPeng/stVCR/blob/26aa79a63eba7a5e21726b1eb95bf6bb61cfe699/src/stvcr/downstream/video.py). Their [published method](https://doi.org/10.1038/s41592-026-03010-3) models growth and velocity with learned functions. LLM2Bio used the sampling convention and ran its own readers.
