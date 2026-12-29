# Hypothetical cell paths in two moving windows

Five independent [ARTISTA forebrain sections](../../../SOURCES.md#artista)
supply **936 measured positions**. Cell identities across sections are
unknown. The animation illustrates one possible way to connect the points.
Its 658 direct continuations, 102 branches and 64 exits describe the display.
They provide no evidence of individual migration, division, death or lineage.

A general-purpose multimodal LLM chose the window centers and wrote the
trajectory decisions directly from paired plots and tables of positions and
annotations. The prompt imposed a strong prior for short moves and high
continuity, aiming to match 85–95% of the smaller set where feasible.
Similar labels were preferred at comparable distances. In a second pass,
the LLM assigned every remaining later point to a moving continuation.
No trajectory model was trained or fitted, and no matching solver chose links.

## Measured inputs

The [wall](wall/dots.json) and [rim](rim/dots.json) files store centers,
widths and points for days 2, 5, 10, 15 and 20 after injury, in that order.
Centers use the [full section](../fields/) plot coordinates, with x increasing
to the right and y downward.

| Window | Center x by day | Center y | Width | Selection | Counts by day |
| --- | --- | ---: | ---: | --- | --- |
| Medial wall | 661, 684, 700, 706, 675 | 340 | 56 | All points strictly inside the square | 80, 72, 82, 104, 118 |
| Outer rim | 729, 798, 745, 814, 801 | 210 | 94 | 96 nearest points by Euclidean distance | 96 on each day |

Each point is `[id, x, y, annotation, color_group, layer_index]`. IDs start
at 1 within each day and window. Local coordinates are rounded to integers
after scaling the window width to 1,000 and placing its center at (500, 500).
`layer_index` is the zero-based row in that day's
[full display layer](../../../docs/assets/particles.js).

## Decisions and rendering

Each window has four pairs of headerless integer CSVs. The filename suffix
gives the starting day. Ticks count tenths of a day from injury.

- The eight original `path*.csv` files contain `early_id,late_id,tick,x,y,bend`.
  Two nonzero IDs define a piecewise cubic continuation through (x, y) at
  the given tick. A zero late ID marks an exit at that time and position.
  A zero early ID preserves a provisional independent start.
- The eight `branch*.csv` files contain `late_child_id,early_parent_id,split,bend`.
  Each row supersedes the provisional start for that child. Each parent
  continues moving and branches at most once per interval. Bend is a signed
  perpendicular offset in local units.

For split tick `s` and final tick `b`, let `P(t)` be the moving parent's
position, `Y` the child's measured target and `n` the fixed unit normal
to `Y - P(s)`, oriented as `(-dy, dx)`. For `s <= t <= b`,

```text
r = (t - s) / (b - s)
child(t) = (1 - r) * P(t) + r * Y + 4 * r * (1 - r) * bend * n
```

The child starts at the parent's center with zero radius. Its displayed area
grows linearly over five ticks while its radius follows the square root of that
fraction. The replay reproduces every measured endpoint at the stored display
precision. The 24 fps film samples three frames per tick, including a final
frame on day 20. These 541 frames use the same curves as the interactive view.

Run the [replay and checks](../paths.py) from the repository root.

```sh
python pipelines/dynamics/paths.py
python -m unittest pipelines.dynamics.test_paths pipelines.dynamics.test_branches
```
