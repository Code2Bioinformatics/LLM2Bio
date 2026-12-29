"""Cross-check the full-section movie, its browser tables and both local windows."""

import json
from pathlib import Path
import unittest

import numpy as np

from pipelines.dynamics import particles, paths, whole


TICKS = (20, 50, 100, 150, 200)
COUNTS = (7668, 8106, 9436, 9663, 11316)
# Continuing sources, new branches and departing sources, counted from the public rows.
TOTALS = ((6480, 1626, 1188), (7535, 1901, 571),
          (7357, 2306, 2079), (8307, 3009, 1356))


class WholeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.player = particles.Player()
        cls.renderer = whole.Renderer(cls.player)
        cls.windows = [(paths.records(name), paths.tree(name)) for name in ("wall", "rim")]

    def test_small_and_fully_reserved_windows(self):
        x = np.array([[0., 0.]])
        y = np.array([[1., 0.], [2., 1.]])
        free, pending = np.ones(1, bool), np.ones(2, bool)
        p, c = whole.nearest_slots(x, y, free, pending)
        self.assertEqual((p.tolist(), c.tolist()), ([0], [1]))
        self.assertTrue(pending.all())
        p, c = whole.nearest_slots(x, y, ~free, ~pending)
        self.assertEqual((p.tolist(), c.tolist()), ([-1], [-1]))
        with self.assertRaisesRegex(ValueError, "one branch"):
            whole.nearest_slots(x, y, ~free, pending)

    def test_browser_rows_cover_each_source_and_target_once(self):
        asset = Path(__file__).resolve().parents[2] / "docs/assets/whole-data.js"
        name, text = asset.read_text(encoding="ascii").strip().split("=", 1)
        self.assertEqual(name.strip(), "window.L2B_WHOLE")
        tables = json.loads(text.strip().removesuffix(";"))
        self.assertEqual(len(tables), 4)
        for j, rows in enumerate(tables):
            a, b = TICKS[j:j + 2]
            n, m = COUNTS[j:j + 2]
            grid = np.asarray(rows)
            self.assertEqual(grid.shape, (n, 4))
            self.assertTrue(np.issubdtype(grid.dtype, np.integer))
            np.testing.assert_array_equal(grid, self.renderer.tables[j])
            np.testing.assert_array_equal(grid, whole.layout(self.player, self.windows, j))
            primary, child, event, switch = grid.T
            self.assertTrue(np.all((-1 <= grid[:, :2]) & (grid[:, :2] < m)))
            targets = grid[:, :2].ravel()
            np.testing.assert_array_equal(np.sort(targets[targets >= 0]), np.arange(m))
            self.assertTrue(np.all(primary[child >= 0] >= 0))
            counts = (sum(p >= 0 for p, *_ in rows), sum(c >= 0 for _, c, *_ in rows),
                      sum(p == -1 for p, *_ in rows))
            self.assertEqual(counts, TOTALS[j])
            self.assertEqual((counts[0] + counts[2], counts[0] + counts[1]), (n, m))
            special = (primary < 0) | (child >= 0)
            self.assertTrue(np.all(event[~special] == 0))
            self.assertTrue(np.all((event[special] > a) & (event[special] < b)))
            self.assertTrue(np.all((a < switch) & (switch < b)))
            self.assertTrue(np.all((a + 3 <= event[child >= 0]) & (event[child >= 0] <= b - 6)))

    def test_measured_frames_and_both_sides_of_each_boundary(self):
        for k, tick in enumerate(TICKS):
            xy, group, size = self.renderer.frame(tick)
            np.testing.assert_array_equal(xy, self.player.xy[k])
            np.testing.assert_array_equal(group, self.player.group[k])
            np.testing.assert_array_equal(size, np.ones(COUNTS[k]))
        for j, grid in enumerate(self.renderer.tables):
            n = COUNTS[j]
            starts = np.r_[np.arange(n), np.full(n, -1)]
            ends = np.r_[grid[:, 0], grid[:, 1]]
            for k, ids in ((j, starts), (j + 1, ends)):
                xy, group, size = self.renderer.geometry(j, TICKS[k])
                active = ids >= 0
                np.testing.assert_array_equal(size, active.astype(float))
                np.testing.assert_array_equal(xy[active], self.player.xy[k][ids[active]])
                np.testing.assert_array_equal(group[active], self.player.group[k][ids[active]])

    def test_all_origins_and_changes_in_visible_tracks(self):
        for j, grid in enumerate(self.renderer.tables):
            n = COUNTS[j]
            primary, child, event, switch = grid.T
            continued, split, exited = TOTALS[j]
            parents = child >= 0
            self.assertTrue(np.all(np.any(self.player.xy[j][parents] !=
                                          self.player.xy[j + 1][primary[parents]], axis=1)))
            births = deaths = 0
            previous = np.r_[np.ones(n, bool), np.zeros(n, bool)]
            a, b = TICKS[j:j + 2]
            for tick in range(a, b + 1):
                xy, group, size = self.renderer.geometry(j, tick)
                active = size > 0
                self.assertTrue(np.isfinite(xy).all())
                self.assertTrue(np.all((size >= 0) & (size <= 1)))
                self.assertTrue(np.all((xy[active] >= 0) & (xy[active] <= [1000, 800])))
                self.assertTrue(np.all(size[:n][primary >= 0] == 1))
                starting = np.flatnonzero(parents & (event == tick))
                np.testing.assert_array_equal(xy[starting], xy[n + starting])
                self.assertTrue(np.all(previous[starting]))
                np.testing.assert_array_equal(active[n:], parents & (event < tick))
                np.testing.assert_array_equal(size[n:][parents],
                                              np.clip((tick - event[parents]) / 5, 0, 1))
                expected = self.player.group[j].copy()
                changed = (primary >= 0) & (switch <= tick)
                expected[changed] = self.player.group[j + 1][primary[changed]]
                np.testing.assert_array_equal(group[:n], expected)
                np.testing.assert_array_equal(group[n:][active[n:]],
                                              self.player.group[j + 1][child[active[n:]]])
                self.assertFalse(np.any(active[:n] & ~previous[:n]))
                self.assertFalse(np.any(~active[n:] & previous[n:]))
                births += np.count_nonzero(active & ~previous)
                deaths += np.count_nonzero(~active & previous)
                previous = active
                if a < tick < b:
                    points, colors, radii = self.renderer.frame(tick)
                    np.testing.assert_array_equal(points, xy[active])
                    np.testing.assert_array_equal(colors, group[active])
                    np.testing.assert_allclose(radii**2, size[active], rtol=0, atol=1e-12)
            self.assertEqual((n - deaths, births, deaths), (continued, split, exited))

    def test_field_grid_and_branch_separation_outside_the_windows(self):
        for j, grid in enumerate(self.renderer.tables):
            primary, child, event, _ = grid.T
            outside = np.ones(len(grid), dtype=bool)
            for _, movie in self.windows:
                outside[[p["u"][5] for p in movie[j] if p["u"]]] = False
            linked = outside & (primary >= 0)
            exits = outside & (primary < 0)
            start, target = self.player.xy[j:j + 2]
            weights, field = self.player.basis[j], self.player.fields[j]
            final = field[-1, 2:].reshape(12, 2)
            for tick, progress, *controls in field:
                xy, _, size = self.renderer.geometry(j, tick)
                # Blend the forward and backward field predictions at the same source.
                controls = np.reshape(controls, (12, 2))
                forward = start + weights @ controls / 10
                backward = target[primary[linked]] + weights[linked] @ (controls - final) / 10
                q = progress / 1000
                expected = forward[linked] * (1 - q) + backward * q
                np.testing.assert_allclose(xy[:len(grid)][linked], expected, rtol=0, atol=1e-10)
                np.testing.assert_allclose(xy[:len(grid)][exits], forward[exits], rtol=0, atol=1e-10)
                np.testing.assert_array_equal(size[:len(grid)][exits], np.clip((event[exits] - tick) / 4, 0, 1))
                idx = np.flatnonzero(outside & (child >= 0) & (event <= tick))
                separation = target[child[idx]] - target[primary[idx]]
                fraction = (tick - event[idx]) / (TICKS[j + 1] - event[idx])
                np.testing.assert_allclose(xy[len(grid) + idx] - xy[idx],
                                           separation * fraction[:, None], rtol=0, atol=1e-10)

    def test_local_routes_override_section_motion_and_event_ticks(self):
        for j, grid in enumerate(self.renderer.tables):
            a, b = TICKS[j:j + 2]
            routes = []
            for data, movie in self.windows:
                centers = np.linspace(*data["centers"][j:j + 2], b - a + 1)
                for p in movie[j]:
                    if p["u"]:
                        slot = p["u"][5]
                        self.assertEqual(grid[slot, 0], p["v"][5] if p["v"] else -1)
                        if not p["v"]:
                            self.assertEqual(grid[slot, 2], p["span"][1])
                    else:
                        parent = p["parent"]["u"][5]
                        slot = len(grid) + parent
                        self.assertEqual(tuple(grid[parent, 1:3]), (p["v"][5], p["span"][0]))
                    routes.append((slot, centers, data["width"], p))
            slots = [s for s, *_ in routes]
            self.assertEqual(len(slots), len(set(slots)))
            for tick in range(a + 1, b):
                xy, _, size = self.renderer.geometry(j, tick)
                positions, factors, visible = [], [], []
                for slot, centers, width, p in routes:
                    pos = paths.locate(p, tick)
                    factors.append(0 if pos is None else pos[2])
                    if pos is not None:
                        positions.append(centers[tick - a] + width * (np.array(pos[:2]) / 1000 - .5))
                        visible.append(slot)
                np.testing.assert_array_equal(size[slots], factors)
                np.testing.assert_allclose(xy[visible], positions, rtol=0, atol=1e-10)

    def test_only_integer_ticks_in_the_selected_interval(self):
        for tick in (19, 201, 20.5):
            with self.assertRaises(ValueError):
                self.renderer.frame(tick)
        for j, (a, b) in enumerate(zip(TICKS, TICKS[1:])):
            for tick in (a - 1, b + 1, a + .5):
                with self.assertRaises(ValueError):
                    self.renderer.geometry(j, tick)


if __name__ == "__main__":
    unittest.main()
