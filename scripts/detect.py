"""Find mounds in the terrain of Stonehenge, with rules and no trained model.

A candidate is a round place that is higher than the ring around it. Six limits
decide which ones stay: height, least and most width, how much of the ring is
lower, roundness, and the slope of the sides.

    .venv/bin/python scripts/detect.py adjust    choose the limits, south half
    .venv/bin/python scripts/detect.py measure   measure them, north half

The limits are kept in reference/detector.json. After "measure" has run, they
must not change: the north half can only be new once.

How it is counted, fixed before the first run:

- found    a standing barrow with a candidate whose centre is inside its
           outline, or up to 5 m out of it, because the drawing is not exact
- missed   a standing barrow with none
- ignored  a candidate on any other record, or inside a place protected as a
           barrow. Nobody knows if a mound is still there. A second candidate
           on a barrow that was already found is ignored too
- false    every other candidate
"""

import csv
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window
from scipy.ndimage import label, maximum_filter
from scipy.signal import fftconvolve

from build_reference import inside, load, polygons

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datos" / "stonehenge"
PRIVATE = ROOT / "privado" / "stonehenge"
LIMITS = ROOT / "reference" / "detector.json"
RESULT = ROOT / "reference" / "result.json"
WEST, EAST, SOUTH, SPLIT, TOP = 410_000, 415_000, 140_000, 142_000, 145_000
HALVES = {"adjust": (SOUTH, SPLIT), "measure": (SPLIT, TOP)}
MARGIN = 80
RADII = (4, 5, 6.5, 8, 10, 12.5, 15, 18, 22)
FLOOR = 0.10  # metres. Nothing lower than this is looked at
SLACK = 5
WIDE = 15
WAYS = 16
CLEAR = 100  # metres from any barrow, for the zone with no known mounds
BLOCK = 250

GRID = {
    "height_m": (0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.7),
    "width_min_m": (6, 8, 10, 12),
    "width_max_m": (60, 40, 35, 30, 25),
    "lower_around": (0.75, 0.8, 0.85, 0.9, 0.95, 1.0),
    "roundness": (0.0, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8),
    "slope_min_deg": (0, 2, 3, 4, 6),
}


def disc(radius: float, inner: float = 0) -> np.ndarray:
    n = int(np.ceil(radius))
    y, x = np.mgrid[-n : n + 1, -n : n + 1]
    far = np.hypot(x, y)
    kernel = ((far <= radius) & (far >= inner)).astype(np.float64)
    return kernel / kernel.sum()


def rises(z: np.ndarray) -> np.ndarray:
    """For each radius, the mean of the core minus the mean of the ring.

    An even slope gives zero, because it cancels on the two sides.
    """
    flat, layers = z - z.mean(), []
    for radius in RADII:
        ring = (radius * 1.3 + 1, radius * 1.3 + 5)
        size = 2 * int(np.ceil(ring[1])) + 1
        kernel = -disc(ring[1], ring[0])
        core = disc(radius * 0.6)
        edge = (size - core.shape[0]) // 2
        kernel[edge : edge + core.shape[0], edge : edge + core.shape[1]] += core
        layers.append(fftconvolve(flat, kernel[::-1, ::-1], mode="same").astype(np.float32))
    return np.stack(layers)


def describe(z: np.ndarray, slope: np.ndarray, row: int, column: int, radius: float) -> dict | None:
    """Measure one candidate, after taking out the tilt of the ground."""
    reach = int(radius * 1.3 + WIDE + 1)
    box = (slice(row - reach, row + reach + 1), slice(column - reach, column + reach + 1))
    if row < reach or column < reach or row + reach >= z.shape[0] or column + reach >= z.shape[1]:
        return None
    y, x = np.mgrid[-reach : reach + 1, -reach : reach + 1]
    far = np.hypot(x, y)
    ring = (far >= radius * 1.3 + 1) & (far <= radius * 1.3 + 5)
    # The tilt comes from a wider ring, and with the least sum of absolute
    # errors. With least squares, a bank that goes on tilts the plane and hides.
    wide = (far >= radius * 1.3 + 1) & (far <= radius * 1.3 + WIDE)
    plane, level = np.column_stack([x[wide], y[wide], np.ones(wide.sum())]), z[box][wide]
    weight = np.ones(len(level))
    for _ in range(15):
        tilt = np.linalg.lstsq(plane * weight[:, None], level * weight, rcond=None)[0]
        weight = 1 / np.sqrt(np.maximum(np.abs(level - plane @ tilt), 0.02))
    flat = z[box] - (tilt[0] * x + tilt[1] * y + tilt[2])
    flat -= np.median(flat[ring])
    height = float(flat[far <= radius * 0.6].mean())
    if height < FLOOR:
        return None
    sector = ((np.arctan2(y, x) + np.pi) / (2 * np.pi) * WAYS).astype(int) % WAYS
    lower = np.mean([flat[ring & (sector == s)].mean() < height / 2 for s in range(WAYS)])
    # The body is what stays connected above half the height.
    parts, _ = label(flat > height / 2)
    if not parts[reach, reach]:
        return None
    body = parts == parts[reach, reach]
    area = body.sum()
    by, bx = y[body], x[body]
    spread = np.linalg.eigvalsh(np.cov(np.vstack([bx, by]))) if area > 3 else np.array([0, 1])
    sides = (far > radius * 0.4) & (far <= radius * 1.2)
    return {
        "height_m": height,
        "width_m": float(2 * np.sqrt(area / np.pi)),
        "lower_around": float(lower),
        "roundness": float(np.sqrt(max(spread[0], 0) / spread[1])),
        "slope_deg": float(np.median(slope[box][sides])),
    }


def find(z: np.ndarray) -> list[dict]:
    """Every place that rises, from the clearest to the weakest."""
    layers = rises(z)
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(z))))
    peaks = []
    for index, radius in enumerate(RADII):
        layer = layers[index]
        size = 2 * int(radius) + 1
        rows, columns = np.nonzero((layer == maximum_filter(layer, size)) & (layer >= FLOOR))
        peaks += [(float(layer[r, c]), int(r), int(c), radius) for r, c in zip(rows, columns)]
    peaks.sort(reverse=True)
    taken = np.zeros(z.shape, bool)
    found = []
    for _, row, column, radius in peaks:
        if taken[row, column]:
            continue
        about = describe(z, slope, row, column, radius)
        if about is None:
            continue
        n = int(radius)
        y, x = np.ogrid[-n : n + 1, -n : n + 1]
        top, left = max(0, row - n), max(0, column - n)
        area = taken[top : row + n + 1, left : column + n + 1]
        area |= (x**2 + y**2 <= n**2)[top - row + n :, left - column + n :][: area.shape[0], : area.shape[1]]
        found.append(about | {"row": row, "column": column, "radius_m": radius})
    return found


def passes(c: dict, limits: dict) -> bool:
    return (
        c["height_m"] >= limits["height_m"]
        and limits["width_min_m"] <= c["width_m"] <= limits["width_max_m"]
        and c["lower_around"] >= limits["lower_around"]
        and c["roundness"] >= limits["roundness"]
        and c["slope_deg"] >= limits["slope_min_deg"]
    )


def open_half(half: str) -> tuple[np.ndarray, int]:
    """The terrain of a half with a margin, and the northing of its first row."""
    south, north = HALVES[half]
    first = max(0, TOP - north - MARGIN)
    last = min(TOP - SOUTH, TOP - south + MARGIN)
    with rasterio.open(DATA / "terrain_1m.tif") as file:
        return file.read(1, window=Window(0, first, EAST - WEST, last - first)).astype(np.float64), TOP - first


def judge(candidates: list[dict], half: str) -> list[dict]:
    """Say what each candidate is on: a barrow, another record, or nothing."""
    with (ROOT / "reference" / "stonehenge_barrows.csv").open() as file:
        records = [r for r in csv.DictReader(file)]
    place = np.array([(float(r["easting"]), float(r["northing"])) for r in records])
    reach = np.array([float(r["width_m"] or 12) / 2 + SLACK for r in records])
    standing = np.array([r["expected"] == "standing" for r in records])
    protected = [f["geometry"] for f in load("list") if "barrow" in f["properties"]["Name"].lower()]
    south, north = HALVES[half]
    judged = []
    for c in candidates:
        x, y = c["x"], c["y"]
        if not south <= y < north:
            continue
        far = np.hypot(*(place - (x, y)).T)
        close = far <= reach
        on = close & standing if (close & standing).any() else close
        if on.any():
            nearest = int(np.argmin(np.where(on, far, np.inf)))
            c = c | {"on": "standing" if standing[nearest] else "other", "record": records[nearest]["id"]}
        elif any(inside(x, y, shape) for shape in protected):
            c = c | {"on": "other", "record": "protected"}
        else:
            c = c | {"on": "nothing", "record": ""}
        judged.append(c | {"from_a_barrow_m": float(far.min())})
    return judged


def score(judged: list[dict], limits: dict, total: int) -> dict:
    kept = [c for c in judged if passes(c, limits)]
    hits = {c["record"] for c in kept if c["on"] == "standing"}
    false = sum(c["on"] == "nothing" for c in kept)
    recall = len(hits) / total
    precision = len(hits) / max(1, len(hits) + false)
    return {
        "found": len(hits),
        "missed": total - len(hits),
        "false": false,
        "ignored": len(kept) - len(hits) - false,
        "f1": 2 * recall * precision / max(1e-9, recall + precision),
    }


def barrows(half: str) -> list[dict]:
    with (ROOT / "reference" / "stonehenge_barrows.csv").open() as file:
        return [r for r in csv.DictReader(file) if r["half"] == half and r["expected"] == "standing"]


def candidates(half: str) -> list[dict]:
    z, north = open_half(half)
    return judge([c | {"x": WEST + c["column"] + 0.5, "y": north - c["row"] - 0.5} for c in find(z)], half)


def why_missed(barrow: dict, judged: list[dict], limits: dict) -> str:
    """The first limit that left a barrow out, from the most basic one."""
    tries = [c for c in judged if c["record"] == barrow["id"]]
    if not tries:
        return "nothing rises there"
    best = max(tries, key=lambda c: c["height_m"])
    if best["height_m"] < limits["height_m"]:
        return "too low"
    if best["lower_around"] < limits["lower_around"] or best["roundness"] < limits["roundness"]:
        return "not round, or joined to something"
    return "too narrow" if best["width_m"] < limits["width_min_m"] else "too wide"


def adjust() -> int:
    if RESULT.exists():
        print("The north half has already been measured, so the limits cannot change.")
        return 1
    judged, total = candidates("adjust"), len(barrows("adjust"))
    best = None
    for values in itertools.product(*GRID.values()):
        limits = dict(zip(GRID, values))
        result = score(judged, limits, total)
        # With the same score, the looser limits are chosen.
        order = (round(result["f1"], 4), -sum(GRID[k].index(v) for k, v in limits.items()))
        if best is None or order > best[0]:
            best = (order, limits, result)
    _, limits, result = best
    LIMITS.write_text(json.dumps({"limits": limits, "south_half": result}, indent=1) + "\n")
    print(f"{len(judged)} places rise in the south half. {total} standing barrows.")
    print("Limits:", limits)
    # Each limit loosened as far as the grid goes, to see what it is worth.
    for name in GRID:
        loose = score(judged, limits | {name: GRID[name][0]}, total)
        print(f"  without {name}: {loose['found']} found, {loose['false']} false")
    print("South half, where they were chosen:", result)
    return 0


def empty_zone(half: str) -> tuple[np.ndarray, float]:
    """Blocks with no record of any barrow inside or close, and their km2."""
    with (ROOT / "reference" / "stonehenge_barrows.csv").open() as file:
        place = np.array([(float(r["easting"]), float(r["northing"])) for r in csv.DictReader(file)])
    corners = [
        point[:2]
        for f in load("list")
        if "barrow" in f["properties"]["Name"].lower()
        for shape in polygons(f["geometry"])
        for point in shape[0]
    ]
    place = np.vstack([place, corners])
    south, north = HALVES[half]
    free = [
        (x, y)
        for x in range(WEST, EAST, BLOCK)
        for y in range(south, north, BLOCK)
        if not (
            (place[:, 0] > x - CLEAR)
            & (place[:, 0] < x + BLOCK + CLEAR)
            & (place[:, 1] > y - CLEAR)
            & (place[:, 1] < y + BLOCK + CLEAR)
        ).any()
    ]
    return np.array(free), len(free) * BLOCK**2 / 1e6


def measure() -> int:
    if RESULT.exists() and "--again" not in sys.argv:
        print("The north half has already been measured. Use --again to repeat it with the same limits.")
        return 1
    limits = json.loads(LIMITS.read_text())["limits"]
    judged, known = candidates("measure"), barrows("measure")
    result = score(judged, limits, len(known))
    kept = [c for c in judged if passes(c, limits)]
    hits = {c["record"] for c in kept if c["on"] == "standing"}
    south, north = HALVES["measure"]
    area = (north - south) * (EAST - WEST) / 1e6
    blocks, free = empty_zone("measure")
    inside_free = [
        c for c in kept if ((blocks[:, 0] <= c["x"]) & (c["x"] < blocks[:, 0] + BLOCK)
                            & (blocks[:, 1] <= c["y"]) & (c["y"] < blocks[:, 1] + BLOCK)).any()
    ]
    widths = {}
    for low, high in ((0, 10), (10, 20), (20, 30), (30, 999)):
        group = [b["id"] for b in known if low <= float(b["width_m"]) < high]
        widths[f"{low}-{high}"] = [sum(i in hits for i in group), len(group)]
    # The same count with the barrows moved: what chance alone would find.
    places = np.array([(c["x"], c["y"]) for c in kept])
    dice, luck = np.random.default_rng(11), []
    for _ in range(1000):
        x, y = dice.uniform(WEST, EAST, len(known)), dice.uniform(south, north, len(known))
        near = np.hypot(places[:, 0] - x[:, None], places[:, 1] - y[:, None])
        reach = np.array([float(b["width_m"]) / 2 + SLACK for b in known])
        luck.append((near.min(axis=1) <= reach).mean())
    out = {
        "limits": limits,
        "barrows": len(known),
        **result,
        "km2": area,
        "false_per_km2": result["false"] / area,
        "found_by_width": widths,
        "found_by_chance": float(np.mean(luck)),
        "zone_with_no_known_barrows": {
            "km2": free,
            "candidates": len(inside_free),
            "per_km2": len(inside_free) / free,
        },
        "found_ids": sorted(hits),
        "missed_because": {b["id"]: why_missed(b, judged, limits) for b in known if b["id"] not in hits},
    }
    RESULT.write_text(json.dumps(out, indent=1) + "\n")
    PRIVATE.mkdir(parents=True, exist_ok=True)
    (PRIVATE / "north.json").write_text(
        json.dumps({"kept": kept, "empty": inside_free, "missed": [b for b in known if b["id"] not in hits], "all": judged})
    )
    print("Why they were missed:", dict(Counter(out["missed_because"].values())))
    print(json.dumps({k: v for k, v in out.items() if k not in ("found_ids", "missed_because")}, indent=1))
    return 0


if __name__ == "__main__":
    task = {"adjust": adjust, "measure": measure}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    sys.exit(task() if task else __doc__)
