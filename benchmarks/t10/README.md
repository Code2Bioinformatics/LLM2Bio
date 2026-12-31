# T10 - RNA phase and direction

Each row in the synthetic example represents one observation. The first two
are targets, followed by Alpha and Beta neighbors. The reference uses Alpha
on a tie. No example is a published result.

Supply aligned nonnegative matrices `s` (spliced) and `u` (unspliced), with
observations by genes, including background rows. Optional `targets` selects
distinct zero-based rows in output order. The default selects all rows.
Only rounded anonymous feature tuples are shown. Do not send the background,
labels or reference to the reader. Choose a `mode` for the observation scale.

- `global` (default) divides each layer by its gene-specific mean over all
  rows, including zeros and targets, and multiplies by 100. Each mean must
  be positive. The synthetic example uses this mode.
- `local` shows global midrank percentiles of S and U, the U midrank
  percentile among the closest 5% by S (minimum one, include cutoff ties),
  and quartiles of global U percentiles in this neighborhood.
- `tile` shows S and U fractions within a tile and gene divided by the
  respective section-wide fractions, times 100. Undefined ratios become zero.

## Three distinct reference designs

1. [Mouse pancreas](https://github.com/theislab/scvelo_notebooks/tree/master/data/Pancreas)
   supplied 3,696 dissociated cells. The original used layer-specific
   normalization to 10,000, log1p and averaging over self plus 14 PCA
   neighbors for eight genes. Supply these smoothed matrices directly.
   For eligible Pre-endocrine targets, `terminal_reference(data, labels)`
   finds the more numerous Alpha or Beta group among 30 nearest other rows
   in standardized S and subtracts target S from its standardized centroid.
   The [T10 study](../../docs/inputs/t10/) scores 145 pre-endocrine cells
   against this displacement proxy. Spliced expression contributes to
   the input and the reference direction. The model saw 16 spliced
   measurements per cell and a coexpression atlas of 3,392 other cells.
   Deterministic scVelo used spliced and unspliced measurements from
   each query page. The teaching recipe uses anonymous tables with both
   layers and a five-level baseline. See the [velocity study](../../reports/VELOCITY.md)
   for the other input and reference designs.
2. `simulate(seed)` returns data and a private reference. The original used
   seeds 113487 through 113490, each with 12 targets among 1,200 periodic
   states. Sinusoidal transcription drives two linear stages. Observations
   have Poisson noise. The analytic derivative beta U - gamma S uses latent
   levels and is divided by the latent S standard deviation per gene.
3. [MPSTA](https://db.cngb.org/stomics/mpsta/download/) E8.5_S1 supplied
   a single section. The original split molecules before aggregation into
   200-unit squares, selected eight abundant genes from half A and sampled
   96 tiles across four bands. Here `split_tiles(counts)` expects the full
   section already aggregated on a fixed panel. It splits counts binomially
   and returns A data and private B residuals. Within B, for total n and
   section U fraction p, the residual is (U - np) / sqrt(np(1-p)), zero for
   zero variance. This tests repeatability of enrichment only.

Both reference and prediction use `vectors` in target by gene order.
Predictions must cover the full grid
(one value in -2 to 2 per entry). Invalid shapes or ratings raise ValueError.
Scores give mean row cosine (zero for zero vectors), positive cosine fraction
and sign accuracy (half credit for either value zero). The baseline bins
rounded U minus S at absolute 10 and 50, or applies these thresholds to
local percentile minus 50 as a portable variant. Original controls also
included continuous differences, through-origin regression residuals for
cells and split A residuals for tiles. This table recipe omits raw-count tile
pages, phase plots and stratified permutations. Report each design separately.

