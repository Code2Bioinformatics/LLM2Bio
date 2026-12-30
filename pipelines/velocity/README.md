# T10 · Single-cell RNA direction

[Seven-page report](../../docs/LLM2Bio-Single-Cell-Velocity.pdf) · [87 paired comparisons](../../docs/velocity.csv) · [Study credits](../../SOURCES.md#single-cell-direction-follow-ups)

Each answer contains eight signed components for one cell. For every comparison the two methods are evaluated on the same cells and reference directions. The table records which measurements and reference examples each method received.

| Test | Model | Comparison | Mean cosine, model | Mean cosine, comparison |
|:---|:---|:---|---:|---:|
| Human RPE1, 96 cells | Named spliced and unspliced panel | Deterministic scVelo, 96 cells | 0.3710 | 0.1165 |
| Same 96 cells | Eight ordered profiles added | Gaussian matching to the same profiles | 0.6336 | 0.6867 |
| Mouse embryonic stem cells, 96 cells | Named panel | Deterministic scVelo, 96 cells | 0.0696 | −0.0315 |
| Mouse pancreas, 145 cells | Scaled counts | Deterministic scVelo on displayed data | 0.1781 | 0.1776 |
| Same 145 cells | Scaled counts | Deterministic scVelo using 3,696 cells | 0.1781 | 0.2958 |
| Simulated, 48 cells | Noisy counts and equilibrium | Calibrated residual | 0.9175 | 0.9205 |

RPE1 uses the tangent of a population curve at a measured fluorescence position. Mouse stem cells use differences between DNA-content group means, and pancreas cells use displacement toward a terminal neighborhood. Only the simulation has an observed reference for the instantaneous derivative. The human and mouse scVelo fits used unrounded counts and a shared graph. The reader used prepared tables or images. The model and controls had different information in several rows.

## Run the offline check

From the repository root, run the following command with Python 3.11 or later.

```sh
python pipelines/velocity/verify.py
```

The verifier uses the standard library. It reads all [10,945 study, method and cell records](data/vectors.csv.gz), validates reference consistency, checks [720 answers from 60 packets](data/answers.csv) and recomputes mean cosine, sign agreement, paired differences and counts. It joins both editions of T10 to their 145 corresponding cells. These files support scoring the recorded predictions. The original fitting libraries and source counts are needed to repeat the model fits.

## Read the tables

- In the compressed CSV, combine `study`, `method_key` and `cell_or_row_id` to identify a row. The columns `v1` through `v8` contain a prediction and `ref1` through `ref8` its reference. IDs are specific to the study. The native and split-count pancreas panels reuse the same 159 query cells and row IDs.
- In the answer table, `packet` and `packet_row` identify the entry within the 60 new responses. Values come directly from the corresponding answer sheets. The public export replaces the research identifiers and omits workstation paths.
- The named RPE1 and mouse stem-cell columns follow CCNA2, CDC6, TOP2A, CENPF, PCNA, E2F1, AURKB and CLSPN. The 48-cell anonymous RPE1 panel has a [separate key](data/anonymous-genes.csv). Pancreas columns follow Gcg, Ins2, Chga, Pcsk2, Pax6, Abcc8, Cpe and Syt13.
- The 87 rows include alternative inputs and multiple controls using the same predictions. Some analyses overlap with the [handbook supplement](../../docs/comparisons.csv). These row counts do not represent independent biological replicates.

## Numerical checks

The human reader with eight profiles scored 0.633604380995. Nearest-profile matching by cosine scored 0.633553469538. Both round to 0.6336. The paired table uses the unrounded values to compute differences.

A zero prediction receives cosine zero. For real cells a flat coordinate on either side receives half sign credit. The simulation scores exact sign equality. The sign threshold is 1e−12 and paired cosine differences within 1e−10 count as ties. The released mouse 15-neighbor control uses exact zero for three queries with five votes from each of three gates. The three directions sum to zero by construction. The corrected mean cosine is 0.1597.
