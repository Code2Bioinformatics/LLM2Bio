"""Recompute the T02 and T12 comparisons and optionally T01, entirely offline."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if not __package__:
    sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from pipelines.temporal import gene_panels, time_order
from pipelines.temporal.replay_io import export, require


def row(tables, table, **keys):
    matches = [
        record for record in tables[table]
        if all(record[k] == v for k, v in keys.items())
    ]
    require(len(matches) == 1, f"Expected one row in {table} for {keys}")
    return matches[0]


def replay(with_sections=False):
    """Keep the per-task summaries together, including all recorded display conditions."""
    tables = {"summary": [], "representations": []}
    if with_sections:
        from pipelines.sections import replay as sections

        result = sections.replay()
        tables["summary"].append(result["summary"])
        tables["representations"].extend(result["representations"])
    for pipeline in (time_order, gene_panels):
        for name, rows in pipeline.score().items():
            tables.setdefault(name, []).extend(rows)
    return tables


def check_representations(tables):
    """Require one matching score and the right summary flag for every condition."""
    tasks = {r["task"] for r in tables["summary"]}
    with (ROOT / "reports" / "representations.csv").open(encoding="utf-8-sig", newline="") as src:
        expected = [r for r in csv.DictReader(src) if r["task"] in tasks]
    keys = {(r["task"], r["condition"]) for r in expected}
    require(len(keys) == len(expected) == len(tables["representations"]),
            "Missing or duplicate input conditions")
    for item in expected:
        task, condition = item["task"], item["condition"]
        record = row(tables, "representations", task=task, condition=condition)
        np.testing.assert_allclose(record["score"], float(item["score"]), rtol=0, atol=1e-12,
                                   err_msg=f"{task} {condition}")
        main = row(tables, "summary", task=task)["condition"]
        summary = item["in_summary"] == "1"
        require(item["in_summary"] in ("0", "1")
                and summary == (record["role"] == "summary") == (main == condition),
                f"Unexpected summary condition for {task} {condition}")
    return len(expected)


def check(tables):
    """Check study endpoints and sensitivity estimates after recomputing the scores."""
    checks = check_representations(tables)

    def verify(record, **expected):
        nonlocal checks
        for field, value in expected.items():
            np.testing.assert_allclose(
                record[field], value, rtol=0, atol=1e-11, err_msg=field,
            )
            checks += 1

    for name, tau, last in (
        (time_order.MAIN, 0.784138855001307, 0.8241102430555556),
        (time_order.BARS, 0.7294188918681979, 0.6603732638888888),
        (time_order.MODULES, 0.7671417912575378, 0.7776150173611112),
        ("HVG_PC1", 0.7851380689051471, 0.8445095486111112),
        ("stage_3_sm", 0.7671664269332441, 0.7931857638888888),
    ):
        verify(row(tables, "time_scores", n=384, method=name),
               n=384, cross_pairs=55296, tau=tau, last_adjacent=last)
    verify(row(tables, "time_scores", n=384, method=time_order.MODULES),
           reversed=3362, cross_ties=147, same_day_ties=1329)
    verify(row(tables, "time_scores", n=384, method=time_order.MAIN),
           correct=52345, reversed=2810, cross_ties=141, same_day_ties=1227)
    verify(row(tables, "time_deltas", left=time_order.MAIN, right=time_order.MODULES),
           delta=0.016997063743769414, low=0.004223635218652236, high=0.029077304143742773)
    verify(row(tables, "time_deltas", left=time_order.HEATMAPS, right=time_order.MODULES, n=192),
           delta=0.009714767496955101, low=-0.020557860312455954, high=0.04247685003213686)
    verify(row(tables, "time_scores", n=384, method="stage_3_sm"),
           reversed=3188, cross_ties=0, same_day_ties=0)
    verify(row(tables, "time_deltas", left=time_order.MODULES, right=time_order.BARS),
           delta=0.037722899389339926, low=0.017806309539534687,
           high=0.062285283441082834, wins=6, losses=2)
    verify(row(tables, "time_deltas", left=time_order.MODULES, right="HVG_PC1"),
           delta=-0.01799627764760936, low=-0.04362447479264753,
           high=0.002566421071190579, wins=3, losses=5)
    verify(row(tables, "time_deltas", left=time_order.MODULES, right="stage_3_sm"),
           delta=-0.000024635675706319304, low=-0.013822028787865339,
           high=0.01508023854298216)
    verify(row(tables, "time_preprocessing", left="stage_3_sm", right="stage_3"),
           direct_gain=0.0408360869937483, model_minus_direct=-0.003113187604408374)
    verify(row(tables, "time_pair_gains", left=time_order.MODULES, earlier=2, later=3),
           net_pair_points=1080.5)
    net = sum(r["net_pair_points"] for r in tables["time_pair_gains"]
              if r["left"] == time_order.MODULES)
    verify({"net": net}, net=1122.5)

    panel_checks = [
        (2, gene_panels.MAIN, 0.853941425344605, 7, 15.5),
        (2, "donor_heatmaps", 0.8192260348169851, 8, 15),
        (1, "daily_donor_table", 0.836960871596311, 9, 18),
        (1, "daily_cell_table", 0.867778768819687, 8, 18),
        (1, "combined_table", 0.8574170664498713, 9, 18),
        (1, "cell_eta", 0.8739962018448182, 8, 19),
        (1, "donor_eta", 0.8279706999457407, 9, 18),
        (2, "daily_donor_table", 0.809057582065253, 8, 15),
        (2, "daily_cell_table", 0.8436667010650707, 8, 15),
        (2, "combined_table", 0.8163135193866752, 8, 15),
        (2, "cell_eta", 0.8521025501899079, 8, 16),
        (2, "donor_eta", 0.807555615843733, 8, 15),
    ]
    for panel, name, rho, k10, k20 in panel_checks:
        verify(row(tables, "panel_scores", panel=panel, method=name),
               rho=rho, top10=k10, top20=k20)
    verify(row(tables, "panel_deltas", panel=2, left=gene_panels.MAIN, right=gene_panels.CELL),
           delta=0.01027472427953402, gene_low=-0.009822599708625169,
           gene_high=0.034088339637684324, validation_low=0.0007759762293482576,
           validation_high=0.02051698151015273)
    verify(row(tables, "panel_deltas", panel=1, left="daily_cell_table", right="daily_donor_table"),
           delta=0.030817897223375912, gene_low=0.00024473854058395633,
           gene_high=0.06700298677410295, validation_low=0.013485240056787097,
           validation_high=0.04665628632046337)
    verify(row(tables, "panel_deltas", panel=2, left="daily_cell_table", right="daily_donor_table"),
           delta=0.03460911899981767, gene_low=0.0024517345984976027,
           gene_high=0.07617567509930034, validation_low=0.010460457021337192,
           validation_high=0.05613227572791764, different_ranks=90)
    for left, right in (
        ("page_donor_eta", "donor_eta"), ("page_cell_eta", "cell_eta"), ("page_mean_rank", "mean_rank")
    ):
        verify(row(tables, "panel_deltas", panel=2, left=left, right=right),
               delta=0, different_ranks=0, validation_low=0, validation_high=0)
    verify(row(tables, "panel_deltas", panel=1, left="page_cell_eta", right="cell_eta"),
           different_ranks=2, delta=0.0001763429191536936)
    verify(row(tables, "panel_input_gains", panel=1), model_minus_direct=-0.015207604675701814)
    verify(row(tables, "panel_input_gains", panel=2), model_minus_direct=-0.009937815346357182)
    verify(row(tables, "panel_resampling", panel=2, resampled="both"),
           positive=1884, low=-0.00835661964188823, high=0.10375847802495934)
    return checks


def display(tables):
    print("Task comparisons | model minus comparison")
    print(f"{'Task':<6}{'Input':<24}{'Metric':<16}{'N':>5}{'Model':>13}"
          f"  {'Comparison':<23}{'Score':>12}{'Delta':>13}")
    for r in tables["summary"]:
        print(f"{r['task']:<6}{r['condition']:<24}{r['metric']:<16}{r['n']:>5}"
              f"{r['model']:>13.8f}  {r['comparison_name']:<23}"
              f"{r['comparison']:>12.8f}{r['delta']:>+13.8f}")
    if any(r["task"] == "T01" for r in tables["summary"]):
        print("T01 uses three shuffles of the same five sections and one count order.")
    print("\nExploratory input comparisons on the same cases within each task")
    print(f"{'Task':<6}{'Condition':<32}{'Role':<18}{'Readings':>9}{'Score':>13}")
    for r in tables["representations"]:
        print(f"{r['task']:<6}{r['condition']:<32}{r['role']:<18}"
              f"{r['readings']:>9}{r['score']:>13.8f}")
    print("\nT02  Paired 95% experiment intervals for differences in tau-b")
    for left, right, n in (
        (time_order.MAIN, "HVG_PC1", 384), (time_order.MAIN, time_order.MODULES, 384),
        (time_order.MODULES, time_order.BARS, 384),
        (time_order.HEATMAPS, time_order.MODULES, 192),
    ):
        r = row(tables, "time_deltas", left=left, right=right, n=n)
        print(f"{n} cells  {left} - {right}  {r['delta']:+.8f}"
              f"  [{r['low']:+.8f}, {r['high']:+.8f}]")
    print("The 192 additional cells share donors and experiments with the 384 queries.")
    print("\nT12  Panel 2, 96 genes")
    print(f"{'Input':<24}{'Rho':>12}{'Top 10':>10}{'Top 20':>10}")
    for method in (gene_panels.MAIN, "cell_eta", gene_panels.CELL, "donor_heatmaps"):
        r = row(tables, "panel_scores", panel=2, method=method)
        print(f"{method:<24}{r['rho']:12.8f}{r['top10']:10g}{r['top20']:10g}")
    r = row(tables, "panel_deltas", panel=2, left=gene_panels.MAIN, right="cell_eta")
    print(f"Curves minus cell-level eta squared  {r['delta']:+.8f}")
    print(f"Gene interval [{r['gene_low']:+.8f}, {r['gene_high']:+.8f}]  "
          f"Validation experiment interval [{r['validation_low']:+.8f}, {r['validation_high']:+.8f}]")
    print("Panel 1 tests different genes on the same donors. All intervals keep predictions fixed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-sections", action="store_true",
                        help="include T01 density maps and three other ARTISTA displays")
    parser.add_argument("--check", action="store_true",
                        help="also check the representation table and numerical controls")
    parser.add_argument("--output-dir", type=Path, metavar="DIR",
                        help="export all result tables as new CSV files in DIR")
    args = parser.parse_args()
    tables = replay(with_sections=args.with_sections)
    checks = check(tables) if args.check else None
    display(tables)
    if checks is not None:
        print(f"\nPassed {checks} checks including {len(tables['representations'])} input conditions.")
    if args.output_dir:
        export(tables, args.output_dir)
        print(f"Wrote {len(tables)} CSV tables.")


if __name__ == "__main__":
    main()
