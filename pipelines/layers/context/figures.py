"""Render five T14 plates in millimetres. See README.md for legends and source data."""

import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Rectangle

from analysis import ARMS, DATA, LAYERS, PAIRS, PASSES, SECTIONS, read, tables

WIDTH_MM = 183
INK, MUTED, LINE, PALE = "#122e45", "#435c6e", "#c8d6dd", "#eff4f7"
GAIN, LOSS, BLUE, OTHER = "#006c67", "#b3461b", "#18568c", "#615598"
NAMES = ("Table", "Aligned map", "Shuffled map", "Grid image", "Grid digits")
COLORS = (INK, GAIN, LOSS, BLUE, OTHER)
SCALE = ("#f1f5fb", "#dbeafa", "#b9dcf1", "#8cc9e4", "#55b4d4",
         "#2998bd", "#1779a4", "#125987", "#0f3f6c", "#082447")
STYLE = {
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
    "font.size": 6.5, "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
    "svg.hashsalt": "t14-context", "image.composite_image": False,
}


def label(a, x, y, value, size=6.5, color=INK, bold=False, align="center", **kw):
    return a.text(x, y, str(value), fontsize=size, color=color, ha=align, va="center",
                  weight="bold" if bold else "normal", **kw)


def line(a, x, y, end, bottom=None, color=LINE, lw=0.5):
    a.plot([x, end], [y, y if bottom is None else bottom], color=color, lw=lw, zorder=1)


def box(a, x, y, width, height, color, **kw):
    a.add_patch(Rectangle((x, y), width, height, facecolor=color, linewidth=0, **kw))


def panel(a, x, y, key, title):
    label(a, x, y, key, 8.5, bold=True, align="left")
    label(a, x + 5.4, y, title, 7.7, bold=True, align="left")


def page(height, number, topic, title):
    fig = plt.figure(figsize=(WIDTH_MM / 25.4, height / 25.4), facecolor="white")
    a = fig.add_axes((0, 0, 1, 1), xlim=(0, WIDTH_MM), ylim=(height, 0))
    a.set_axis_off()
    label(a, 5, 5, "T14    /    SPATIAL CONTEXT     •     " + topic.upper(), 6.2, GAIN, True, "left")
    label(a, 178, 5, f"DLPFC     /     {number:02} of 05", 6.2, MUTED, True, "right")
    label(a, 5, 12, title, 11.6, bold=True, align="left")
    line(a, 5, 17, 178)
    return fig, a


def note(a, y, text):
    label(a, 5, y, text, 6.1, MUTED, align="left")


def signed(v, decimals=4):
    return f"{v:+.{decimals}f}".replace("-", "−") if abs(v) > 1e-12 else f"{0:.{decimals}f}"


def pair_label(pair):
    return pair.replace("-", " − ")


def blend(color, fraction):
    return 1 - (1 - np.array(to_rgb(color))) * np.clip(fraction, 0, 1)


def cell(a, x, y, w, h, fraction, text, size=6.3, bold=False, positive=GAIN):
    color = positive if fraction >= 0 else LOSS
    strength = 0.055 + 0.945 * abs(fraction)
    fill = blend(color, strength) if fraction != 0 else np.array(to_rgb(PALE))
    box(a, x - w / 2, y - h / 2, w, h, fill)
    luminance = np.dot(((fill + .055) / 1.055) ** 2.4, [.2126, .7152, .0722])
    label(a, x, y, text, size, "white" if luminance < .18 else "#081623", bold)


def index(result, table):
    key = "arm" if table == "scores" else "contrast"
    return {(r[key], r["group"], r["reading"]): r for r in result[table]}


def overview(rows, result):
    fig, a = page(195, 1, "Five inputs", "Adding an aligned section map raised macro F1 from 0.7480 to 0.8276")
    panel(a, 5, 23, "a", "One of ten features added to the table")
    label(a, 131, 23, "M1    Low", 6.2, MUTED, align="right")
    for j, c in enumerate(SCALE):
        box(a, 133 + j * 3.2, 21.9, 3.2, 2.2, c)
    label(a, 167, 23, "High", 6.2, MUTED, align="left")
    for j, arm in enumerate("IJBD"):
        x, y, w = 8.5 + 44.1 * j, 33, 33.6
        label(a, x + w / 2, 29, f"{arm}    {NAMES[j + 1]}", 6.8, COLORS[j + 1], True)
        if arm == "D":
            for k, row in enumerate((DATA / "m1-d.txt").read_text().splitlines()):
                label(a, x + w / 2, y + (k + .5) * w / 16, row, 5.25, family="DejaVu Sans Mono")
        else:
            image = plt.imread(DATA / f"m1-{arm.lower()}.png")
            a.imshow(image, extent=(x, x + w, y + w, y), interpolation="none")
        a.add_patch(Rectangle((x, y), w, w, fc="none", ec=LINE, lw=.5))
    note(a, 71, "R1, module M1. White space and dots mark empty bins in B and D. All inputs included the table. A, I and J used identical text.")
    line(a, 5, 75.5, 178)
    panel(a, 5, 81, "b", "Macro F1 by input")
    for i, t in enumerate(("Pass 1", "Pass 2", "Pass 3", "Mean")):
        x = 56 + 18.5 * i
        a.scatter(x, 81, s=12, marker=("o", "s", "^", "D")[i], facecolor=INK if i == 3 else "white",
                  edgecolor=INK, lw=.65)
        label(a, x + 2.3, 81, t, 6.1, MUTED, align="left")
    scores = index(result, "scores")
    for x, t in [(5, "Input"), (125, "Mean F1"), (142, "Correct"), (158, "Accuracy"), (172, "Agreement")]:
        label(a, x, 88, t, 6.2, MUTED, True, "left" if x == 5 else "center")
    def xpos(v):
        return 41 + (v - .68) * 370
    for tick in (.68, .72, .76, .80, .84, .88):
        x = xpos(tick)
        line(a, x, 90, x, 125)
        label(a, x, 128, f"{tick:.2f}", 6, MUTED)
    for j, arm in enumerate(ARMS):
        y, c = 93.5 + 7 * j, COLORS[j]
        label(a, 5, y, arm, 7.2, c, True, "left")
        label(a, 11, y, NAMES[j], 6.8, INK, align="left")
        main = scores[arm, "All", "mean"]
        points = [xpos(scores[arm, "All", k]["macro_f1"]) for k in PASSES]
        line(a, min(points), y, max(points), color=c, lw=.85)
        for k, x in enumerate(points):
            a.scatter(x, y + (-1.55, 0, 1.55)[k], marker="os^"[k], s=11,
                      facecolor="white", edgecolor=c, lw=.75)
        a.scatter(xpos(main["macro_f1"]), y, marker="D", s=18, c=c, edgecolor="white", lw=.4, zorder=3)
        label(a, 125, y, f"{main['macro_f1']:.4f}", 7, c, True)
        label(a, 142, y, f"{main['correct']}/576")
        label(a, 158, y, f"{main['accuracy']:.2%}")
        label(a, 172, y, f"{main['agreement'] * 100 + 1e-10:.2f}%")
    note(a, 133.5, "Means give equal weight to eight sections and three readings. Agreement counts matching labels across the three pairs of readings per spot.")
    line(a, 5, 138, 178)
    panel(a, 5, 143.5, "c", "What changed in 576 paired judgments?")
    for x, t, c in [(12, "Input pair", MUTED), (37, "Δ macro F1", MUTED), (63, "Introduced errors", LOSS),
                    (109, "Corrected errors", GAIN), (151, "Net correct", MUTED), (172, "Sections up", MUTED)]:
        label(a, x, 150, t, 6.2, c, True)
    line(a, 81, 152.5, 81, 186.5, MUTED)
    pairs = index(result, "contrasts")
    for j, pair in enumerate(PAIRS):
        y = 155.5 + 5.65 * j
        r = pairs[pair, "All", "mean"]
        label(a, 12, y, pair_label(pair), bold=True)
        label(a, 37, y, signed(r["delta_f1"]), 6.8, GAIN if r["delta_f1"] > 0 else LOSS, True)
        for key, direction, c in [("introduced", -1, LOSS), ("corrected", 1, GAIN)]:
            v = r[key]
            width = v * .55
            box(a, 81 - (width if direction < 0 else 0), y - 1.38, width, 2.76, c)
            label(a, 81 + direction * (width + 3.1), y, v, 6.2, c, True)
        label(a, 151, y, signed(r["net_correct"], 0), bold=True)
        improved = sum(pairs[pair, s, "mean"]["delta_f1"] > 1e-12 for s in SECTIONS)
        label(a, 172, y, f"{improved}/8")
    note(a, 190, "Each pair compares the first input with the second. Counts match by spot and pass. The same 192 spots from two donors were read three times.")
    return fig


def robustness(rows, result):
    fig, a = page(211, 2, "Section sensitivity", "The aligned map raised macro F1 in seven sections and lowered it in R6")
    contrasts = index(result, "contrasts")
    panel(a, 5, 23, "a", "Difference in section macro F1")
    label(a, 122, 23, "First input lower", 6.1, LOSS, align="right")
    for j, v in enumerate(np.linspace(-1, 1, 18)):
        box(a, 124 + j * 1.55, 21.85, 1.55, 2.3, blend(GAIN if v >= 0 else LOSS, abs(v)))
    label(a, 154, 23, "First input higher", 6.1, GAIN, align="left")
    groups = [*SECTIONS, "D1", "D2", "All"]
    centers = [35.5 + i * 13.05 + (2 if i >= 4 else 0) + (3 if i >= 8 else 0) for i in range(11)]
    for x, label_text in ((5, "Pair"), (18.2, "Pass")):
        label(a, x, 34, label_text, 6.3, MUTED, True, "left")
    for n, (left, right) in enumerate([(0, 3), (4, 7), (8, 10)]):
        label(a, (centers[left] + centers[right]) / 2, 28.5,
              ("Donor 1    ·    28 spots per section", "Donor 2    ·    20 spots per section",
               "Section means")[n], 6.4, MUTED, True)
        line(a, centers[left] - 6.35, 31, centers[right] + 6.35)
    for x, group in zip(centers, groups):
        label(a, x, 34, group, 6.4, INK, True)
    for j, pair in enumerate(PAIRS):
        y0 = 39 + 22.25 * j
        label(a, 10.2, y0 + 7.8, pair_label(pair), 6.8, INK, True)
        for k, reading in enumerate((*PASSES, "mean")):
            y = y0 + 5.1 * k
            avg = reading == "mean"
            label(a, 23, y, "Mean" if avg else k + 1, 6.1, MUTED, avg)
            for x, group in zip(centers, groups):
                v = contrasts[pair, group, reading]["delta_f1"]
                cell(a, x, y, 12.67, 4.77, v / .39, signed(v, 3), 6.15, avg or group == "All")
        if j != 5:
            line(a, 5, y0 + 18.8, 178)
    note(a, 172.5, "Each cell compares the same spots in the same pass. Colour intensity scales with the absolute difference from 0 to 0.39. Means use unrounded scores.")
    panel(a, 5, 179, "b", "Omit one section at a time")
    label(a, 178, 179, "Eight estimates per pair    /    seven sections retained", 6.2, MUTED, align="right")
    for j, pair in enumerate(PAIRS):
        x, y = 6 + (j % 3) * 58.2, 186.5 + (j // 3) * 11.6
        values = [r["retained_delta"] for r in result["leave_one_out"] if r["contrast"] == pair]
        label(a, x, y, pair_label(pair), 6.5, INK, True, "left")
        label(a, x + 51, y, signed(min(values)) + " to " + signed(max(values)), 6.3, MUTED, align="right")
        line(a, x, y + 4, x + 51)
        line(a, x + 13, y + 2.5, x + 13, y + 5.5, MUTED)
        for v in values:
            a.scatter(x + 13 + 280 * v, y + 4, s=9, fc="white", ec=GAIN if v > 0 else LOSS, lw=.65, zorder=3)
    note(a, 207, "Ticks mark zero on a shared scale. Labels give observed minima and maxima. These ranges describe sensitivity in this sample of two donors.")
    return fig


def strata_figure(rows, result):
    fig, a = page(188, 3, "Exploratory breakdown", "L4 and L5 accounted for 29 of the 45 net additional correct calls")
    panel(a, 5, 23, "a", "Accuracy by reference group")
    panel(a, 109, 23, "b", "Aligned map versus table")
    names = (*LAYERS, "Interior", "Boundary")
    data = {(r["group"], r["contrast"]): r for r in result["breakdown"]}
    for x, name in [(5, "Reference"), (26, "Calls"), (119, "Introduced"), (147, "Corrected"), (172, "Net")]:
        label(a, x, 30, name, 6.3, MUTED, True, "left" if x == 5 else "center")
    for j, arm in enumerate(ARMS):
        label(a, 40 + j * 14.5, 30, arm, 6.8, COLORS[j], True)
    line(a, 129, 32, 129, 98, MUTED)
    for i, name in enumerate(names):
        y = 35.5 + i * 6.3 + (3 if i >= 8 else 0)
        r = data[name, "I-A"]
        n = r["judgments"]
        label(a, 5, y, name, 6.5, bold=True, align="left")
        label(a, 26, y, n, 6.3, MUTED)
        for j, arm in enumerate(ARMS):
            correct = r["before_correct"] if arm == "A" else data[name, arm + "-A"]["after_correct"]
            acc = correct / n
            cell(a, 40 + j * 14.5, y, 14.05, 5.85, acc, f"{acc:.1%}", 6.4, positive=BLUE)
        for key, direction, c in [("introduced", -1, LOSS), ("corrected", 1, GAIN)]:
            v = r[key]
            width = v * .63
            box(a, 129 - (width if direction < 0 else 0), y - 1.4, width, 2.8, c)
            label(a, 129 + direction * (width + 3.2), y, v, 6.3, c, True)
        label(a, 172, y, signed(r["net_correct"], 0), 6.6, INK, True)
    line(a, 5, 82.7, 178)
    note(a, 101.5, "Darker blue indicates higher accuracy (0–100%). Each spot contributes three calls. The last two rows regroup the same spots by boundary status.")
    note(a, 106, "A spot counts as a boundary if one or more of its six nearest neighbours has a different annotation. The reference label was withheld from the reader.")
    line(a, 5, 111, 178)
    panel(a, 5, 117, "c", "Net correct calls across all six comparisons")
    label(a, 178, 117, "Number of corrections minus new errors", 6.2, MUTED, align="right")
    for i, name in enumerate(names):
        x = 30 + 15.1 * i + (3 if i >= 8 else 0)
        label(a, x, 124, name, 6.25, MUTED, True)
    for j, pair in enumerate(PAIRS):
        y = 130.4 + j * 7
        label(a, 6, y, pair_label(pair), 6.7, INK, True, "left")
        for i, name in enumerate(names):
            x = 30 + 15.1 * i + (3 if i >= 8 else 0)
            v = data[name, pair]["net_correct"]
            cell(a, x, y, 14.6, 6.55, v / 60, signed(v, 0), 6.7, True)
    note(a, 173, "Teal indicates a gain for the first input and orange a loss. Shading uses a common scale of ±60 calls. Larger groups contribute more judgments.")
    note(a, 177.5, "L1, L2 and L3 were available in D1. D2 has a combined L2/3 annotation. WM denotes white matter. All groups include the same three readings per spot.")
    note(a, 182, "Table-only readings had 86 errors across L4 and L5, leaving more room for improvement. The layer and boundary summaries are descriptive.")
    return fig


def spatial(rows, result):
    fig, a = page(205, 4, "Exploratory spot analysis", "More correct readings at 37 spots, fewer at 13 and a tie at 142")
    panel(a, 5, 23, "a", "Aligned map versus table at each sampled spot")
    mask = plt.imread(DATA / "footprints.png")
    symbols = [(-1, "v", LOSS, "Fewer"), (0, "o", MUTED, "Same"), (1, "^", GAIN, "More")]
    for j, (_, marker, color, name) in enumerate(symbols[::-1]):
        x = 124 + j * 19
        a.scatter(x, 23, s=14, marker=marker, fc="white" if marker == "o" else color, ec=color, lw=.7)
        label(a, x + 2.5, 23, name, 6.4, color, True, "left")
    for i, section in enumerate(SECTIONS):
        col, row = i % 4, i // 4
        x, y, size = 6 + 43.8 * col, 34 + 51.8 * row, 39.5
        samples = [r for r in rows if r["section"] == section]
        field = mask[row * 320:(row + 1) * 320, col * 320:(col + 1) * 320]
        rgb = 1 - field[:, :, None] * (1 - np.array(to_rgb("#e3edf2")))
        a.imshow(rgb, extent=(x, x + size, y + size, y), interpolation="none")
        a.add_patch(Rectangle((x, y), size, size, fc="none", ec=LINE, lw=.5))
        label(a, x, y - 3.5, section, 7.3, INK, True, "left")
        label(a, x + size, y - 3.5, f"D{row + 1}   /   {len(samples)} spots", 6, MUTED, align="right")
        change = [sum((r[f"I{k}"] == r["reference"]) - (r[f"A{k}"] == r["reference"])
                      for k in PASSES) for r in samples]
        counts = {}
        for direction, marker, color, _ in symbols:
            sub = [r for r, d in zip(samples, change) if np.sign(d) == direction]
            counts[direction] = len(sub)
            xx = [x + int(r["x_pct"]) * size / 100 for r in sub]
            yy = [y + int(r["y_pct"]) * size / 100 for r in sub]
            a.scatter(xx, yy, marker=marker, s=19 if direction else 7,
                      ec="white" if direction else MUTED, lw=.5, fc=color if direction else "white",
                      zorder=4 if direction else 3)
        for j, (d, _, color, name) in enumerate(symbols[::-1]):
            label(a, x + 5.5 + 14 * j, y + size + 3.1, f"{counts[d]} {name.lower()}", 6.2, color, True)
    note(a, 134, "Locations are rounded to 1% of each section’s normalized width and height. The pale silhouettes show tissue coverage. Nearby symbols can overlap.")
    line(a, 5, 138.5, 178)
    panel(a, 5, 144, "b", "Change in the number of correct readings per spot")
    label(a, 178, 144, "192 distinct spots per row", 6.2, MUTED, align="right")
    contrasts = index(result, "contrasts")
    for i in range(-3, 4):
        label(a, 70 + 14 * i, 151, signed(i, 0), 6.5, MUTED, True)
    for x, name in ((134, "Fewer"), (153, "Same"), (172, "More")):
        label(a, x, 151, name, 6.5, MUTED, True)
    for j, pair in enumerate(PAIRS):
        y = 157 + 6.55 * j
        label(a, 6, y, pair_label(pair), 6.6, INK, True, "left")
        r = contrasts[pair, "All", "mean"]
        hist = [r[f"change_{n}"] for n in range(-3, 4)]
        for d, v in enumerate(hist, -3):
            c = blend(LOSS if d < 0 else GAIN, v / 32) if d else PALE
            box(a, 70 + 14 * d - 6.8, y - 3, 13.6, 6, c)
            label(a, 70 + 14 * d, y, v, 6.6, INK, True)
        for x, v, c in [(134, sum(hist[:3]), LOSS), (153, hist[3], MUTED), (172, sum(hist[4:]), GAIN)]:
            label(a, x, y, v, 7, c, True)
    note(a, 197, "Columns −3 to +3 show spot counts. A change of +3 means three correct readings with the first input and none with the second.")
    note(a, 201, "Each spot is counted once. A tie can include different incorrect labels or errors on different passes. Positions are schematic and have no physical scale.")
    return fig


def confusion(rows, result):
    fig, a = page(193, 5, "Exploratory error analysis", "With the aligned map, 21 of 96 L5 calls were misclassified as L6")
    panel(a, 5, 23, "a", "Reference layers in rows, predicted layers in columns")
    label(a, 178, 23, "576 judgments per input", 6.3, MUTED, align="right")
    matrices = {arm: np.array([[r[k] for k in LAYERS] for r in result["confusion"] if r["arm"] == arm])
                for arm in ARMS}
    for idx, arm in enumerate([*ARMS, "I-A"]):
        x, y = 15.5 + 58.6 * (idx % 3), 40 + 55 * (idx // 3)
        diff = arm == "I-A"
        matrix = matrices["I"] - matrices["A"] if diff else matrices[arm]
        title = "I − A    Change in counts" if diff else arm + "    " + NAMES[idx]
        label(a, x - 10.1, y - 10, title, 7, INK if diff else COLORS[idx], True, "left")
        for i, group in enumerate(LAYERS):
            label(a, x + 6 * i, y - 5, group, 5.5, MUTED, True)
            label(a, x - 4.2, y + 5.15 * i, group, 5.6, MUTED, True, "right")
            for j, count in enumerate(matrix[i]):
                xx, yy = x + 6 * j, y + 5.15 * i
                if (i == 3 and j < 3) or (i < 3 and j == 3):
                    label(a, xx, yy, "–", 6, MUTED)
                elif diff:
                    value = count if i == j else -count
                    cell(a, xx, yy, 5.78, 4.9, value / 19, signed(count, 0), 5.8, i == j)
                else:
                    cell(a, xx, yy, 5.78, 4.9, count / matrix[i].sum(), count, 6, i == j, positive=BLUE)
    note(a, 139.5, "Numbers are counts. Blue shows each cell’s share of its row (0–100%). The first four rows each contain 48 calls and the remaining rows 96 each.")
    note(a, 144, "Dashes mark unavailable combinations. In I − A, teal indicates more correct or fewer incorrect calls. Orange indicates the reverse. Zero is neutral.")
    line(a, 5, 148, 178)
    panel(a, 5, 153.5, "b", "Sensitivity to pairing the three readings")
    label(a, 178, 153.5, "All six one-to-one matchings per comparison", 6.2, MUTED, align="right")
    for i, name in enumerate(["Corrected", "Introduced", "Net correct"]):
        label(a, 5, 166.5 + 6 * i, name, 6.4, [GAIN, LOSS, INK][i], True, "left")
    for j, pair in enumerate(PAIRS):
        x = 38 + 25.7 * j
        vals = [r for r in result["pairings"] if r["contrast"] == pair]
        label(a, x, 160.5, pair_label(pair), 6.6, INK, True)
        for i, key in enumerate(("corrected", "introduced")):
            counts = [r[key] for r in vals]
            label(a, x, 166.5 + i * 6, f"{counts[0]}  ({min(counts)}–{max(counts)})", 6.3)
        label(a, x, 178.5, signed(vals[0]["net_correct"], 0), 6.5, INK, True)
    note(a, 185, "Values give the planned pass pairing, with the full range under alternative pairings in parentheses. A single order is applied to all 192 spots.")
    note(a, 189, "Net changes are invariant to the pairing. These are descriptive checks of the same readings. No new responses were collected.")
    return fig


PLATES = {"01-inputs": overview, "02-sections": robustness, "03-layers": strata_figure,
          "04-spots": spatial, "05-errors": confusion}


def render(folder, previews=None, tiff=False):
    from matplotlib.backends.backend_pdf import PdfPages
    rows = read()
    result = tables(rows)
    folder.mkdir(exist_ok=True, parents=True)
    if previews:
        previews.mkdir(exist_ok=True, parents=True)
    with mpl.rc_context(STYLE), PdfPages(
        folder / "T14-context.pdf", metadata={"CreationDate": None, "Title": "T14 | Spatial context"}
    ) as book:
        for stem, plot in PLATES.items():
            f = plot(rows, result)
            book.savefig(f)
            f.savefig(folder / (stem + ".svg"), metadata={"Date": None})
            f.savefig(folder / (stem + ".pdf"), metadata={"CreationDate": None})
            f.savefig(folder / (stem + ".png"), dpi=600)
            if tiff:
                f.savefig(folder / (stem + ".tiff"), dpi=600, pil_kwargs={"compression": "tiff_lzw"})
            if previews:
                from PIL import Image
                with Image.open(folder / (stem + ".png")) as im:
                    im.thumbnail((1440, 1800), Image.Resampling.LANCZOS)
                    im.convert("RGB").save(previews / (stem + ".png"), optimize=True)
            plt.close(f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--previews", type=Path, help="Also make lightweight PNGs for the web")
    parser.add_argument("--tiff", action="store_true", help="Also export 600 dpi LZW TIFFs")
    args = parser.parse_args()
    render(args.out, args.previews, args.tiff)
