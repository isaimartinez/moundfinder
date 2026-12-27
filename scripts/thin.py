"""Remove points until the detector fails, to know how dense the data has to be.

The detector and its limits are the ones already measured, with no change. Only
the ground points are removed, at random, and the terrain is built again.

    .venv/bin/python scripts/thin.py            every density, five times each
    .venv/bin/python scripts/thin.py --second   the same, with the detector of better.py
    .venv/bin/python scripts/thin.py --methods  compare two ways to fill the holes
    .venv/bin/python scripts/thin.py --views    draw the same place at four densities
    .venv/bin/python scripts/thin.py --checks   almost no points, and worse heights

What it cannot say: with fewer points, the filter that separates the ground from
the plants would also work worse. Here it already worked with all of them, so
these results are the best case.
"""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import laspy
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree

import better
import detect
from build_terrain import GROUND, fill

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datos" / "stonehenge"
SECOND = "--second" in sys.argv
RESULT = ROOT / "reference" / f"density_result{better.frozen()[1]}.json"
WEST, NORTH, SIZE = 410_000, 145_000, 5_000
KM2 = 25
BASE = 100.0
DENSITIES = (1.0, 0.5, 0.25, 0.12, 0.06, 0.03, 0.015)  # ground points per m2
TIMES = 5
# Below this, the filling of build_terrain.py leaves steps or holes. A flat
# triangle between each three points is used instead.
TRIANGLES = 0.2
TILE, EDGE = 1_000, 60
WORKERS = 8
WIDTHS = ((0, 10), (10, 20), (20, 30), (30, 999))


def points() -> tuple[np.ndarray, np.ndarray]:
    """The cell and height of each ground point. They are saved the first time."""
    cells, heights = DATA / "ground_cell.npy", DATA / "ground_height.npy"
    if not (cells.exists() and heights.exists()):
        cell, height = [], []
        for path in sorted((DATA / "laz").glob("*.laz")):
            with laspy.open(path) as reader:
                for part in reader.chunk_iterator(8_000_000):
                    ground = np.asarray(part.classification) == GROUND
                    column = np.floor(np.asarray(part.x)[ground] - WEST).astype(np.int32).clip(0, SIZE - 1)
                    row = np.floor(NORTH - np.asarray(part.y)[ground]).astype(np.int32).clip(0, SIZE - 1)
                    cell.append(row * SIZE + column)
                    height.append((np.asarray(part.z)[ground] - BASE).astype(np.float32))
        np.save(cells, np.concatenate(cell))
        np.save(heights, np.concatenate(height))
    return np.load(cells, mmap_mode="r"), np.load(heights, mmap_mode="r")


def triangles(terrain: np.ndarray, known: np.ndarray) -> np.ndarray:
    """Fill with a flat triangle between points, in tiles that overlap."""
    out = np.zeros_like(terrain)
    rows, columns = terrain.shape
    for top in range(0, rows, TILE):
        for left in range(0, columns, TILE):
            a, b = max(0, top - EDGE), max(0, left - EDGE)
            y, x = np.nonzero(known[a : top + TILE + EDGE, b : left + TILE + EDGE])
            y, x = y + a, x + b
            values = terrain[y, x]
            r, c = np.mgrid[top : min(top + TILE, rows), left : min(left + TILE, columns)]
            part = LinearNDInterpolator(np.column_stack([y, x]), values)(r, c)
            # Outside the last triangle, at the edge of the sheet: the nearest point.
            outside = np.isnan(part)
            if outside.any():
                near = cKDTree(np.column_stack([y, x])).query(np.column_stack([r[outside], c[outside]]))[1]
                part[outside] = values[near]
            out[top : top + TILE, left : left + TILE] = part
    return out


def terrain(half: str, density: float | None, seed: int, method: str | None = None,
            error: float = 0) -> tuple[np.ndarray, int, float]:
    """The terrain of a half with its margin, its first northing, and the real density."""
    cell, height = points()
    south, north = detect.HALVES[half]
    first = max(0, NORTH - north - detect.MARGIN)
    last = min(SIZE, NORTH - south + detect.MARGIN)
    share = 1.0 if density is None else density / (len(cell) / (SIZE * SIZE))
    if density is None:
        cell, height = np.asarray(cell), np.asarray(height)
    else:
        keep = np.random.default_rng(seed).random(len(cell), dtype=np.float32) < share
        cell, height = cell[keep], height[keep]
    real = len(cell) / (SIZE * SIZE)
    if error:  # metres, one separate mistake for each point
        height = height + np.random.default_rng(seed + 1000).normal(0, error, len(height))
    here = (cell >= first * SIZE) & (cell < last * SIZE)
    cell, height = cell[here] - first * SIZE, height[here]
    shape = (last - first, SIZE)
    count = np.bincount(cell, minlength=shape[0] * SIZE)
    total = np.bincount(cell, height, shape[0] * SIZE)
    known = (count > 0).reshape(shape)
    z = np.divide(total, count, out=np.zeros_like(total), where=count > 0).reshape(shape)
    if method is None:
        method = "triangles" if density is not None and density < TRIANGLES else "mean"
    z = triangles(z, known) if method == "triangles" else fill(z, known)
    return z + BASE, NORTH - first, real


def run(task: tuple) -> dict:
    half, density, seed, method, error = (*task, 0)[:5]
    start = time.time()
    try:
        z, north, real = terrain(half, density, seed, method, error)
    except SystemExit as problem:  # one bad density must not stop the others
        return {"half": half, "density": density, "seed": seed, "method": method, "problem": str(problem)}
    limits = better.frozen()[0]
    kept = better.kept(z, limits)
    kept = [c | {"x": WEST + c["column"] + 0.5, "y": north - c["row"] - 0.5} for c in kept]
    judged = detect.judge(kept, half)
    ids = sorted({c["record"] for c in judged if c["on"] == "standing"})
    false = sum(c["on"] == "nothing" for c in judged)
    return {"half": half, "density": density, "seed": seed, "method": method, "real": real,
            "found": len(ids), "false": false, "ids": ids, "seconds": time.time() - start}


def every(tasks: list[tuple]) -> list[dict]:
    points()  # saved once, before the workers need it
    os.environ["OMP_NUM_THREADS"] = "1"
    with ProcessPoolExecutor(WORKERS) as pool:
        return list(pool.map(run, tasks))


def view(density: float | None) -> None:
    """The local relief of the first square of the report, in the south half."""
    from build_report import RELIEF, SIDE, SMOOTH, ZONES, gaussian_filter, ramp, save

    z, north, _ = terrain("adjust", density, 0)
    _, west, south = ZONES[0]
    top, left = north - south - SIDE, west - WEST
    part = (z - gaussian_filter(z, SMOOTH, mode="nearest"))[top : top + SIDE, left : left + SIDE]
    save(ramp(part, -1, 1, RELIEF), f"densidad_{density or 'todo'}.jpg", 800)


def views() -> None:
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(view, (None, 0.5, 0.06, 0.015)))


def summary(runs: list[dict]) -> dict:
    widths = {b["id"]: float(b["width_m"]) for half in detect.HALVES for b in detect.barrows(half)}
    full = {r["half"]: r for r in runs if r["density"] is None}
    base = set(full["measure"]["ids"]) | set(full["adjust"]["ids"])
    area = {half: (n - s) * SIZE / 1e6 for half, (s, n) in detect.HALVES.items()}
    levels = []
    for density in (None, *DENSITIES):
        group = {half: [r for r in runs if r["density"] == density and r["half"] == half] for half in full}
        north, south = group["measure"], group["adjust"]
        found = np.array([r["found"] for r in north])
        false = np.array([r["false"] for r in north])
        by_width = {}
        for low, high in WIDTHS:
            ids = {i for i in base if low <= widths[i] < high}
            again = [sum(i in ids for i in n["ids"] + s["ids"]) for n, s in zip(north, south)]
            by_width[f"{low}-{high}"] = [float(np.mean(again)), len(ids)]
        levels.append({
            "ground_per_m2": round(north[0]["real"], 3),
            "north_found": [float(found.mean()), int(found.min()), int(found.max())],
            "north_false_per_km2": [float(v / area["measure"]) for v in (false.mean(), false.min(), false.max())],
            "south_found": float(np.mean([r["found"] for r in south])),
            "south_false_per_km2": float(np.mean([r["false"] for r in south]) / area["adjust"]),
            "kept_by_width": by_width,
            "works": bool(found.mean() >= 0.9 * full["measure"]["found"]
                          and false.mean() <= 1.5 * full["measure"]["false"]),
            "fails": bool(found.mean() < 0.5 * full["measure"]["found"]),
        })
    return {"times": TIMES, "north_barrows": len(detect.barrows("measure")),
            "south_barrows": len(detect.barrows("adjust")), "levels": levels}


def main() -> int:
    if "--methods" in sys.argv:
        # Between these densities both ways can be used, or almost.
        tasks = [("measure", d, 0, m) for d in (1.0, 0.5, 0.25) for m in ("mean", "triangles")]
        for r in every(tasks):
            print(r["density"], r["method"], r.get("problem") or
                  f"{r['found']} found, {r['false']} false, {r['seconds']:.0f} s")
        return 0
    if "--views" in sys.argv:
        points()
        views()
        return 0
    if "--checks" in sys.argv:
        tasks = [("measure", 0.002, seed, None, 0) for seed in range(2)]
        tasks += [("measure", d, seed, None, e) for d in (0.5, 0.06) for e in (0.1, 0.2) for seed in range(3)]
        for r, t in zip(every(tasks), tasks):
            print(f"density {t[1]}, error {t[4]} m, time {t[2]}:", r.get("problem") or
                  f"{r['found']} found, {r['false']} false")
        return 0
    halves = tuple(detect.HALVES)
    tasks = [(h, None, 0, None) for h in halves]
    tasks += [(h, d, seed, None) for d in DENSITIES for seed in range(TIMES) for h in halves]
    runs = every(tasks)
    if any("problem" in r for r in runs):
        raise SystemExit([r for r in runs if "problem" in r])
    before = json.loads(detect.RESULT.read_text())
    full = next(r for r in runs if r["density"] is None and r["half"] == "measure")
    if not SECOND and (full["found"], full["false"], full["ids"]) != (before["found"], before["false"], before["found_ids"]):
        raise SystemExit("With all the points, the result is not the one of phase 3")
    out = summary(runs)
    RESULT.write_text(json.dumps(out, indent=1) + "\n")
    if not SECOND:
        views()
    print("Density  found in the north    false per km2       south  works")
    for v in out["levels"]:
        f, k = v["north_found"], v["north_false_per_km2"]
        print(f"{v['ground_per_m2']:7.3f}  {f[0]:5.1f} ({f[1]} to {f[2]})  {k[0]:9.1f} ({k[1]:.1f} to {k[2]:.1f})"
              f"  {v['south_found']:6.1f}  {'works' if v['works'] else 'fails' if v['fails'] else 'gets worse'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
