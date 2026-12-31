"""Regression tests for the T19 endpoint maps and the two timing definitions."""

from itertools import permutations
from importlib.resources import files
import json
import unittest

import numpy as np

from llm2bio import catalog
from pipelines.dynamics import replay


class DynamicsReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = replay.replay(include_conditional=True)
        cls.direct = cls.results["scenario_a"]
        cls.rates = cls.results["rate_follow_up"]

    def test_all_published_contributions(self):
        task = next(item for item in catalog() if item["id"] == "t19")
        evidence = files("llm2bio").joinpath("data", "evidence", task["evidence_file"])
        expected = json.loads(evidence.read_text(encoding="ascii"))
        for method, key in (("reader", "model"), ("mean", "comparison")):
            actual = np.ravel(self.direct[method]["js_by_day_channel"])
            self.assertEqual(actual.shape, (12,))
            np.testing.assert_allclose(actual, expected[key], rtol=0, atol=1e-12)

    def test_reference_scores_and_ordering(self):
        expected = {
            "reader": (0.28415239242475837, 4, 1, 0),
            "mean": (0.283858906620581, 1, 6, 1),
            "linear": (0.29844035347905334, 4, 1, 0),
            "nearest": (0.33838030504829986, 3, 2, 1),
        }
        for method, (js, rank, tied, hits) in expected.items():
            result = self.direct[method]
            self.assertAlmostEqual(result["mean_js"], js, places=12)
            clock = result["timing"]
            self.assertEqual(clock["true_rank"], rank)
            self.assertEqual(clock["best_count"], tied)
            self.assertEqual(clock["nearest_day_hits"], hits)
            orders = [tuple(row["days"]) for row in clock["assignments"]]
            self.assertCountEqual(orders, permutations(replay.DAYS))
        reader = self.direct["reader"]["timing"]
        best = min(reader["assignments"], key=lambda item: item["cost"])
        self.assertEqual(best["days"], [10, 5, 15])
        self.assertAlmostEqual(best["cost"], 0.2748887175101833, places=12)
        self.assertIsNone(self.direct["mean"]["timing"]["change_cosine"])

    def test_endpoint_controls_and_js_units(self):
        anchors = np.zeros((2, 1, 8, 16))
        anchors[0, 0, 0, 0] = anchors[1, 0, 7, 15] = 1
        controls = replay.controls(anchors)
        np.testing.assert_allclose(controls["linear"][:, 0, 7, 15], [3 / 18, 8 / 18, 13 / 18])
        np.testing.assert_array_equal(controls["nearest"], anchors[[0, 0, 1]])
        np.testing.assert_allclose(replay.distance(anchors[0], anchors[1]), 1.0)
        np.testing.assert_allclose(replay.distance(anchors[0], anchors[0]), 0.0)

    def test_reference_and_reader_values_have_different_scales(self):
        values = json.loads((replay.DATA / "reader.json").read_text(encoding="ascii"))
        weights = replay.grids(values, replay.DAYS, replay.CHANNELS, probabilities=False)
        normalized = replay.normalize(weights)
        np.testing.assert_allclose(normalized.sum(axis=(-1, -2)), 1.0, atol=1e-14)
        with self.assertRaises(ValueError):
            replay.grids(values, replay.DAYS, replay.CHANNELS, probabilities=True)
        values["5"]["density"][0][0] = -1
        with self.assertRaises(ValueError):
            replay.grids(values, replay.DAYS, replay.CHANNELS, probabilities=False)
        with self.assertRaises(ValueError):
            replay.normalize(np.zeros((8, 16)))

    def test_conditional_analysis_keeps_density_sources_separate(self):
        default = replay.replay()
        self.assertNotIn("rate_follow_up", default)
        self.assertEqual(self.direct, default["scenario_a"])
        measured = self.rates["measured_density_js"]
        estimated = self.rates["predicted_density_js"]
        self.assertFalse(any(name.startswith("H") for name in estimated))
        self.assertAlmostEqual(measured["E_average"], 0.15244792878118638, places=12)
        self.assertAlmostEqual(measured["H_average"], 0.13610401877721945, places=12)
        self.assertAlmostEqual(estimated["E_average"], 0.2964359000323451, places=12)
        self.assertAlmostEqual(measured["E_median"], 0.15222082853453187, places=12)
        self.assertAlmostEqual(estimated["mean"], 0.29437707449797706, places=12)

    def test_conditional_clock_uses_rates_on_common_bins(self):
        self.assertEqual(self.rates["common_bins"], 83)
        clocks = self.rates["rate_rmse_timing"]
        for suffix in ("1", "2", "3", "_median"):
            self.assertEqual(clocks["E" + suffix]["true_rank"], 2)
            self.assertEqual(clocks["H" + suffix]["true_rank"], 1)
            self.assertEqual(clocks["H" + suffix]["best_count"], 1)
        self.assertEqual(clocks["mean"]["best_count"], 6)
        self.assertEqual(clocks["linear"]["best_count"], 1)
        cost = clocks["E_median"]["assignments"][0]["cost"]
        self.assertAlmostEqual(cost, 41.38661854385603, places=10)
        json.dumps(self.results, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
