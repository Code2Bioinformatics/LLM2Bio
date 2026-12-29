"""Draw whole sections with a continuous parent for every additional point.

The reader supplies every regional displacement, progress row and both detailed
windows. Elsewhere, proximity is a drawing convention, not a lineage estimate.
"""
from __future__ import annotations

import argparse
import json

import numpy as np
from scipy.spatial import cKDTree

if __package__:
    from . import particles, paths
else:
    import particles
    import paths

ASSET = particles.ASSET.with_name("whole-data.js")
TICKS = paths.TICKS


def localized():
    """Project the two independently read moving windows into section coordinates."""
    return [(paths.records(key), paths.tree(key)) for key in paths.REGIONS]


def nearest_slots(advected, targets, free, pending):
    """Reserve one close continuation per source, then one additional branch.

    A nearest-neighbor index only reduces the number of distances to inspect.
    Final comparisons use distance, then the earlier and later integer indices.
    """
    old, later = np.flatnonzero(free), np.flatnonzero(pending)
    primary = np.full(len(free), -1, int)
    child = np.full(len(free), -1, int)
    if not len(later):
        return primary, child
    if len(later) > 2*len(old):
        raise ValueError("At most one continuation and one branch per source")
    pending = pending.copy()
    tree = cKDTree(advected[old])
    # Request a rank array to preserve the neighbor axis for a single source.
    dist, idx = tree.query(targets[later], k=np.arange(1, min(48, len(old))+1))
    src = old[idx.ravel()]
    dst = np.repeat(later, idx.shape[1])
    order = np.lexsort((dst, src, dist.ravel()))
    for i, j in zip(src[order], dst[order]):
        if primary[i] < 0 and pending[j]:
            primary[i] = j
            pending[j] = False
    # Work from constrained neighborhoods first. A new point must start on a
    # continuing track, and no track accepts more than one branch per interval.
    available = primary >= 0
    for row in np.argsort(-dist[:, 0], kind="stable"):
        j = later[row]
        if not pending[j]:
            continue
        eligible = old[idx[row]]
        eligible = eligible[available[eligible]]
        if not len(eligible):
            eligible = np.flatnonzero(available)
        if not len(eligible):
            raise ValueError("No remaining parent slot")
        dsq = np.sum((advected[eligible] - targets[j])**2, axis=1)
        i = eligible[np.lexsort((eligible, dsq))[0]]
        child[i] = j
        available[i] = pending[j] = False
    return primary, child


def layout(player, windows, j):
    """One row per source. Entries: continuation, child, event tick and color tick."""
    x, y = player.xy[j:j+2]
    field = player.fields[j]
    final = x + player.basis[j] @ (field[-1, 2:].reshape(12, 2) / 10)
    free, pending = np.ones(len(x), bool), np.ones(len(y), bool)
    overrides = []
    for _, movie in windows:
        for e in movie[j]:
            if e["u"]:
                assert free[e["u"][5]]
                free[e["u"][5]] = False
            if e["v"]:
                assert pending[e["v"][5]]
                pending[e["v"][5]] = False
            overrides.append(e)
    primary, child = nearest_slots(final, y, free, pending)
    a, b = TICKS[j:j+2]
    ids = np.arange(len(x))
    # Spread individual changes over the supplied progress curve. Limit the
    # travel required per step by starting longer branches earlier.
    def when(q):
        return a + np.searchsorted(field[:, 1], q)
    phase = ((ids*317 + 109*j) % 997) / 997
    switch = when(150 + phase*700)
    event = np.where(primary < 0, when(180 + phase*680), 0)
    fork = child >= 0
    length = np.linalg.norm(y[child[fork]]-y[primary[fork]], axis=1)
    event[fork] = np.clip(when(65 + 595*phase[fork]/(1+length/36)), a+3, b-6)
    for e in overrides:
        if e["u"]:
            i = e["u"][5]
            primary[i] = e["v"][5] if e["v"] else -1
            if not e["v"]:
                event[i] = e["span"][1]
            elif child[i] < 0:
                event[i] = 0
        else:
            i = e["parent"]["u"][5]
            child[i], event[i] = e["v"][5], e["span"][0]
    assert np.all(primary[child >= 0] >= 0)
    assert np.array_equal(np.sort(np.r_[primary[primary >= 0], child[child >= 0]]), np.arange(len(y)))
    return np.column_stack((primary, child, event, switch))


def save():
    p, windows = particles.Player(), localized()
    rows = [layout(p, windows, j).tolist() for j in range(4)]
    ASSET.write_text("window.L2B_WHOLE = " + json.dumps(rows, separators=(",", ":")) + ";\n",
                     encoding="ascii")


class Renderer:
    """Replay one parent graph at the recorded tenths of a day."""

    def __init__(self, player=None):
        self.p = player or particles.Player()
        self.windows = localized()
        source = ASSET.read_text("ascii").split("=", 1)[1].strip().rstrip(";")
        self.tables = [np.asarray(rows, dtype=int) for rows in json.loads(source)]
        self.residual = []
        for j, table in enumerate(self.tables):
            final = self.p.fields[j][-1, 2:].reshape(12, 2)/10
            moved = self.p.xy[j] + self.p.basis[j] @ final
            error = self.p.xy[j+1][table[:, 0]] - moved
            error[table[:, 0] < 0] = 0.
            self.residual.append(error)

    def geometry(self, j, tick):
        """Return arrays for sources followed by branch slots. Size 0 is hidden."""
        a, b = TICKS[j:j+2]
        if not a <= tick <= b or not isinstance(tick, (int, np.integer)):
            raise ValueError("Expected an integer tick in the interval")
        p = self.p
        track, child, event, switch = self.tables[j].T
        row = p.fields[j][tick-a]
        q = row[1]/1000
        n = len(track)
        xy = np.zeros((2*n, 2))
        sizes = np.zeros(2*n)
        groups = np.zeros(2*n, dtype=np.uint8)
        xy[:n] = p.xy[j] + p.basis[j] @ (row[2:].reshape(12, 2)/10) + self.residual[j]*q
        sizes[:n] = np.where(track < 0, np.clip((event-tick)/4, 0., 1.), 1.)
        groups[:n] = np.where((track >= 0) & (tick >= switch), p.group[j+1][track], p.group[j])
        fork = np.flatnonzero((child >= 0) & (event <= tick))
        r = (tick-event[fork]) / (b-event[fork])
        # The offset is zero at the split, even while the parent keeps moving.
        xy[n+fork] = xy[fork] + r[:, None] * (p.xy[j+1][child[fork]] - p.xy[j+1][track[fork]])
        sizes[n+fork] = np.minimum(1., (tick-event[fork])/5)
        groups[n+fork] = p.group[j+1][child[fork]]
        # Preserve precise local curves for the two reader-authored windows.
        fraction = (tick-a)/(b-a)
        for data, movie in self.windows:
            center = (1-fraction)*np.array(data["centers"][j])+fraction*np.array(data["centers"][j+1])
            scale = data["width"]/1000
            for e in movie[j]:
                i = e["u"][5] if e["u"] else n+e["parent"]["u"][5]
                pos = paths.locate(e, tick)
                if pos is None:
                    sizes[i] = 0
                    continue
                xy[i] = center + (np.array(pos[:2])-500)*scale
                sizes[i] = pos[2]
        # Return the original unrounded-to-window display coordinates at anchors.
        if tick == a:
            xy[:n] = p.xy[j]
        if tick == b:
            mask = track >= 0
            xy[:n][mask] = p.xy[j+1][track[mask]]
            xy[n+fork] = p.xy[j+1][child[fork]]
        return xy, groups, sizes

    def frame(self, tick):
        if not isinstance(tick, (int, np.integer)) or not TICKS[0] <= tick <= TICKS[-1]:
            raise ValueError("Expected an integer frame index from 20 through 200")
        if tick in TICKS:
            j = TICKS.index(tick)
            return self.p.xy[j], self.p.group[j], np.ones(len(self.p.xy[j]))
        j = next(i for i, end in enumerate(TICKS[1:]) if tick < end)
        xy, group, size = self.geometry(j, tick)
        active = size > 0
        return xy[active], group[active], np.sqrt(size[active])


def audit():
    renderer = Renderer()
    for j, rows in enumerate(renderer.tables):
        p, c, t, _ = rows.T
        a, b = TICKS[j:j+2]
        idx = np.flatnonzero(c >= 0)
        assert np.all(p[idx] >= 0) and np.all((a < t[idx]) & (t[idx] < b))
        expected = np.arange(len(renderer.p.xy[j+1]))
        np.testing.assert_array_equal(np.sort(np.r_[p[p >= 0], c[idx]]), expected)
        print(f"Days {a//10}-{b//10}: {sum(p>=0)} continuations, {len(idx)} branches, {sum(p<0)} exits")
        for tick in range(a, b+1):
            xy, _, size = renderer.geometry(j, tick)
            assert np.isfinite(xy).all() and np.all((size >= 0) & (size <= 1))
            starting = idx[t[idx] == tick]
            np.testing.assert_array_equal(xy[starting], xy[len(p)+starting])
            assert np.all(size[starting] == 1)
            np.testing.assert_array_equal(size[len(p):] > 0, (c >= 0) & (t < tick))
    print("All branch origins coincide with their moving parents.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="Regenerate the browser data")
    if parser.parse_args().build:
        save()
    audit()
