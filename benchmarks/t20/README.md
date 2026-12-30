# T20 | Blind full section ordering

Estimate anterior-to-posterior order for one mouse without anchors.
The synthetic example demonstrates the interface only.

## Interface

Provide `panels`, an object mapping at least two anonymous string IDs to
equal-sized cell count matrices. Use finite nonnegative values up to 1e12
and positive totals. Use a common orientation, origin, bin width and scale.
Rows run dorsal to ventral and columns lateral to medial. Assign IDs by a
random permutation independent of position before calling prepare. The function
sorts IDs to remove insertion order and preserves the IDs as supplied.

Prediction and reference each supply `order`, a list of all IDs once.
Optional `reference.positions_mm` gives increasing axial slots in true
order, allowing gaps. Invalid permutations and missing panels raise ValueError.

- tau and rho measure Kendall and Spearman rank agreement. pairs is the
  concordant fraction of all unordered pairs. rank_mae measures displacement
  in slots. Optional position_mae_mm assigns the predicted sequence to the
  same slots and measures absolute axial displacement.
- adjacent measures correct direction for true neighbors even when separated.
  exact_edge requires consecutive placement in the right direction. abs_edge
  allows either direction. Global reversal therefore preserves abs_edge but
  yields tau of -1.

The portable baseline smooths count grids with a 1.2-bin Gaussian, computes
Euclidean distances after square root transformation and chooses the shortest
greedy nearest-neighbor route across all starts. It uses the supplied grid
resolution and retains differences in total cell count. It places the smaller end
first by area above 0.02 after 3-bin smoothing, breaking area ties with
lower cell mass first. This heuristic can fail and remaining ties depend
on ID order. Small grids particularly distort area.

## Experimental context

The [mouse atlas study](https://www.nature.com/articles/s41586-023-06808-9)
provided pre-oriented MERFISH sections. Published section numbers define
order for [mouse 1](https://alleninstitute.github.io/abc_atlas_access/descriptions/Zhuang-ABCA-1.html)
(147 sections) and [mouse 2](https://alleninstitute.github.io/abc_atlas_access/descriptions/Zhuang-ABCA-2.html)
(66 sections). Nominal steps were 0.1 and 0.2 mm respectively. The release
uses directional Kendall's tau, averaged over two shuffles per mouse and
then equally over mice. Inspect `exact_edge` for local adjacency. None of
the four full orders was exact. The earlier 15-section tests were separate.
Reordering creates no new biological replicates. The known-position
experiment in [T18](../t18/) used no order estimates from this task.

The released path comparator was a follow-up control. It smoothed and
aggregated the maps to 80 by 90 bins, divided by each section's total,
took square roots and refined each greedy route with 2-opt before choosing
the shortest. The portable baseline skips aggregation, normalization and
2-opt, and the reader gets numerical grids in place of rendered panels.
Separate controls used spectral ordering, known endpoints or a second
mouse with known section order. The latter two used extra information.

