# T22 | Hidden RNA detection

Estimate the chance that a measured cell has at least one detected molecule
of each masked RNA. A zero can reflect technical dropout. The reference
measures detection in this assay. The example uses synthetic data.

## Inputs and reference

The original [osmFISH mouse cortex data](https://linnarssonlab.org/osmFISH/availability/)
were filtered for valid cells and deduplicated by exact xy after checking
areas and expression. Of 4,363 unique positions, 868 came from 217 bins
with exactly four cells each. Use the [shared split helper](../t21/README.md)
to obtain the shuffled detection set. The T21 study uses the same cells and reveals
totals, so keep the challenges separate.

* `data.area` is a vector of positive cell areas in square micrometers.
  `data.guide` has one count row per cell in Slc32a1, Rorb, Syt6, Gfap,
  Mfge8, Sox10, Pdgfra, Hexb order. Coordinates and totals are withheld.
* Optional `data.table` contains three ascending area cutoffs in `threshold`
  and four rows of four detection rates in `probability`. Upper boundaries
  are inclusive. Compute these on disjoint observations only. This optional
  table groups rates by area alone.
* `reference.counts` contains hidden raw counts for Gad2, Aldoc, Plp1,
  Tbr1 in that order. `prediction.probabilities` uses the same shape and
  order with independent values from 0 to 1. Divide original percentages
  by 100. Missing predictions and invalid ranges or shapes raise ValueError.

## Evaluation and controls

The [T22 study](../../docs/inputs/t22/) supplies 29 guide genes, spatial
maps and detection summaries from 302 spatially separated reference cells.
The comparison uses logistic regression with one of five contiguous spatial
bands held out at a time. Evaluate all 868 locations together and use
`macro.auc`. The synthetic example uses eight guides and no reference table.

`score` thresholds counts at one and reports ROC AUC, average precision,
prevalence, Brier loss and positive counts per target. AUC needs both
classes and AP needs positives. Undefined metrics and their four-gene
macro means are null. Rare negatives can make ranking metrics unstable.

`baseline` uses the reference rates when provided. Otherwise it ranks by
Slc32a1, Gfap+Mfge8, Sox10 and Rorb+Syt6 respectively. For marker sum s,
the portable mapping (s+1)/(s+2) preserves ranking but is uncalibrated.
The original study assessed marker rankings without Brier loss and
also compared area, panel totals and logistic regression with spatial
holdouts or separate reference training. This recipe omits those fits
and band sensitivity analyses.
