"""Do the Maya buildings of Chactún have the size that the detector looks for?

Reads the open outlines of Kokalj and others (2023), which have no heights and
no places. It says how many buildings are as wide, as round and as alone as the
limits of phase 3 ask. It does not say if the detector would find them. The rule
is number 35 in docs/decisions.md.

    chactun.py check   test the measure with shapes whose answer is known
    chactun.py         measure all, and write reference/chactun_result.json
"""

import io
import json
import re
import sys
import warnings
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
from scipy.ndimage import label

from detect import WAYS

ROOT = Path(__file__).resolve().parent.parent
MASKS = ROOT / "datos" / "chactun" / "masks.zip"
RESULT = ROOT / "reference" / "chactun_result.json"
LIMITS = json.loads((ROOT / "reference" / "detector.json").read_text())["limits"]
CELL_M = 0.5
EMPTY = 255  # The tiles with nothing drawn are all 255.
READINGS = {"straight": 1.0, "mound": 2**-0.5}
ENOUGH = 500
LOOSER = (0.7, 0.6, 0.5, 0.0)


def measure(mask: np.ndarray) -> tuple[list[dict], int]:
    """The whole parts of one tile, and how many are cut by its edge."""
    parts, total = label(mask, np.ones((3, 3)))
    edge = np.concatenate([parts[0], parts[-1], parts[:, 0], parts[:, -1]])
    cut = set(np.unique(edge)) - {0}
    found = []
    for part in range(1, total + 1):
        if part in cut:
            continue
        y, x = np.nonzero(parts == part)
        if len(y) < 4:
            found.append({"width_m": 2 * np.sqrt(len(y) / np.pi) * CELL_M, "roundness": 0.0, "alone": True})
            continue
        spread = np.linalg.eigvalsh(np.cov(np.vstack([x, y])))
        radius = np.sqrt(len(y) / np.pi) * CELL_M
        found.append({
            "width_m": 2 * radius,
            "roundness": float(np.sqrt(max(spread[0], 0) / spread[1])),
            "alone": alone(parts, part, y.mean(), x.mean(), radius),
        })
    return found, len(cut)


def alone(parts: np.ndarray, part: int, row: float, column: float, radius: float) -> bool:
    """No other building fills half or more of any part of the detector's ring."""
    y, x = np.mgrid[: parts.shape[0], : parts.shape[1]]
    y, x = (y - row) * CELL_M, (x - column) * CELL_M
    far = np.hypot(x, y)
    ring = (far >= radius * 1.3 + 1) & (far <= radius * 1.3 + 5)
    sector = ((np.arctan2(y, x) + np.pi) / (2 * np.pi) * WAYS).astype(int) % WAYS
    other = (parts > 0) & (parts != part)
    size = np.bincount(sector[ring], minlength=WAYS)
    full = np.bincount(sector[ring & other], minlength=WAYS)
    return bool((full < np.maximum(size, 1) / 2).all())


def summary(buildings: list[dict], cut: int, tiles: int) -> dict:
    width = np.array([b["width_m"] for b in buildings])
    roundness = np.array([b["roundness"] for b in buildings])
    round_enough = roundness >= LIMITS["roundness"]
    by_itself = np.array([b["alone"] for b in buildings])
    out = {
        "tiles": tiles,
        "km2": round(tiles * (480 * CELL_M / 1000) ** 2, 1),
        "whole": len(buildings),
        "cut_by_the_edge": cut,
        "width_m": {str(p): round(float(np.percentile(width, p)), 1) for p in (5, 25, 50, 75, 95)},
        "round_enough": int(round_enough.sum()),
        "alone": int(by_itself.sum()),
    }
    for name, factor in READINGS.items():
        seen = width * factor
        inside = (seen >= LIMITS["width_min_m"]) & (seen <= LIMITS["width_max_m"])
        out[name] = {
            "narrower": int((seen < LIMITS["width_min_m"]).sum()),
            "inside": int(inside.sum()),
            "wider": int((seen > LIMITS["width_max_m"]).sum()),
            "inside_and_round": int((inside & round_enough).sum()),
            "inside_round_and_alone": int((inside & round_enough & by_itself).sum()),
            # Added after the rule was applied, so the rule does not use it.
            "inside_and_alone_if_roundness_were": {
                str(least): int((inside & by_itself & (roundness >= least)).sum()) for least in LOOSER
            },
        }
    return out


def read(kind: str):
    warnings.filterwarnings("ignore", category=rasterio.errors.NotGeoreferencedWarning)
    with zipfile.ZipFile(MASKS) as files:
        for name in sorted(files.namelist()):
            if re.search(rf"_mask_{kind}\.tif$", name):
                with rasterio.open(io.BytesIO(files.read(name))) as tile:
                    yield tile.read(1) != EMPTY


def run(kind: str) -> dict:
    found, cut, tiles = [], 0, 0
    for mask in read(kind):
        tiles += 1
        if mask.any():
            more, lost = measure(mask)
            found += more
            cut += lost
    return summary(found, cut, tiles)


def check() -> None:
    y, x = np.mgrid[:480, :480]

    def box(row, column, high, wide):
        return (y >= row) & (y < row + high) & (x >= column) & (x < column + wide)

    square = measure(box(200, 200, 40, 40))[0][0]  # 20 m by 20 m
    assert abs(square["width_m"] - 22.57) < 0.05, square
    assert square["roundness"] > 0.99 and square["alone"], square
    long = measure(box(200, 200, 20, 40))[0][0]  # 10 m by 20 m
    assert abs(long["roundness"] - 0.5) < 0.01, long
    disc = measure(np.hypot(y - 240, x - 240) <= 20)[0][0]  # 20 m across
    assert abs(disc["width_m"] - 20) < 0.3, disc
    whole, cut = measure(box(0, 0, 40, 40) | box(200, 200, 40, 40))
    assert (len(whole), cut) == (1, 1), (len(whole), cut)
    # A long neighbor 5 m away is in the ring. The same one 40 m away is not.
    near = measure(box(200, 200, 40, 40) | box(180, 250, 80, 20))[0]
    apart = measure(box(200, 200, 40, 40) | box(180, 320, 80, 20))[0]
    assert not near[0]["alone"] or not near[1]["alone"], near
    assert all(b["alone"] for b in apart), apart
    total = summary([square, long, disc], 0, 1)
    assert total["straight"]["inside_and_round"] == 2, total
    print("The measure gives the known answers.")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    else:
        kinds = ("building", "platform")
        with ProcessPoolExecutor() as pool:
            result = dict(zip(kinds, pool.map(run, kinds)))
        best = min(result["building"][r]["inside_round_and_alone"] for r in READINGS)
        result["rule"] = {"enough": ENOUGH, "counted": best, "worth_asking": best >= ENOUGH}
        RESULT.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
