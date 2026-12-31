# T23 · Can a marker panel resolve immune-cell mixtures?

The [T23 comparison](../../docs/inputs/t23/) estimates the fractions of
four purified blood cell populations in 120 artificial pools. Each pool
contains 8 or 20 distinct cells. Both methods know the pool size and receive
mean marker counts from 512 other cells per population. The model's fraction
RMSE was **0.06892024**. An exploratory fixed-total Poisson baseline
scored **0.08522330**. Lower errors indicate closer estimates.

Two analyses test related questions on these libraries.

- **Reference ablation.** Removing the reference means while keeping the
  grouped 23-marker panel and pool sizes raises RMSE to 0.07632510.
- **Cell identity extension.** Can the model identify the source of each
  of 256 separate immune cells with marker columns shuffled? Condition S
  measures four-class macro F1 on those cells. The [main T06 comparison](../../docs/inputs/t06/)
  uses 96 human islet cells and a nearest-centroid baseline. These two samples
  have different cell types and scoring labels.

## Check the scores offline

From the repository root with Python 3.11+ and the [package](../../pyproject.toml)
installed, verify T23 from the squared errors per pool. The second command
checks the islet comparison separately. Neither command makes model calls.

```sh
python -m llm2bio verify t23
python -m llm2bio verify t06
```

## Reconstruct the blood-cell comparisons from 10x data

Choose one command and a new or empty output directory outside the checkout.
Only `--download` uses the network. The script rebuilds the pools, refits
the controls and scores the [recorded answers](predictions.json).

```sh
python -B pipelines/pbmc/run.py --download --out ../pbmc-replay
python -B pipelines/pbmc/run.py --source ../archives --out ../pbmc-offline
```

The four filtered 10x Genomics 1.1.0 archives come from the
[purified blood cell study](https://www.nature.com/articles/ncomms14049).
See the [source and license notes](../../SOURCES.md#purified-blood).
The repository omits the four raw archives and their cell barcodes.

| Source | Download and local short name |
| --- | --- |
| B, CD19+ B cells | [b_cells.tar.gz](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/b_cells/b_cells_filtered_gene_bc_matrices.tar.gz) |
| M, CD14+ monocytes | [cd14_monocytes.tar.gz](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd14_monocytes/cd14_monocytes_filtered_gene_bc_matrices.tar.gz) |
| T, CD4+ helper T cells | [cd4_t_helper.tar.gz](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd4_t_helper/cd4_t_helper_filtered_gene_bc_matrices.tar.gz) |
| N, CD56+ NK cells | [cd56_nk.tar.gz](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/cd56_nk/cd56_nk_filtered_gene_bc_matrices.tar.gz) |

`--source` accepts the provider's filenames or the short names above.
Downloads go to `OUT/raw`. Both modes check pinned SHA-256 hashes before
parsing. The script checks that reference, single-cell and pool assignments
are disjoint and verifies the split and ten design arrays.
`manifest.json` records versions, seeds and file hashes. Keep outputs local.

## Supply predictions for the blood-cell conditions

```sh
python -B pipelines/pbmc/run.py --source ../archives --out ../pbmc-inputs --prepare-only
python -B pipelines/pbmc/run.py --source ../archives --out ../pbmc-eval --answers ../my-answers
```

Give the model one file from `prompts/` per independent context.
[English prompts](pages.py) adapt the Chinese questions, so a separate
reading can differ from the [recorded responses](predictions.json).
Save each JSON array under the matching condition and page, such as
`../my-answers/S/01.json`. Supply any complete subset of conditions.
Alternatively pass a JSON file with the same flat arrays as
`predictions.json`. Missing conditions stay unscored.

| Condition | Pages | Expected answer per page |
| --- | --- | --- |
| S, shuffled genes | 01–08 | 32 labels from B, M, T, N |
| P, grouped markers and mixture size | 01–10 | 12 rows of four nonnegative B, M, T, N weights |
| R, P plus three-decimal reference means | 01–10 | Same format as P |

## Checks and interpretation

Seed 230661 reserves 512 reference and 64 test cells per library. The
remaining cells supply 120 mixtures using 1,680 distinct cells. The
23-marker panel omits the unavailable TRAC symbol. Library origin is a
proxy for identity. These mixtures have no anatomical coordinates.

| Output under `scores/` | Result with recorded predictions |
| --- | --- |
| `S_summary.csv`, four-class macro-F1 | S 0.996094, supervised logistic regression 0.992217 |
| `mix_summary.csv`, fraction RMSE | P 0.076325, R 0.068920, mean per marker 0.136019, NNLS 0.090188, fixed-total Poisson 0.085223 |
| `mix_delta.csv`, R minus fixed-total Poisson | −0.016303, 95% interval [−0.028056, −0.005225] |

S sees no labeled references. Logistic regression fits standardized
log1p counts on the reference split. R and reference-based mixture
controls use the same rounded means. Each weight row normalizes to one,
with uniform fractions for all-zero rows. We did not specify the exploratory
controls in advance. These included fixed-total least squares, Poisson,
integer variants and reference-adjusted marker sums.
Bootstrap intervals use 5,000 paired draws of
whole mixtures within four size-by-concentration strata (seed 230662).
They describe variation within these libraries. Numerical solvers can
differ slightly across dependency versions.
