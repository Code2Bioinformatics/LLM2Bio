"""Regression checks for the three task comparisons and their statistical controls."""
from __future__ import annotations

import csv
from pathlib import Path
import tempfile
import unittest

import numpy as np

from pipelines.temporal import gene_panels, replay_io, run, time_order


class TemporalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = run.replay(with_sections=True)

    def test_all_conditions_and_study_checks(self):
        for task, name, n, conditions in (
            ("T01", "density_maps", 3, 4),
            ("T02", "marker_day_references", 384, 5),
            ("T12", "curves_table", 96, 10),
        ):
            summary = run.row(self.tables, "summary", task=task)
            self.assertEqual((summary["condition"], summary["n"]), (name, n))
            self.assertEqual(sum(r["task"] == task for r in self.tables["representations"]),
                             conditions)
            self.assertAlmostEqual(summary["delta"], summary["model"] - summary["comparison"])
        self.assertEqual(run.check_representations(self.tables), 19)
        run.check(self.tables)

    def test_order_invariant_evidence_keeps_joint_ranks_and_ties(self):
        pairs = replay_io.paired_ranks([1, 1, 2, 2], [4, 4, 6, 8])
        self.assertEqual(pairs, replay_io.paired_ranks([2, 1, 2, 1], [6, 4, 8, 4]))
        self.assertEqual(pairs[(1, 1)], 2)
        self.assertNotEqual(pairs, replay_io.paired_ranks([1, 1, 2, 2], [4, 6, 4, 8]))

    def test_cell_samples_remain_separate(self):
        for n, cross_pairs, counts in ((384, 55296, [96] * 4), (192, 13796, [48, 54, 44, 46])):
            day, block, scores = time_order.load_orders(replication=n == 192)
            self.assertEqual(np.bincount(day).tolist(), counts)
            self.assertEqual(len(np.unique(block)), 8)
            self.assertEqual(time_order.MAIN in scores, n == 384)
            for name in scores:
                result = run.row(self.tables, "time_scores", method=name, n=n)
                self.assertEqual(result["cross_pairs"], cross_pairs)
                self.assertEqual(result["role"] == "replication", n == 192)

    def test_tiles_average_complete_readings(self):
        for tile in gene_panels.TILES:
            result = run.row(self.tables, "representations", task="T12", condition=tile)
            readings = [run.row(self.tables, "panel_scores", panel=2, method=f"{tile}_{i}")["rho"]
                        for i in (1, 2)]
            self.assertEqual(result["readings"], 2)
            self.assertAlmostEqual(result["score"], sum(readings) / 2)
        rows = replay_io.records("panel_displays.csv")
        with self.assertRaisesRegex(ValueError, "repeated"):
            gene_panels.display_ranks(rows + [rows[0]], int(rows[0]["panel"]))

    def test_fractional_top_set_and_pair_credit(self):
        weights = gene_panels.top_weights(np.array([1, 2, 2, 4]), 2)
        np.testing.assert_array_equal(weights, [0, 0.5, 0.5, 1])
        pairs = time_order.day_pairs(np.arange(4), np.array([1, 1, 2, 3]), "test", "pooled")
        self.assertEqual(pairs[0]["accuracy"], 0.5)

    def test_export_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            replay_io.export(self.tables, target)
            for name, records in self.tables.items():
                with (target / f"{name}.csv").open(encoding="utf-8", newline="") as src:
                    self.assertEqual(len(list(csv.DictReader(src))), len(records))
            with self.assertRaises(FileExistsError):
                replay_io.export(self.tables, target)
