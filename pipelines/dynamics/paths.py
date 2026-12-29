"""Coordinates for the illustrative single-cell paths. No matching is performed here."""
import csv
import json
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "paths"
BUNDLE = HERE.parents[1] / "docs/assets/paths-data.js"
BRANCHES = BUNDLE.with_name("branches.js")
TICKS = [20, 50, 100, 150, 200]
REGIONS = ("wall", "rim")


def records(region):
    src = SOURCE / region
    dots = json.loads((src / "dots.json").read_text("utf8"))
    layers = [dots["points"][str(t // 10)] for t in TICKS]
    assert all([pt[0] for pt in layer] == list(range(1, len(layer)+1)) for layer in layers)
    data = []
    for j, (a, b) in enumerate(zip(TICKS, TICKS[1:])):
        with (src / f"path{a//10}.csv").open(newline="", encoding="utf8") as f:
            rows = [list(map(int, row)) for row in csv.reader(f)]
        for c in (0, 1):
            ids = [r[c] for r in rows if r[c]]
            assert sorted(ids) == list(range(1, len(layers[j+c])+1))
        for start, end, tick, x, y, bow in rows:
            assert start or end
            assert a < tick < b and 0 <= x <= 1000 and 0 <= y <= 1000
            assert abs(bow) <= 45 and not (start and end and bow)
        data.append(rows)
    return {**dots, "paths": data}


def intervals(data):
    """Follow shared endpoint indices to give each drawn path a stable identifier."""
    links = {}
    new_id = 0
    result = []
    for j, (a, b) in enumerate(zip(TICKS, TICKS[1:])):
        left = data["points"][str(a // 10)]
        right = data["points"][str(b // 10)]
        pieces, following = [], {}
        for start, end, via, x, y, bow in data["paths"][j]:
            if start and start in links:
                track = links[start]
            else:
                new_id += 1
                track = new_id
            if end:
                following[end] = track
            u = left[start - 1] if start else None
            v = right[end - 1] if end else None
            span = (a if start else via, b if end else via)
            pieces.append(dict(track=track, u=u, v=v, via=(via, x, y), bow=bow, span=span))
        links = following
        result.append(pieces)
    return result


def branch_rows(region):
    """The second set of model answers, in interval order."""
    tables = []
    for a in TICKS[:-1]:
        with (SOURCE / region / f"branch{a//10}.csv").open(newline="", encoding="ascii") as f:
            tables.append([list(map(int, row)) for row in csv.reader(f)])
    return tables


def tree(region):
    """Attach each new track to one moving parent using the archived decisions."""
    result = intervals(records(region))
    for i, (pieces, rows) in enumerate(zip(result, branch_rows(region), strict=True)):
        a, b = TICKS[i:i+2]
        linked = {e["u"][0]: e for e in pieces if e["u"] and e["v"]}
        extra = {e["v"][0]: e for e in pieces if not e["u"]}
        if sorted(row[0] for row in rows) != sorted(extra):
            raise ValueError(f"{region} at {a}: expected one record per new track")
        for child, origin, when, bow in rows:
            if origin not in linked or not a < when < b:
                raise ValueError(f"{region} at {a}: invalid parent or time for {child}")
            parent = linked.pop(origin)
            start = locate(parent, when)
            extra[child].update(parent=parent, via=(when, *start[:2]), span=(when, b), bow=bow)
    return result


def through(k, m, l, f, r):
    """Piecewise cubic through the LLM's timed landmark, without coordinate overshoot."""
    left, right = (m - k) / f, (l - m) / (1 - f)
    tangent = 2*left*right/(left+right) if left*right > 0 else 0.
    if r <= f:
        t = r/f
        return k + (m-k)*t + t*t*(t-1)*f*(tangent-left)
    t = (r-f)/(1-f)
    return m + (l-m)*t + t*(t-1)**2*(1-f)*(tangent-right)


def locate(piece, t):
    """Return a position in the local plot and a size factor for an event glyph."""
    u, v = piece["u"], piece["v"]
    mid, x, y = piece["via"]
    a, b = piece["span"]
    if t < a or t > b:
        return None
    r = (t-a)/(b-a)
    if u and v:
        f = (mid-a)/(b-a)
        return through(u[1],x,v[1],f,r), through(u[2],y,v[2],f,r), 1.
    if "parent" in piece:
        # Use the live parent position. The normal is fixed at the split so a
        # branch does not flip if its parent later passes its destination.
        px, py, _ = locate(piece["parent"], t)
        dx, dy = v[1]-x, v[2]-y
        arch = 4*r*(1-r)*piece["bow"]/max(1., hypot(dx, dy))
        growth = min(1., (t-a)/min(5, b-a))
        return (1-r)*px+r*v[1]-dy*arch, (1-r)*py+r*v[2]+dx*arch, growth
    x0,y0 = u[1:3] if u else (x,y)
    x1,y1 = v[1:3] if v else (x,y)
    dx,dy = x1-x0,y1-y0
    arch = 4*r*(1-r)*piece["bow"]/max(1.,hypot(dx,dy))
    k = (t-a) if not u else (b-t)
    return x0+r*dx-dy*arch, y0+r*dy+dx*arch, min(1.,(k+1)/min(4,b-a+1))


def audit(name):
    data = records(name)
    movie = tree(name)
    count = [0,0,0]
    print(f"Region {name} | prior favors short continuations")
    for j, pieces in enumerate(movie):
        n = sum(bool(e["u"]) for e in pieces)
        m = sum(bool(e["v"]) for e in pieces)
        paired = [e for e in pieces if e["u"] and e["v"]]
        k = len(paired)
        same = sum(e["u"][3] == e["v"][3] for e in paired)
        dist = sorted(hypot(e["u"][1]-e["v"][1],e["u"][2]-e["v"][2]) for e in paired)
        print(f"  {TICKS[j]//10:2d} to {TICKS[j+1]//10:2d} | {n} -> {m} | "
              f"{k} links | {k/n:.1%} earlier, {k/m:.1%} later | "
              f"{same} same labels | max shift {max(dist)/10:.1f}% of view")
        count[0] += k
        count[1] += n
        count[2] += m
        for e in pieces:
            if e.get("parent"):
                start = e["span"][0]
                assert locate(e, start) == (*locate(e["parent"], start)[:2], 0.)
                assert locate(e, start - 1e-6) is None
            for when, datum in zip(e["span"], (e["u"], e["v"])):
                if datum:
                    assert hypot(*(a-b for a,b in zip(locate(e,when)[:2],datum[1:3]))) < 1e-6
            if e["u"] and e["v"]:
                tick,x,y = e["via"]
                p = locate(e,tick)
                assert hypot(p[0]-x,p[1]-y) < 1e-6
    k,n,m=count
    print(f"  Total {k} links | {n-k} exits | {m-k} appearances | "
          f"{k/n:.4%} earlier, {k/m:.4%} later")
    return count


if __name__ == "__main__":
    for name in REGIONS:
        audit(name)
    text = BUNDLE.read_text("utf-8").split("=",1)[1].strip().rstrip(";")
    assert json.loads(text) == {name:records(name) for name in REGIONS}
    text = BRANCHES.read_text("utf-8").split("=",1)[1].strip().rstrip(";")
    assert json.loads(text) == {name:branch_rows(name) for name in REGIONS}
    print("Both views agree with the original responses. Every new track has a moving parent.")
