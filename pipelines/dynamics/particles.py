"""Replay the LLM-controlled tissue movie. The five measured sections are independent."""
from pathlib import Path
import base64
import json

import numpy as np


HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1] / "docs" / "assets" / "particles.js"
DAYS = (2, 5, 10, 15, 20)
COUNTS = (7668, 8106, 9436, 9663, 11316)
CENTERS = np.array([(x, y) for y in (170, 400, 630) for x in (180, 350, 650, 820)])
SCALES = np.array([100, 135])


def read_fields(directory=HERE / "fields"):
    """Read the direct answer rows. There is no temporal interpolation."""
    fields = []
    for a, b in zip(DAYS, DAYS[1:]):
        rows = np.loadtxt(directory / f"d{a}_{b}.csv", delimiter=",", dtype=int)
        assert rows.shape == (10 * (b - a) + 1, 26)
        assert np.array_equal(rows[:, 0], np.arange(a * 10, b * 10 + 1))
        assert np.all(rows[0, 1:] == 0) and rows[-1, 1] == 1000
        assert np.all(np.diff(rows[:, 1]) > 0)
        fields.append(rows)
    return fields


def spatial_basis(xy):
    """Weights for rendering the spatial controls at each displayed location."""
    delta = (xy[:, None, :] - CENTERS) / SCALES
    w = np.exp(-0.5 * (delta**2).sum(2))
    return w / w.sum(1, keepdims=True)


class Player:
    """Deterministic renderer of archived responses, indexed in tenths of a day."""

    def __init__(self, asset=ASSET):
        self.data = json.loads(asset.read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";"))
        self.fields = read_fields()
        self.xy, self.group, self.signal, self.basis = [], [], [], []
        for n, packed in zip(COUNTS, self.data["samples"], strict=True):
            display = np.frombuffer(base64.b64decode(packed), dtype="u1").reshape(n, 9)
            xy = (display[:, :2].astype(float) + display[:, 2:4] * 256.) / 10
            self.xy.append(xy)
            self.group.append(display[:, 4])
            self.signal.append(display[:, 5:])
            self.basis.append(spatial_basis(xy))
        assert self.data["fields"] == [r.tolist() for r in self.fields]
        assert tuple(self.data["days"]) == DAYS

    def frame(self, tick):
        if not isinstance(tick, (int, np.integer)) or not 20 <= tick <= 200:
            raise ValueError("Expected an integer frame index from 20 through 200.")
        j = next(i for i, end in enumerate(DAYS[1:]) if tick <= 10 * end)
        table = self.fields[j]
        row = table[tick - 10 * DAYS[j]]
        q = row[1] / 1000
        offsets = row[2:].reshape(12, 2) / 10
        last = table[-1, 2:].reshape(12, 2) / 10
        for i, shift, opacity in ((j, offsets, 1 - q), (j + 1, offsets - last, q)):
            if opacity > 0:
                yield i, self.xy[i] + self.basis[i] @ shift, opacity


def audit():
    player = Player()
    measured, middle = 0, 0
    moving = np.zeros(sum(COUNTS), dtype=bool)
    max_step = 0
    previous = {}
    for t in range(20, 201):
        frame = list(player.frame(t))
        if t / 10 in DAYS:
            assert len(frame) == 1
            i, p, a = frame[0]
            assert np.array_equal(p, player.xy[i]) and a == 1
            measured += 1
        else:
            assert len(frame) == 2
            middle += 1
        for i, p, alpha in frame:
            assert np.isfinite(p).all() and 0 < alpha <= 1
            if i in previous:
                d = np.linalg.norm(p - previous[i], axis=1)
                max_step = max(max_step, d.max())
                moving[sum(COUNTS[:i]):sum(COUNTS[:i+1])] |= d > 1e-6
            previous[i] = p
    print(f"{measured} measured frames, {middle} reconstructed frames, "
          f"{moving.sum():,} points with motion. Maximum step {max_step:.3f} plot units.")
    assert moving.all() and measured == 5 and middle == 176


if __name__ == "__main__":
    audit()
