"""Shared H&E crop handling for the three breast tissue tasks."""

import numpy as np


def crops(tiles):
    if not isinstance(tiles, list) or not tiles:
        raise ValueError("Supply a nonempty list of RGB crops")
    result = []
    for tile in tiles:
        a = np.asarray(tile)
        if (a.ndim != 3 or a.shape[2] != 3 or not a.size
                or a.dtype.kind not in "iu" or a.min() < 0 or a.max() > 255):
            raise ValueError("Each RGB crop needs H x W x 3 integer values in [0,255]")
        result.append(a.tolist())
    return result


def darkness(tiles):
    return np.array([1 - np.mean(tile) / 255 for tile in crops(tiles)])
