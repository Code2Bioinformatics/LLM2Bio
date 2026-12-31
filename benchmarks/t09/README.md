# T09 | Clonal lineage composition

Predict the percentage of monocytes among observed monocyte and
neutrophil descendants. The example uses synthetic clones only.

- `data.clones` is a list of matrices, one per clone. Each row is an
  undifferentiated day 2 cell with normalized expression before log1p.
  Use exactly this order for the two panels.
  - Monocyte markers are Csf1r, Irf8, Klf4, Ly86, Fcgr1, Ctss, Cx3cr1.
  - Neutrophil markers are Csf3r, Gfi1, Elane, Mpo, Prtn3, Cebpe, Ngp.
- Set `data.mode` to `"one"` to represent each clone by one early cell. Put
  the preselected cell first. Only its log1p values are used. The default
  `"all"` reports mean log1p values, two detection percentages over
  cell-gene pairs and early cell count.
- `reference.descendants` holds paired integer counts [monocyte,
  neutrophil] pooled across days 4 and 6 per clone. Require at least five
  combined observations. Supply `prediction.percent` in the same order
  with one number in [0,100] per clone. Missing or invalid entries raise
  ValueError.
- Spearman correlation uses average ranks. AUROC excludes 50:50 outcomes
  and gives half credit for tied predictions. Undefined metrics (constant
  ranks or missing majority class) return JSON null. The baseline maps
  mean log-expression contrast through a logistic curve for percentage
  output. It preserves the contrast ordering and is uncalibrated.

## Experimental context

The [LARRY in vitro mouse hematopoiesis data](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4185642)
provided clone membership, sampling time and cell annotations. The
[T09 study](../../docs/inputs/t09/) used normalized SPRING display values.
Each row summarizes all undifferentiated day-2 members of a clone, as in
the recipe’s `"all"` mode. We scored 96 evaluation clones by Spearman
correlation and compared the predictions with a ridge model fitted on
203 other clones. The recipe uses a marker contrast and omits training
and resampling. The outcome describes later composition among sampled
relatives in a clone.
