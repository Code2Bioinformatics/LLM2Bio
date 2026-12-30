"""Render the separate, exploratory T14 marker check."""

import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from PIL import Image

from figures import (BLUE, GAIN, INK, LOSS, MUTED, NAMES, OTHER, PALE, STYLE,
                     box, label, line, note, panel, signed)
from markers import STRATA, base, classify, read_markers, tables

WIDTH_MM = 183
HEIGHT_MM = 218


def header(ax, x, y, text, colour=MUTED, align="center"):
    label(ax, x, y, text, 6.4, colour, True, align)


def bounds(ax, results):
    panel(ax, 5, 23, "a", "How many of the 192 spots can each rule get right?")
    rules = [r for r in results["marker_rules"] if r["group"] == "All"]
    limit = results["marker_limits"][0]
    readings = {r["arm"]: r for r in results["marker_readings"]
                if r["group"] == "All" and r["stratum"] == "all"}
    header(ax, 5, 30, "Rule or reader", align="left")
    header(ax, 134, 30, "Correct / 192")
    header(ax, 164, 30, "Interpretation")

    def x(n):
        return 46 + 72 * n / 192

    box(ax, 5, 46, 173, 20.5, PALE)
    for value in (0, 48, 96, 144, 192):
        label(ax, x(value), 30, value, 6, MUTED)
        line(ax, x(value), 33, x(value), 81)
    for y, row, name in zip((36, 42), rules, ("Table maximum", "Grid maximum"), strict=True):
        label(ax, 5.7, y, name, 6.7, INK, True, "left")
        box(ax, x(0), y - 1.15, x(row["correct"]) - x(0), 2.3, BLUE)
        label(ax, 134, y, row["correct"], 7.1, BLUE, True)
        label(ax, 164, y, f"F1   {row['macro_f1']:.4f}")
    for k, (name, field) in enumerate((("Table or grid, ties allowed", "either"),
                                      ("Any weighted average", "blend"),
                                      ("Also allow L2 for L2/3", "blend_l23"))):
        y = 49.5 + 6.7 * k
        label(ax, 5.7, y, name, 6.6, INK, False, "left")
        line(ax, x(0), y, x(limit[field]), color=MUTED, lw=.9)
        ax.scatter(x(limit[field]), y, marker="D", s=14, facecolor="white", edgecolor=INK, lw=.75)
        label(ax, 134, y, limit[field], 7, INK, True)
        label(ax, 164, y, "Hindsight limit", 6.4, MUTED)
    for y, a, title, colour in [(71, "B", "B    Grid image", GAIN), (78, "D", "D    Grid digits", OTHER)]:
        label(ax, 5.7, y, title, 6.7, colour, True, "left")
        calls = [readings[a][f"pass_{i}"] for i in base.PASSES]
        for j, v in enumerate(calls):
            ax.scatter(x(v), y + (j-1)*1.75, marker="os^"[j], s=11, color=colour, lw=.5)
        label(ax, 134, y, " / ".join(map(str, calls)), 6.6, colour, True)
        label(ax, 164, y, "Passes 1, 2, 3", 6.4, MUTED)
    note(ax, 85.5, "Fixed rules take the first eligible maximum. F1 averages section macro F1. Shaded rows use the reference to resolve ties and choose the best source or weight.")
    note(ax, 90, "One weight per spot mixes table and grid scores across all modules. The last bound also maps L2 to L2/3 in donor 2. Only these rules are bounded.")


def changes(ax, results):
    line(ax, 5, 94.5, 178)
    panel(ax, 5, 100, "b", "What changed with the aligned map (I) versus the table (A)?")
    rows = {(r["group"], r["stratum"]): r for r in results["marker_changes"] if r["contrast"] == "I-A"}
    for x, name in [(5, "Reference at maximum"), (40, "Spots"), (57, "A correct"), (78, "I correct"),
                    (106, "Lost"), (137, "Gained"), (170, "Net")]:
        header(ax, x, 107, name, LOSS if x == 106 else GAIN if x == 137 else MUTED,
               "left" if x == 5 else "center")
    box(ax, 5, 131.5, 173, 6.9, "#e1f3f0")
    line(ax, 114, 110, 114, 138)
    for i, (key, name) in enumerate(zip(STRATA, ("Both", "Table only", "Grid only", "Neither"), strict=True)):
        y = 114 + 7 * i
        r = rows["All", key]
        label(ax, 5.7, y, name, 6.8, INK, i == 3, "left")
        label(ax, 40, y, r["spots"], 6.9, INK, True)
        for x, k in [(57, "before_correct"), (78, "after_correct")]:
            label(ax, x, y, f"{r[k]} / {r['judgments']}", 6.5)
        lost, gained = r["introduced"], r["corrected"]
        box(ax, 114 - lost * 1.25, y - 1.4, lost * 1.25, 2.8, LOSS)
        box(ax, 114, y - 1.4, gained * 1.25, 2.8, GAIN)
        label(ax, 112.6 - lost * 1.25, y, lost, 6.4, LOSS, True, "right")
        label(ax, 115.4 + gained * 1.25, y, gained, 6.4, GAIN, True, "left")
        label(ax, 170, y, signed(r["net_correct"], 0), 7, INK, True)
    note(ax, 143, "The four groups count ties and use the reference label after scoring. Only B and D received the specific grids. I received the full section map.")
    note(ax, 147.5, "I corrected 34/75 table errors (45.3%) in the last group and 32/67 (47.8%) elsewhere. It lost 10/87 and 11/347 correct calls, respectively.")


def repeat_panel(ax, rows, results):
    line(ax, 5, 152, 178)
    panel(ax, 5, 158, "c", "All 54 spots where both marker rules missed the correct layer, even allowing ties")
    for x, title, col in [(142, "Correct", BLUE), (162, "Wrong", "#dce5eb")]:
        box(ax, x, 156.7, 2.6, 2.6, col)
        label(ax, x + 3.9, 158, title, 6.4, INK, align="left")
    summary = {r["arm"]: r for r in results["marker_readings"]
               if r["group"] == "All" and r["stratum"] == "neither"}
    for x, title in [(5, "Input"), (142, "Correct"), (158, "3 correct"), (173, "0 correct")]:
        header(ax, x, 165, title, align="left" if x == 5 else "center")
    for i, a in enumerate(base.ARMS):
        y, r = 171 + i * 6.5, summary[a]
        label(ax, 5, y, a, 6.5, INK, True, "left")
        label(ax, 9.5, y, NAMES[i], 6.4, INK, False, "left")
        label(ax, 142, y, f"{r['correct']} / {r['judgments']}", 6.4, INK, True)
        label(ax, 158, y, r["hits_3"])
        label(ax, 173, y, r["hits_0"])
    x, w = 29, 1.8
    for s in base.SECTIONS:
        part = sorted((r for r in rows if r["section"] == s and r["stratum"] == "neither"),
                      key=lambda r: r["spot"])
        header(ax, x + w * len(part) / 2, 165, s)
        for r in part:
            for i, a in enumerate(base.ARMS):
                for j in base.PASSES:
                    hit = r[a + str(j)] == r["reference"]
                    box(ax, x, 168.35 + i * 6.5 + (j - 1) * w, w - .2, w - .2, BLUE if hit else "#dce5eb")
            x += w
        x += 1
    note(ax, 204, "Each column is one spot, ordered by spot code within section. Rows within each input show passes 1–3. The last two columns count spots out of 54.")
    note(ax, 208.5, "Net change with I versus A was +21/102 in donor 1 (R1–R4) and +3/60 in donor 2 (R5–R8). At 13 spots, I gave the same wrong label in all three passes.")
    note(ax, 213, "The three passes repeat the same spots. These post hoc results cannot establish how the model used the inputs or how well it would perform in other donors.")


def plot():
    rows = classify(base.read(), read_markers())
    results = tables(rows)
    fig = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, WIDTH_MM), ylim=(HEIGHT_MM, 0))
    ax.set_axis_off()
    header(ax, 5, 5, "T14    /    SPATIAL CONTEXT     •     MARKER CHECK", GAIN, "left")
    header(ax, 178, 5, "DLPFC     /     EXPLORATORY", align="right")
    label(ax, 5, 12, "At 54 spots, the correct layer ranked first in neither the table nor the grid",
          11.1, INK, True, "left")
    line(ax, 5, 17, 178)
    bounds(ax, results)
    changes(ax, results)
    repeat_panel(ax, rows, results)
    return fig


def render(folder, tiff=False):
    folder.mkdir(exist_ok=True, parents=True)
    with mpl.rc_context({**STYLE, "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
                         "font.size": 6.5, "pdf.fonttype": 42, "svg.fonttype": "none"}):
        fig = plot()
        fig.savefig(folder / "markers.pdf", metadata={"CreationDate": None})
        fig.savefig(folder / "markers.svg", metadata={"Date": None})
        fig.savefig(folder / "markers.png", dpi=600)
        if tiff:
            fig.savefig(folder / "markers.tiff", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
        plt.close(fig)
        with Image.open(folder / "markers.png") as im:
            im.thumbnail((1440, 1800), Image.Resampling.LANCZOS)
            im.convert("RGB").save(folder / "markers-preview.png", optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--tiff", action="store_true", help="Also write a 600 dpi LZW TIFF")
    args = parser.parse_args()
    render(args.out, args.tiff)
