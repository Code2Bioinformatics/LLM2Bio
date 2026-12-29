"""Verify the illustrative splits against the archived paths and the web viewer."""

import csv
import json
from math import dist, hypot
from pathlib import Path
import unittest

from pipelines.dynamics import paths


HERE = Path(__file__).resolve().parent
TICKS = (20, 50, 100, 150, 200)
SPLITS = {"wall": (5, 16, 26, 22), "rim": (8, 9, 8, 8)}


def read_rows(region, tick):
    file = HERE / "paths" / region / f"branch{tick // 10}.csv"
    with file.open(encoding="ascii", newline="") as stream:
        return [list(map(int, row)) for row in csv.reader(stream)]


class BranchTests(unittest.TestCase):
    def test_viewer_uses_all_eight_decision_tables(self):
        file = HERE.parents[1] / "docs/assets/branches.js"
        target, payload = file.read_text(encoding="utf8").strip().split("=", 1)
        self.assertEqual(target.strip(), "window.L2B_BRANCHES")
        expected = {name: [read_rows(name, a) for a in TICKS[:-1]] for name in SPLITS}
        self.assertEqual(json.loads(payload.strip().removesuffix(";")), expected)

    def test_each_new_track_has_one_distinct_continuing_parent(self):
        for name, counts in SPLITS.items():
            data = paths.records(name)
            for j, pieces in enumerate(paths.tree(name)):
                a, b = TICKS[j:j + 2]
                rows = read_rows(name, a)
                original = data["paths"][j]
                expected = [end for start, end, *_ in original if not start]
                matched = {start: end for start, end, *_ in original if start and end}
                parents = {p["u"][0]: p for p in pieces if p["u"] and p["v"]}
                children = {p["v"][0]: p for p in pieces if p["u"] is None}
                with self.subTest(region=name, start=a):
                    self.assertEqual(len(rows), counts[j])
                    self.assertCountEqual([row[0] for row in rows], expected)
                    self.assertEqual(len({row[1] for row in rows}), len(rows))
                    self.assertCountEqual(children.keys(), expected)
                    self.assertEqual({k: p["v"][0] for k, p in parents.items()}, matched)
                    self.assertTrue(all(p.get("parent") is None for p in pieces if p["u"]))
                for child, parent, split, bend in rows:
                    with self.subTest(region=name, start=a, child=child):
                        event = children[child]
                        self.assertIn(parent, matched)
                        self.assertIs(event["parent"], parents[parent])
                        self.assertEqual(event["span"], (split, b))
                        self.assertTrue(a + 5 <= split <= b - 11)
                        self.assertEqual(event["bow"], bend)

    def test_birth_at_the_moving_parent_is_continuous(self):
        for name in SPLITS:
            for j, pieces in enumerate(paths.tree(name)):
                for p in pieces:
                    if p["u"] is not None:
                        continue
                    with self.subTest(region=name, start=TICKS[j], child=p["v"][0]):
                        split, end = p["span"]
                        parent = p["parent"]
                        x, y, size = paths.locate(parent, split)
                        self.assertEqual(size, 1)
                        self.assertIsNotNone(paths.locate(parent, split - 1 / 3))
                        self.assertIsNotNone(paths.locate(parent, end))
                        self.assertIsNone(paths.locate(p, split - 1e-6))
                        self.assertLess(dist(paths.locate(p, split), (x, y, 0)), 1e-9)
                        after = paths.locate(p, split + 1e-6)
                        self.assertLess(dist(after, (x, y, 0)), 1e-4)

    def test_signed_bends_follow_the_live_parent(self):
        for name in SPLITS:
            for j, pieces in enumerate(paths.tree(name)):
                for p in pieces:
                    if p["u"] is not None:
                        continue
                    with self.subTest(region=name, start=TICKS[j], child=p["v"][0]):
                        start, end = p["span"]
                        mid = (start + end) / 2
                        sx, sy, _ = paths.locate(p["parent"], start)
                        px, py, _ = paths.locate(p["parent"], mid)
                        x, y, _ = paths.locate(p, mid)
                        tx, ty = p["v"][1:3]
                        # The midpoint offset is normal to the initial direction,
                        # measured from halfway between the live parent and target.
                        dx, dy = tx - sx, ty - sy
                        ox, oy = x - (px + tx) / 2, y - (py + ty) / 2
                        self.assertAlmostEqual(ox * dx + oy * dy, 0)
                        self.assertAlmostEqual((dx * oy - dy * ox) / hypot(dx, dy), p["bow"])

    def test_measured_endpoints_and_every_movie_frame(self):
        for name in SPLITS:
            baseline = paths.intervals(paths.records(name))
            movie = paths.tree(name)
            self.assertEqual(len(movie), len(TICKS) - 1)
            for j, pieces in enumerate(movie):
                a, b = TICKS[j:j + 2]
                original = {p["track"]: p for p in baseline[j]}
                self.assertCountEqual([p["track"] for p in pieces], original.keys())
                for p in pieces:
                    with self.subTest(region=name, start=a, track=p["track"]):
                        old = original[p["track"]]
                        for key, tick in (("u", a), ("v", b)):
                            self.assertEqual(p[key], old[key])
                            actual = paths.locate(p, tick)
                            if old[key] is None:
                                self.assertIsNone(actual)
                            else:
                                self.assertLess(dist(actual, (*old[key][1:3], 1)), 1e-9)
                        last_size = 0
                        # Three movie frames per 0.1 day, including both measured anchors.
                        for frame in range(3 * a, 3 * b + 1):
                            tick = frame / 3
                            sample = paths.locate(p, tick)
                            if old["u"] is not None:
                                self.assertEqual(sample, paths.locate(old, tick), frame)
                            elif tick < p["span"][0]:
                                self.assertIsNone(sample, frame)
                            else:
                                self.assertIsNotNone(sample, frame)
                                x, y, size = sample
                                self.assertTrue(0 <= x <= 1000 and 0 <= y <= 1000, frame)
                                self.assertTrue(last_size <= size <= 1, frame)
                                self.assertEqual(size > 0, tick > p["span"][0], frame)
                                last_size = size


if __name__ == "__main__":
    unittest.main()
