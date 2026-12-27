"""Build the terrain of Stonehenge at 1 m, from the points classified as ground.

1 m is the finest size that the data allows: there are 2.13 ground points per
m2, and 6.5% of the cells have none. Those are filled from their neighbors, and
a second band of the file says which ones they are.

    .venv/bin/python scripts/build_terrain.py
"""

import sys
from pathlib import Path

import laspy
import numpy as np
import rasterio
from rasterio.transform import from_origin
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datos" / "stonehenge"
OUT = DATA / "terrain_1m.tif"
WEST, NORTH, SIZE = 410_000, 145_000, 5_000
GROUND = 2


def fill(terrain: np.ndarray, known: np.ndarray) -> np.ndarray:
    """Fill the empty cells with the weighted mean of the nearest known ones."""
    result = np.where(known, terrain, np.nan)
    for sigma in (1, 2, 4, 8, 16, 32):
        empty = np.isnan(result)
        if not empty.any():
            break
        weight = gaussian_filter(known.astype(np.float32), sigma, truncate=3)
        value = gaussian_filter(np.where(known, terrain, 0).astype(np.float32), sigma, truncate=3)
        # Only where there is enough known ground close by.
        ready = empty & (weight > 0.05)
        result[ready] = value[ready] / weight[ready]
    if np.isnan(result).any():
        raise SystemExit("There are holes too big to fill")
    return result


def main() -> int:
    total = np.zeros(SIZE * SIZE)
    count = np.zeros(SIZE * SIZE, np.int64)
    base = 100.0  # keeps the numbers small, so the smoothing loses no precision
    for path in sorted((DATA / "laz").glob("*.laz")):
        with laspy.open(path) as reader:
            for points in reader.chunk_iterator(8_000_000):
                ground = np.asarray(points.classification) == GROUND
                column = np.floor(np.asarray(points.x)[ground] - WEST).astype(np.int64)
                row = np.floor(NORTH - np.asarray(points.y)[ground]).astype(np.int64)
                cell = row.clip(0, SIZE - 1) * SIZE + column.clip(0, SIZE - 1)
                count += np.bincount(cell, minlength=SIZE * SIZE)
                total += np.bincount(cell, np.asarray(points.z)[ground] - base, SIZE * SIZE)
    known = (count > 0).reshape(SIZE, SIZE)
    terrain = np.divide(total, count, out=np.zeros_like(total), where=count > 0).reshape(SIZE, SIZE)
    terrain = fill(terrain, known) + base

    shape = {"driver": "GTiff", "width": SIZE, "height": SIZE, "count": 2, "dtype": "float32"}
    with rasterio.open(
        OUT, "w", crs="EPSG:27700", transform=from_origin(WEST, NORTH, 1, 1), compress="deflate", **shape
    ) as file:
        file.write(terrain.astype(np.float32), 1)
        file.write(known.astype(np.float32), 2)
    far = distance_transform_edt(~known)
    print(f"Terrain from {terrain.min():.1f} to {terrain.max():.1f} m")
    print(f"Filled: {1 - known.mean():.1%} of the cells. Further than 5 m from a point: {(far > 5).mean():.2%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
