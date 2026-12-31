# T10 · Recomputing RNA direction

[Illustrated study](../../docs/LLM2Bio-Single-Cell-Velocity.pdf) · [Results and interpretation](../../reports/VELOCITY.md) · [Paired comparisons](../../reports/velocity-study.csv) · [Example input](../../docs/inputs/t10/)

From the repository root, run the following command with Python 3.11 or later. It uses the standard library and the released measurements. No network connection or fitted software is required.

```sh
python pipelines/velocity/verify.py
```

The script recomputes 37 within-panel comparisons from 5,730 method-by-cell vectors. It checks all 720 replies in the cell-cycle and simulation panels and reconciles the T10 result with the [task catalog](../../src/llm2bio/data/selected.json). Running `llm2bio verify t10` checks the two study-wide means. The script here also checks the pairing of the 145 cells, the sensitivity panels and the alternate endpoints.

## What is in the files?

| File | Contents |
|---|---|
| [vectors.csv.gz](data/vectors.csv.gz) | Eight predicted components in `v1` to `v8` and eight reference components in `ref1` to `ref8`. The unique key is `study`, `method`, `cell`. The stratum records a branch, plate, DNA gate or simulated state. |
| [atlas-rows.csv](data/atlas-rows.csv) | Page and row in each six-page spliced atlas. For the main 145 cells the integer in each Q identifier is the one-based atlas evidence position. The separate `control_position` gives the one-based position in the scVelo evidence file. These arrays have different orders. |
| [split-origins.csv](data/split-origins.csv) | Standardized current states in the scoring half of the 159-cell count split. Adding the corresponding reference vector recovers each endpoint for the within-branch reassignment check. |
| [answers.csv](data/answers.csv) | Direct model responses in 60 groups of 12 for human and mouse cell-cycle panels and the simulation. The columns `method_key` and `cell_or_row_id` map to `method` and `cell` in the vector file. |
| [anonymous-genes.csv](data/anonymous-genes.csv) | Slots for the 48 human cells shown without gene names. The eight G slots are prediction targets. |

The Q identifiers are local to each study. The masked and original 145-cell panels share IDs. The native and split 159-cell panels also share IDs. In the [public example](../../docs/inputs/t10/), Q01 and Q02 refer to the first two **rows of page 1**. The map links those rows to Q104 and Q087 in the 145-cell vectors.

## How to read the method names

**Pancreas.** S denotes spliced RNA and U denotes unspliced RNA. The targets are Gcg, Ins2, Chga, Pcsk2, Pax6, Abcc8, Cpe and Syt13 in that order. The spliced atlas adds a distribution for each gene and coexpression plots of 3,392 other cells to a named expression table. The S/U atlas also shows unspliced measurements and phase plots. The table and atlas readings on the native panels use the same named genes with different instructions. The split-count comparison holds the prompt text fixed. The high-contrast version darkens low-density bins.

The other input contrasts use named markers, percentile ranks or paired bar charts. The numerical labels distinguish table layouts. In the main set, `S markers` uses four batches and `S table` uses the six-page order of the atlas. Both include eight context markers. The eight input configurations in the task summary can be identified as `S/U unnamed`, `S/U markers`, `S/U ranks`, `S markers`, `S/U tracks unnamed`, `S/U tracks named`, `S atlas` and `S/U atlas`. The six-page table controls support the matched context analysis. See the [study methods](../../reports/METHODS.md) for aggregation.

**Pancreas controls.** Deterministic scVelo 0.3.4 used the rounded S/U values of eight target genes in four groups of 48 or 49 cells. Of the 193 rows available to those fits, 145 contribute to the main score. The full fit uses unrounded, smoothed layers from 3,696 cells, including candidate terminal neighbors. The rescaled fit divides each gene's velocity by the standard deviation of its smoothed S values. The linear residual control uses least squares and the same rescaling. All split-count controls fit the input half.

**Cell cycle.** The named human and mouse targets are CCNA2, CDC6, TOP2A, CENPF, PCNA, E2F1, AURKB and CLSPN in order. `LLM.N` uses named S/U measurements without ordered profiles. `LLM.R` adds eight human profiles and `LLM.M` adds three mouse profiles. `LLM.H` supplies the human profiles to the mouse queries. The human reference is the tangent of an expression curve at a fluorescence-derived cycle phase. The mouse reference subtracts the mean profile of the preceding DNA gate from the next in cyclic order. Each cell has one of three reference directions. The anonymous human panel compares S alone (`S.LLM`), paired S/U (`P.LLM`), mismatched U (`X.LLM`) and an image of the paired values (`V.LLM`).

**Simulation.** The prediction and the calibrated control use noisy S/U measurements and an equilibrium record. The reference is the simulator's instantaneous derivative. The mean is over 48 synthetic cells.

## Scoring and sensitivity

The cosine is the length-normalized dot product for one cell. We give an all-zero prediction a cosine of zero. We then average cosines across cells. For each coordinate, sign agreement gives one for matching nonzero signs, zero for opposite signs and half credit when either value is zero. The simulation instead requires exact sign agreement. We treat absolute values at or below 1e-12 as zero and absolute differences at or below 1e-10 as ties.

The [comparison file](../../reports/velocity-study.csv) gives left minus right, with cell-wise counts and mean sign credit alongside the cosine. For the count split, `left_reassigned` and `right_reassigned` hold each prediction and its current state fixed. The verifier averages over all endpoints in the same assigned branch, including the original match, then averages over queries. This measures how much the score depends on the specific endpoint assigned to a cell.

These are paired analyses of saved outputs. Recreating preprocessing, model readings or method fitting calls for the source assays and software listed in [data credits](../../SOURCES.md).
