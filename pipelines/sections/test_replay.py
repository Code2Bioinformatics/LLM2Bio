"""Check tied stages, historical cohorts and the separate rule summaries."""

import math
import unittest

from pipelines.sections import replay


class SectionTests(unittest.TestCase):
    def test_tied_reference_accepts_either_order(self):
        a = replay.score([1, 1, 2, 2, 3, 3], "BADCFE")
        self.assertEqual(a["exact"], 1)
        self.assertEqual(a["correct_pairs"], 12)
        self.assertEqual(a["total_pairs"], 12)
        self.assertAlmostEqual(a["tau_b"], math.sqrt(12 / 15))
        self.assertEqual(replay.score([1, 2, 3, 4, 4], "ABCED")["total_pairs"], 9)

    def test_direction_and_invalid_answers(self):
        self.assertEqual(replay.score([1, 2, 3], "CBA")["correct_pairs"], 0)
        with self.assertRaises(ValueError):
            replay.score([1, 2, 3], "AAB")
        with self.assertRaises(ValueError):
            replay.score([1, 1], "AB")

    def test_records_and_separate_controls(self):
        result = replay.replay()
        self.assertEqual(len(result["reader"]["trials"]), 145)
        self.assertEqual(len(result["rule"]["trials"]), 39)
        self.assertEqual(len({r["cohort"] for r in result["reader"]["trials"]}), 6)
        for experiment, condition, counts in [
            ("mouse", "marker_maps", (12, 12, 81, 81)),
            ("mouse", "stroke_replacement", (0, 3, 12, 18)),
            ("mouse", "matched_genes", (7, 12, 71, 81)),
            ("mouse", "spatial_shuffle", (3, 4, 26, 27)),
            ("artista", "expression_maps", (1, 3, 27, 30)),
            ("artista_follow_up", "equal_points", (1, 5, 45, 50)),
            ("artista_follow_up", "matched_bounds", (2, 5, 47, 50)),
            ("artista_follow_up", "equal_area_shape", (0, 5, 45, 50)),
        ]:
            row = next(r for r in result["reader"]["summaries"]
                       if r["experiment"] == experiment and r["condition"] == condition)
            self.assertEqual(tuple(row[k] for k in ("exact", "trials", "correct_pairs",
                                                    "total_pairs")), counts)
        count = next(r for r in result["rule"]["summaries"] if r["condition"] == "total_count")
        self.assertEqual((count["trials"], count["exact"]), (1, 1))
