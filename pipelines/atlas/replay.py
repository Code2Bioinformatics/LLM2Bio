"""Recompute atlas metrics from the bit masks shared with the project website."""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs" / "assets" / "volume.js"


def load_volume(path: Path = SOURCE) -> tuple[list[str], dict[str, np.ndarray]]:
    text = path.read_text(encoding="ascii")
    prefix = "window.L2B_VOLUME = "
    if text.count(prefix) != 1:
        raise ValueError("Expected a single embedded volume")
    obj = json.loads(text.split(prefix)[1].strip().removesuffix(";"))
    shape = obj["shape"]
    if shape != [129, 80, 114] or obj["names"] != ["Brain", "OLF", "STR", "HPF", "TH", "CB"]:
        raise ValueError("Unexpected atlas schema")
    layers = {}
    for name in ["atlas", "model", "field"]:
        code = base64.b64decode(obj["masks"][name], validate=True)
        runs = np.frombuffer(code, dtype=np.uint8)
        if len(runs) % 2 or np.any(runs[::2] == 0) or np.any(runs[1::2] >= 64):
            raise ValueError("Invalid mask encoding")
        if runs[::2].sum() != np.prod(shape):
            raise ValueError("Invalid run count")
        layers[name] = np.repeat(runs[1::2], runs[::2]).reshape(shape)
    return obj["names"], layers


def dice(target: np.ndarray, estimate: np.ndarray, bit: int) -> float:
    a = (target & (1 << bit)) != 0
    b = (estimate & (1 << bit)) != 0
    total = np.count_nonzero(a) + np.count_nonzero(b)
    if not total:
        raise ValueError("The selected region is absent from both masks")
    return 2 * np.count_nonzero(a & b) / total


def replay() -> dict:
    names, volumes = load_volume()
    hidden = np.arange(129) % 8 != 0
    target = volumes["atlas"][hidden]
    result = {"anchors": int((~hidden).sum()), "evaluated": int(hidden.sum())}
    for arm in ("model", "field"):
        estimate = volumes[arm][hidden]
        result[arm] = {region: dice(target, estimate, i) for i, region in enumerate(names)}
        result[arm]["internal"] = float(np.mean([result[arm][k] for k in names[1:]]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="Write a new .npz with the three volumes")
    args = parser.parse_args()
    print(json.dumps(replay(), indent=2))
    if args.export:
        names, arrays = load_volume()
        with args.export.open("xb") as f:
            np.savez_compressed(f, names=np.asarray(names), **arrays)


if __name__ == "__main__":
    main()
