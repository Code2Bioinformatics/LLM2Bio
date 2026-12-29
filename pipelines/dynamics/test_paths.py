"""Check the two illustrative moving windows against the archived decisions."""

from contextlib import redirect_stdout
import csv
import hashlib
import io
import json
import unittest

import numpy as np

from pipelines.dynamics import particles, paths


DAYS = (2, 5, 10, 15, 20)
COUNTS = {"wall": [80, 72, 82, 104, 118], "rim": [96] * 5}
LINKS = {"wall": [67, 66, 78, 96], "rim": [88, 87, 88, 88]}
SAME_LABEL = {"wall": [23, 25, 31, 7], "rim": [43, 32, 28, 0]}
# Canonical JSON of the source-verified dots and the four original reader CSVs.
SHA256 = {
    "wall": "9bc189ca0644a2eeeb4edd0b29158425d98c92faff396a1ea52d1dac3bac304d",
    "rim": "2ae1d30aefa48f1a965c9eed4dde142b9032de39960f60a411aee7e87d2d966d",
}


class PathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = paths.BUNDLE.read_text(encoding="ascii").strip()
        cls.bundle = json.loads(script.removeprefix("window.L2B_PATHS = ").removesuffix(";"))

    def test_both_windows_and_all_eight_response_files(self):
        self.assertEqual(set(self.bundle), set(COUNTS))
        for region, data in self.bundle.items():
            folder = paths.SOURCE / region
            raw = json.loads((folder / "dots.json").read_text(encoding="utf8"))
            raw["paths"] = []
            for day in DAYS[:-1]:
                with (folder / f"path{day}.csv").open(encoding="ascii", newline="") as f:
                    raw["paths"].append([list(map(int, row)) for row in csv.reader(f)])
            encoded = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
            self.assertEqual(hashlib.sha256(encoded).hexdigest(), SHA256[region])
            self.assertEqual(data, raw)
            self.assertEqual(paths.records(region), raw)

    def test_every_observation_in_the_full_section(self):
        player = particles.Player()
        seen = set()
        for region, data in self.bundle.items():
            width = data["width"]
            for i, day in enumerate(DAYS):
                points = data["points"][str(day)]
                count = COUNTS[region][i]
                self.assertEqual([p[0] for p in points], list(range(1, count + 1)))
                indices = [p[5] for p in points]
                self.assertTrue(all(0 <= k < len(player.xy[i]) for k in indices))
                seen.update((day, k) for k in indices)
                local = np.array([p[1:3] for p in points])
                self.assertTrue(np.all((local >= 0) & (local <= 1000)))
                xy = data["centers"][i] + (local - 500) * width / 1000
                # Half of one rounding unit in each of the two coordinate systems.
                tolerance = 0.05 + width / 2000 + 1e-10
                np.testing.assert_allclose(xy, player.xy[i][indices], rtol=0, atol=tolerance)
                np.testing.assert_array_equal([p[4] for p in points], player.group[i][indices])
        self.assertEqual(len(seen), 936)

    def test_unique_endpoints_continuing_track_ids_and_rates(self):
        for region, data in self.bundle.items():
            counts = COUNTS[region]
            previous, used = [], set()
            for j, pieces in enumerate(paths.intervals(data)):
                tracks = {p["track"] for p in pieces}
                self.assertEqual(len(tracks), len(pieces))
                starts = sorted((p["u"][0], p["track"]) for p in pieces if p["u"])
                ends = sorted((p["v"][0], p["track"]) for p in pieces if p["v"])
                self.assertEqual([i for i, _ in starts], list(range(1, counts[j] + 1)))
                self.assertEqual([i for i, _ in ends], list(range(1, counts[j + 1] + 1)))
                if j:
                    self.assertEqual(starts, previous)
                self.assertEqual(tracks & used, {track for _, track in previous})
                previous = ends
                used.update(tracks)
                links = [p for p in pieces if p["u"] and p["v"]]
                self.assertEqual(len(links), LINKS[region][j])
                same = sum(p["u"][3] == p["v"][3] for p in links)
                self.assertEqual(same, SAME_LABEL[region][j])
            k, n, m = sum(LINKS[region]), sum(counts[:-1]), sum(counts[1:])
            self.assertEqual(len(used), counts[0] + m - k)
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(paths.audit(region), [k, n, m])
            self.assertIn(f"{n-k} exits | {m-k} appearances", output.getvalue())
            self.assertIn(f"{k/n:.4%} earlier, {k/m:.4%} later", output.getvalue())

    def test_every_landmark_event_and_measured_anchor(self):
        for data in self.bundle.values():
            for j, pieces in enumerate(paths.intervals(data)):
                a, b = DAYS[j:j + 2]
                left, right = data["points"][str(a)], data["points"][str(b)]
                for p, row in zip(pieces, data["paths"][j], strict=True):
                    u, v, t, x, y, bow = row
                    self.assertTrue(u or v)
                    self.assertTrue(10 * a + 3 <= t <= 10 * b - 3)
                    self.assertTrue(0 <= x <= 1000 and 0 <= y <= 1000)
                    self.assertTrue(abs(bow) <= 45 and not (u and v and bow))
                    self.assertEqual(p["via"], (t, x, y))
                    self.assertEqual(p["bow"], bow)
                    self.assertEqual(p["u"], left[u - 1] if u else None)
                    self.assertEqual(p["v"], right[v - 1] if v else None)
                    start, end = (10 * a if u else t), (10 * b if v else t)
                    self.assertEqual(p["span"], (start, end))
                    self.assertIsNone(paths.locate(p, start - 0.01))
                    self.assertIsNone(paths.locate(p, end + 0.01))
                    # The film samples three frames per tenth of a day.
                    ticks = range(3 * start, 3 * end + 1)
                    z = np.array([paths.locate(p, k / 3) for k in ticks])
                    self.assertTrue(np.all((z[:, :2] >= 0) & (z[:, :2] <= 1000)))
                    self.assertTrue(np.all((z[:, 2] > 0) & (z[:, 2] <= 1)))
                    np.testing.assert_allclose(z[3 * (t - start), :2], [x, y], rtol=0, atol=1e-9)
                    if u:
                        np.testing.assert_allclose(z[0], [*p["u"][1:3], 1], rtol=0, atol=1e-9)
                    if v:
                        np.testing.assert_allclose(z[-1], [*p["v"][1:3], 1], rtol=0, atol=1e-9)
                    step = np.linalg.norm(np.diff(z[::3, :2], axis=0), axis=1)
                    self.assertTrue(0 < step.max() < 9)

    def test_smooth_links_and_signed_event_bends(self):
        for data in self.bundle.values():
            for pieces in paths.intervals(data):
                for p in pieces:
                    if p["u"] and p["v"]:
                        t = p["via"][0]
                        h = 1e-5
                        samples = [paths.locate(p, s) for s in (t - h, t, t + h)]
                        before, after = np.diff(samples, axis=0) / h
                        np.testing.assert_allclose(before, after, rtol=0, atol=1e-5)
                    else:
                        a, b = p["span"]
                        ticks = (a, (a + b) / 2, b)
                        first, mid, last = np.array([paths.locate(p, t)[:2] for t in ticks])
                        dx, dy = last - first
                        offset = mid - (first + last) / 2
                        signed = np.dot(offset, [-dy, dx]) / np.hypot(dx, dy)
                        self.assertAlmostEqual(signed, p["bow"])


if __name__ == "__main__":
    unittest.main()
