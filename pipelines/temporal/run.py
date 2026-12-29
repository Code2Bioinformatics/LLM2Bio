"""Offline replay of the Cuomo temporal ordering and two gene-panel evaluations."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

import gene_panels
import time_order
from replay_io import export, require


def row(tables, table, **keys):
    matches = [
        record for record in tables[table]
        if all(record[k] == v for k, v in keys.items())
    ]
    require(len(matches) == 1, f"Expected one row in {table} for {keys}")
    return matches[0]


def check(tables):
    """Regression checks against author results. These constants do not enter scoring."""
    checks = 0

    def verify(record, **expected):
        nonlocal checks
        for field, value in expected.items():
            np.testing.assert_allclose(
                record[field], value, rtol=0, atol=1e-11, err_msg=field,
            )
            checks += 1

    for name, tau, last in (
        ("C00", 0.7294188918681979, 0.6603732638888888),
        ("C07", 0.7671417912575378, 0.7776150173611112),
        ("HVG_PC1", 0.7851380689051471, 0.8445095486111112),
        ("legacy_stage_sm", 0.7671664269332441, 0.7931857638888888),
    ):
        verify(row(tables, "time_scores", method=name),
               n=384, cross_pairs=55296, tau=tau, last_adjacent=last)
    verify(row(tables, "time_scores", method="C07"),
           reversed=3362, cross_ties=147, same_day_ties=1329)
    verify(row(tables, "time_scores", method="legacy_stage_sm"),
           reversed=3188, cross_ties=0, same_day_ties=0)
    verify(row(tables, "time_deltas", left="C07", right="C00"),
           delta=0.037722899389339926, low=0.017806309539534687,
           high=0.062285283441082834, wins=6, losses=2)
    verify(row(tables, "time_deltas", left="C07", right="HVG_PC1"),
           delta=-0.01799627764760936, low=-0.04362447479264753,
           high=0.002566421071190579, wins=3, losses=5)
    verify(row(tables, "time_deltas", left="C07", right="legacy_stage_sm"),
           delta=-0.000024635675706319304, low=-0.013822028787865339,
           high=0.01508023854298216)
    verify(row(tables, "time_preprocessing", left="legacy_stage_sm", right="legacy_stage"),
           direct_gain=0.0408360869937483, model_minus_direct=-0.003113187604408374)
    verify(row(tables, "time_revision", earlier=2, later=3), net_pair_points=1080.5)
    verify({"net": sum(r["net_pair_points"] for r in tables["time_revision"])}, net=1122.5)

    frozen = [
        (1, "P", 0.836960871596311, 9, 18),
        (1, "C", 0.867778768819687, 8, 18),
        (1, "D", 0.8574170664498713, 9, 18),
        (1, "cell_eta", 0.8739962018448182, 8, 19),
        (1, "partial", 0.8279706999457407, 9, 18),
        (2, "P", 0.809057582065253, 8, 15),
        (2, "C", 0.8436667010650707, 8, 15),
        (2, "D", 0.8163135193866752, 8, 15),
        (2, "cell_eta", 0.8521025501899079, 8, 16),
        (2, "partial", 0.807555615843733, 8, 15),
    ]
    for panel, name, rho, k10, k20 in frozen:
        verify(row(tables, "panel_scores", panel=panel, method=name),
               rho=rho, top10=k10, top20=k20)
    verify(row(tables, "panel_deltas", panel=1, left="C", right="P"),
           delta=0.030817897223375912, gene_low=0.00024473854058395633,
           gene_high=0.06700298677410295, validation_low=0.013485240056787097,
           validation_high=0.04665628632046337)
    verify(row(tables, "panel_deltas", panel=2, left="C", right="P"),
           delta=0.03460911899981767, gene_low=0.0024517345984976027,
           gene_high=0.07617567509930034, validation_low=0.010460457021337192,
           validation_high=0.05613227572791764, different_ranks=90)
    for left, right in (
        ("page_P", "partial"), ("page_C", "cell_eta"), ("page_D", "mean_rank")
    ):
        verify(row(tables, "panel_deltas", panel=2, left=left, right=right),
               delta=0, different_ranks=0, validation_low=0, validation_high=0)
    verify(row(tables, "panel_deltas", panel=1, left="page_C", right="cell_eta"),
           different_ranks=2, delta=0.0001763429191536936)
    verify(row(tables, "panel_input_gains", panel=1), model_minus_direct=-0.015207604675701814)
    verify(row(tables, "panel_input_gains", panel=2), model_minus_direct=-0.009937815346357182)
    verify(row(tables, "panel_resampling", panel=2, resampled="both"),
           positive=1884, low=-0.00835661964188823, high=0.10375847802495934)
    return checks


def display(tables):
    print("T02  Collection day ordering")
    print("Method                Tau-b          Rho     Adjacent     Days 2-3")
    for r in tables["time_scores"]:
        print(f"{r['method']:<16} {r['tau']:11.8f} {r['rho']:12.8f}"
              f" {r['adjacent_mean']:12.8f} {r['last_adjacent']:12.8f}")
    print("\nC07 minus reference, paired 95% experiment intervals")
    for name in ("C00", "HVG_PC1", "legacy_stage_sm"):
        r = row(tables, "time_deltas", left="C07", right=name)
        print(f"{name:<16} {r['delta']:+.10f}  [{r['low']:+.8f}, {r['high']:+.8f}]")
    last = row(tables, "time_revision", earlier=2, later=3)
    net = sum(x["net_pair_points"] for x in tables["time_revision"])
    print(f"Days 2-3 contributed {last['net_pair_points']:.1f} of {net:.1f} net pair points.")

    for panel in (1, 2):
        print(f"\nT12  Anonymous panel {panel}, 96 genes")
        print("Method                   Rho     Top 10    Top 20")
        for method in ("P", "C", "D", "partial", "cell_eta", "mean_rank",
                       "page_P", "page_C", "page_D"):
            r = row(tables, "panel_scores", panel=panel, method=method)
            print(f"{method:<16} {r['rho']:12.8f} {r['top10']:10g} {r['top20']:9g}")
        r = row(tables, "panel_deltas", panel=panel, left="C", right="P")
        print(f"C minus P {r['delta']:+.8f}, gene interval"
              f" [{r['gene_low']:+.8f}, {r['gene_high']:+.8f}], validation interval"
              f" [{r['validation_low']:+.8f}, {r['validation_high']:+.8f}]")
        gain = row(tables, "panel_input_gains", panel=panel)
        print(f"Direct page gain {gain['direct_gain']:+.8f},"
              f" model gain minus direct gain {gain['model_minus_direct']:+.8f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="compare computed results to frozen study checks")
    parser.add_argument("--output-dir", type=Path, metavar="DIR",
                        help="export all result tables as new CSV files in DIR")
    args = parser.parse_args()
    tables = {**time_order.score(), **gene_panels.score()}
    display(tables)
    if args.check:
        print(f"\nPassed {check(tables)} reference checks.")
    if args.output_dir:
        export(tables, args.output_dir)
        print(f"Wrote {len(tables)} CSV tables.")


if __name__ == "__main__":
    main()

