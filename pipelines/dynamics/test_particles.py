"""Regression tests for the illustrative motion of five independent sections."""

import base64
import csv
import hashlib
import json
import unittest

import numpy as np

from pipelines.dynamics import particles


TICKS = (20, 50, 100, 150, 200)
COUNTS = (7668, 8106, 9436, 9663, 11316)
# Independently repacked from the retained source rows and their local signals.
SOURCE_SHA256 = "2dcad1c48cd8051e9f0daa0c5c4da57997446004b8d9e8a050c0995e4e29f489"


def weights(xy):
    """Compute row-major weights from separable horizontal and vertical kernels."""
    x = np.exp(-0.5 * ((xy[:, :1] - [180, 350, 650, 820]) / 100) ** 2)
    y = np.exp(-0.5 * ((xy[:, 1:] - [170, 400, 630]) / 135) ** 2)
    w = (y[:, :, None] * x[:, None, :]).reshape(len(xy), 12)
    return w / w.sum(axis=1, keepdims=True)


class ParticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = particles.ASSET.read_text(encoding="ascii").strip()
        cls.bundle = json.loads(script.removeprefix("window.L2B_FLOW = ").removesuffix(";"))
        cls.player = particles.Player()

    def test_all_four_raw_fields_match_public_bundle(self):
        fields = []
        for a, b in zip(TICKS, TICKS[1:]):
            path = particles.HERE / "fields" / f"d{a // 10}_{b // 10}.csv"
            with path.open(encoding="ascii", newline="") as stream:
                rows = np.array(list(csv.reader(stream)), dtype=int)
            self.assertEqual(rows.shape, (b - a + 1, 26))
            np.testing.assert_array_equal(rows[:, 0], np.arange(a, b + 1))
            self.assertTrue(np.all(rows[0, 1:] == 0))
            self.assertEqual(rows[-1, 1], 1000)
            fade_step = np.diff(rows[:, 1])
            self.assertTrue(np.all((0 < fade_step) & (fade_step <= 40)))
            fields.append(rows.tolist())
        self.assertEqual(self.bundle["fields"], fields)

    def test_source_bytes_and_five_measured_frames(self):
        self.assertEqual(self.bundle["days"], [2, 5, 10, 15, 20])
        digest = hashlib.sha256()
        self.assertEqual(len(self.bundle["samples"]), 5)
        for i, packet in enumerate(self.bundle["samples"]):
            data = base64.b64decode(packet, validate=True)
            digest.update(data)
            rows = np.frombuffer(data, dtype=np.uint8).reshape(COUNTS[i], 9)
            xy = rows[:, [0, 2, 1, 3]].copy().view("<u2") / 10
            [(layer, points, opacity)] = self.player.frame(TICKS[i])
            self.assertEqual((layer, opacity), (i, 1))
            np.testing.assert_array_equal(points, xy)
            np.testing.assert_array_equal(self.player.group[i], rows[:, 4])
            np.testing.assert_array_equal(self.player.signal[i], rows[:, 5:])
        self.assertEqual(digest.hexdigest(), SOURCE_SHA256)

    def test_each_modeled_frame_uses_its_own_controls(self):
        basis = [weights(xy) for xy in self.player.xy]
        modeled = 0
        for i, rows in enumerate(self.bundle["fields"]):
            end = np.array(rows[-1][2:]).reshape(12, 2)
            for tick, blend, *controls in rows[1:-1]:
                delta = np.array(controls).reshape(12, 2)
                left, right = self.player.frame(tick)
                for j, layer in enumerate((left, right), start=i):
                    index, points, alpha = layer
                    self.assertEqual(index, j)
                    opacity = 1000 - blend if j == i else blend
                    self.assertAlmostEqual(alpha, opacity / 1000)
                    shift = delta if j == i else delta - end
                    expected = self.player.xy[j] + basis[j] @ shift / 10
                    np.testing.assert_allclose(points, expected, rtol=0, atol=1e-10)
                modeled += 1
        self.assertEqual(modeled, 176)

    def test_motion_and_display_bounds(self):
        previous = {}
        moved = [np.zeros(n, dtype=bool) for n in COUNTS]
        for tick in range(20, 201):
            for i, points, _ in self.player.frame(tick):
                # The 15-unit display padding leaves over 12 units for dot radii.
                self.assertTrue(np.all((points >= 0) & (points <= [1003, 803])), tick)
                if i in previous:
                    step = np.linalg.norm(points - previous[i], axis=1)
                    self.assertLess(step.max(), 3, tick)
                    moved[i] |= step > 1e-6
                previous[i] = points
        self.assertEqual(sum(np.count_nonzero(mask) for mask in moved), 46189)

    def test_rejects_out_of_range_or_fractional_ticks(self):
        for tick in (19, 201, 20.5):
            with self.assertRaises(ValueError):
                list(self.player.frame(tick))


if __name__ == "__main__":
    unittest.main()
