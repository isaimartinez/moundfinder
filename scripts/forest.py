"""Does the detector work under tropical trees? Invented mounds, real ground.

It raises the laser points of the Middle Usumacinta, in Mexico, in the shape of
a mound, builds the terrain again and runs the detector of phase 3 with no
change. The rule is in docs/decisions.md, 30 to 32.

    .venv/bin/python scripts/forest.py download   459 MB, from OpenTopography
    .venv/bin/python scripts/forest.py check      known answers, a few seconds
    .venv/bin/python scripts/forest.py            the test
    .venv/bin/python scripts/forest.py --second   the same, with the detector of better.py
    .venv/bin/python scripts/forest.py --strict   that one with a higher limit, all the points

The marks with no invented mound are only counted. Where they are is never
saved, drawn or printed: one of them could be a site that nobody registered.
"""

import csv
import io
import json
import os
import random
import struct
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import laspy
import numpy as np
from scipy.ndimage import distance_transform_edt, grey_opening, uniform_filter
from scipy.signal import fftconvolve

import better
import detect
from build_terrain import GROUND
from thin import triangles

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datos" / "usumacinta"
RESULT = ROOT / "reference" / f"forest_result{better.frozen()[1]}.json"
INDEX = "https://opentopography.s3.sdsc.edu/pc-bulk/MX19_Inomata/MX19_Inomata_TileIndex.zip"
TILES, SEED, LEAST_POINTS = 24, 5, 4_400_000
SIDE = 500
PLACES = np.arange(60, 441, 95)  # metres from the edge of the tile
NOISE = (7, 18)
TREE, NEAR = 5.0, 20  # metres above the ground, metres around the mound
STATS = ("ground_per_m2", "points_per_m2", "empty_2m", "error", "slope", "tree_height")
SHARES = (1.0, 0.25, 0.0625)
STRICT = "--strict" in sys.argv
ROUND = [] if STRICT else [(w, w, h) for w in (12, 20, 30) for h in (0.5, 1.0, 2.0)]
TURNS = 3  # each place of the main test gets three different mounds
COVERS = ("trees", "mixed", "open", "no data")
SLACK = detect.SLACK
WORKERS = 8


def index() -> list[tuple[str, int, str]]:
    """Name, number of points and address of each complete tile."""
    with zipfile.ZipFile(DATA / "index.zip") as z:
        raw = z.read(next(n for n in z.namelist() if n.endswith(".dbf")))
    count, head, size = struct.unpack("<IHH", raw[4:12])
    fields, at = [], 32
    while raw[at] != 13:
        fields.append((raw[at : at + 11].split(b"\0")[0].decode(), raw[at + 16]))
        at += 32
    tiles = []
    for i in range(count):
        row, at, one = raw[head + i * size + 1 : head + (i + 1) * size].decode(), 0, {}
        for name, width in fields:
            one[name] = row[at : at + width].strip()
            at += width
        wide = float(one["max_x"]) - float(one["min_x"]), float(one["max_y"]) - float(one["min_y"])
        if min(wide) > SIDE - 1:
            tiles.append((one["file_name"], int(one["num_points"]), one["URL"]))
    return tiles


def chosen() -> list[tuple[str, int, str]]:
    enough = sorted((t for t in index() if t[1] >= LEAST_POINTS), key=lambda t: (t[0], t[1]))
    return random.Random(SEED).sample(enough, TILES)


def download() -> int:
    DATA.mkdir(parents=True, exist_ok=True)
    if not (DATA / "index.zip").exists():
        (DATA / "index.zip").write_bytes(urllib.request.urlopen(INDEX, timeout=60).read())

    def one(tile: tuple) -> int:
        path = DATA / tile[0]
        if not path.exists():
            part = path.with_suffix(".part")
            part.write_bytes(urllib.request.urlopen(tile[2], timeout=300).read())
            with laspy.open(part) as file:
                if file.header.point_count != tile[1]:
                    raise SystemExit("A tile is not complete")
            part.rename(path)
        return path.stat().st_size

    with ThreadPoolExecutor(4) as pool:
        sizes = list(pool.map(one, chosen()))
    print(f"{len(sizes)} tiles, {sum(sizes) / 1e6:.0f} MB")
    return 0


def read(name: str) -> dict:
    """The points of a tile, in metres from its northwest corner."""
    las = laspy.read(DATA / name)
    kind = np.asarray(las.classification)
    good = ~np.isin(kind, NOISE)
    x, y, z = (np.asarray(v, np.float64)[good] for v in (las.x, las.y, las.z))
    west, south = SIDE * round(x.min() / SIDE), SIDE * round(y.min() / SIDE)
    column, row = x - west, south + SIDE - y
    inside = (column >= 0) & (column < SIDE) & (row >= 0) & (row < SIDE)
    base = float(np.median(z[inside]))
    return {"x": column[inside], "y": row[inside], "z": z[inside] - base, "ground": kind[good][inside] == GROUND}


def grid(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mean height of each cell of 1 m, and which ones have a point."""
    cell = y.astype(np.int64) * SIDE + x.astype(np.int64)
    count = np.bincount(cell, minlength=SIDE * SIDE)
    total = np.bincount(cell, z, SIDE * SIDE)
    mean = np.divide(total, count, out=np.zeros(SIDE * SIDE), where=count > 0)
    return mean.reshape(SIDE, SIDE), (count > 0).reshape(SIDE, SIDE)


def terrain(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> np.ndarray:
    return triangles(*grid(x, y, z))


def lowest(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> np.ndarray:
    """The lowest point of each cell of 1 m. The empty ones take the nearest."""
    out = np.full(SIDE * SIDE, np.inf)
    np.minimum.at(out, y.astype(np.int64) * SIDE + x.astype(np.int64), z)
    out = out.reshape(SIDE, SIDE)
    near = distance_transform_edt(np.isinf(out), return_distances=False, return_indices=True)
    return out[tuple(near)]


def separate(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> np.ndarray:
    """Which points are ground, with a simple filter that knows no classes.

    It is the usual progressive one: a cell that stands out from what is around
    it by more than a slope allows is not ground. It is simpler than the one of
    a professional program, on purpose.
    """
    low = lowest(x, y, z)
    surface, plants = low, np.zeros(low.shape, bool)
    for radius in range(1, 19):
        opened = grey_opening(surface, size=2 * radius + 1, mode="nearest")
        plants |= surface - opened > 0.3 * radius
        surface = opened
    known = ~plants
    ground = triangles(np.where(known, low, 0), known)
    return np.abs(z - ground[y.astype(np.int64), x.astype(np.int64)]) <= 0.3


def raised(x: np.ndarray, y: np.ndarray, mounds: list[dict]) -> np.ndarray:
    """How much each point goes up: a paraboloid on each outline."""
    up = np.zeros(len(x))
    for m in mounds:
        near = np.flatnonzero((np.abs(x - m["x"]) <= m["long"] / 2) & (np.abs(y - m["y"]) <= m["long"] / 2)
                              if m["long"] == m["short"] else
                              np.hypot(x - m["x"], y - m["y"]) <= m["long"] / 2)
        dx, dy = x[near] - m["x"], y[near] - m["y"]
        along = dx * np.cos(m["turn"]) + dy * np.sin(m["turn"])
        across = -dx * np.sin(m["turn"]) + dy * np.cos(m["turn"])
        far = (2 * along / m["long"]) ** 2 + (2 * across / m["short"]) ** 2
        up[near] += m["height"] * np.maximum(0, 1 - far)
    return up


def tamtoc() -> list[tuple[float, float, float]]:
    with (ROOT / "reference" / "tamtoc_mounds.csv").open() as file:
        rows = list(csv.DictReader(file))
    keys = ("long_m", "short_m", "height_m")
    return [tuple(float(r[k]) for k in keys) for r in rows if all(r[k] for k in keys)]


def marks(z: np.ndarray, limits: dict) -> np.ndarray:
    kept = [(c["column"] + 0.5, c["row"] + 0.5) for c in better.kept(z, limits)]
    return np.array(kept).reshape(-1, 2)


def covers(p: dict, ground: np.ndarray) -> np.ndarray:
    """What there is around each cell of 2 m, as a number in COVERS."""
    cell = (p["y"].astype(np.int64) // 2) * (SIDE // 2) + p["x"].astype(np.int64) // 2
    above = p["z"] - ground[p["y"].astype(np.int64), p["x"].astype(np.int64)]
    size = (SIDE // 2, SIDE // 2)
    tall = np.bincount(cell, above > TREE, size[0] * size[1]).reshape(size) > 0
    seen = np.bincount(cell, minlength=size[0] * size[1]).reshape(size) > 0
    y, x = np.mgrid[-NEAR // 2 : NEAR // 2 + 1, -NEAR // 2 : NEAR // 2 + 1]
    near = (np.hypot(x, y) <= NEAR / 2).astype(float)

    def around(what: np.ndarray) -> np.ndarray:
        return fftconvolve(what.astype(float), near, "same") / fftconvolve(np.ones(size), near, "same")

    share = around(tall)
    return np.select([around(seen) < 0.5, share >= 0.7, share <= 0.1], [3, 0, 2], 1)


def sets(dice: np.random.Generator) -> dict[str, list[list[dict]]]:
    """The mounds of each test. Each list has one mound for each place."""
    spots = [(x, y) for y in PLACES for x in PLACES]

    def put(sizes: list[tuple]) -> list[dict]:
        return [{"x": x + dice.uniform(-5, 5), "y": y + dice.uniform(-5, 5), "turn": dice.uniform(0, np.pi),
                 "long": s[0], "short": s[1], "height": s[2]} for (x, y), s in zip(spots, sizes)]

    known = tamtoc()
    main = [put([known[i] for i in dice.integers(0, len(known), len(spots))]) for _ in range(TURNS)]
    return {"tamtoc": main} | {f"{w}x{h}": [put([(w, l, h)] * len(spots))] for w, l, h in ROUND}


def found(mounds: list[dict], where: np.ndarray) -> list[bool]:
    if not len(where):
        return [False] * len(mounds)
    reach = [np.sqrt(m["long"] * m["short"]) / 2 + SLACK for m in mounds]
    return [bool((np.hypot(*(where - (m["x"], m["y"])).T) <= r).any()) for m, r in zip(mounds, reach)]


def run(task: tuple) -> dict:
    """One tile, with one share of its points and one way to know the ground."""
    name, share, way = task
    start = time.time()
    limits = better.frozen()[0]
    p = read(name)
    full = terrain(p["x"][p["ground"]], p["y"][p["ground"]], p["z"][p["ground"]])
    kinds = covers(p, full)
    cover = [COVERS[kinds[y // 2, x // 2]] for y in PLACES for x in PLACES]
    above = p["z"] - full[p["y"].astype(np.int64), p["x"].astype(np.int64)]
    seed = int(name.replace("_", "").split(".")[0])
    if share < 1:
        keep = np.random.default_rng(seed).random(len(p["x"])) < share
        p, above = {k: v[keep] for k, v in p.items()}, above[keep]

    def ground(up: np.ndarray, level: bool = False) -> np.ndarray:
        z = p["z"] + up
        if way == "again":
            is_ground = separate(p["x"], p["y"], z)
            return terrain(p["x"][is_ground], p["y"][is_ground], z[is_ground])
        g = p["ground"]
        return terrain(p["x"][g], p["y"][g], up[g] if level else z[g])

    # With no mound. Only counted, and only used to leave out those places.
    bare = ground(np.zeros(len(p["x"])))
    alone = marks(bare, limits)
    out = {"share": share, "way": way, "cover": cover, "tests": {}}
    # How many marks on each kind of ground, and its km2. Not where they are.
    under = kinds[alone[:, 1].astype(int) // 2, alone[:, 0].astype(int) // 2]
    out["marks_alone"] = {k: int((under == n).sum()) for n, k in enumerate(COVERS)}
    out["km2"] = {k: float((kinds == n).sum() * 4 / 1e6) for n, k in enumerate(COVERS)}
    g = p["ground"] if way == "given" else separate(p["x"], p["y"], p["z"])
    _, has = grid(p["x"][g], p["y"][g], p["z"][g])
    count = np.bincount((p["y"][g] // 10).astype(int) * 50 + (p["x"][g] // 10).astype(int), minlength=2500)
    empty = 1 - (has[::2, ::2] | has[1::2, ::2] | has[::2, 1::2] | has[1::2, 1::2])
    for key in STATS:
        out[key] = []
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(uniform_filter(full, 15)))))
    y, x = np.mgrid[0:50, 0:50] * 10 + 5
    yy, xx = np.mgrid[0:250, 0:250] * 2 + 1
    y1, x1 = np.mgrid[0:SIDE, 0:SIDE] + 0.5
    for cy in PLACES:
        for cx in PLACES:
            near = np.hypot(x1 - cx, y1 - cy) <= NEAR
            close = np.hypot(p["x"] - cx, p["y"] - cy) <= NEAR
            out["points_per_m2"].append(float(close.sum() / (np.pi * NEAR**2)))
            out["tree_height"].append(float(np.percentile(above[close], 95)) if close.any() else 0.0)
            out["ground_per_m2"].append(float(count.reshape(50, 50)[np.hypot(x - cx, y - cy) <= NEAR].mean() / 100))
            out["empty_2m"].append(float(empty[np.hypot(xx - cx, yy - cy) <= NEAR].mean()))
            out["error"].append(float(np.sqrt(np.mean((bare - full)[near] ** 2))))
            out["slope"].append(float(slope[near].mean()))
    for test, rounds in sets(np.random.default_rng(seed)).items():
        if test != "tamtoc" and (way, share) != ("given", 1.0):
            continue  # the round mounds are only tried with all the points
        out["tests"][test] = []
        for mounds in rounds:
            up = raised(p["x"], p["y"], mounds)
            before = found(mounds, alone)
            after = found(mounds, marks(ground(up), limits))
            one = {"before": before, "after": after, "sizes": [(m["long"], m["short"], m["height"]) for m in mounds]}
            if way == "given" and test == "tamtoc":
                # The same points and holes, with the ground made flat.
                one["flat"] = found(mounds, marks(ground(up, level=True), limits))
            out["tests"][test].append(one)
    out["seconds"] = time.time() - start
    return out


def gather(runs: list[dict], cover: str) -> dict[str, np.ndarray]:
    """What was measured in every place with that cover."""
    return {k: np.array([v for r in runs for v, c in zip(r[k], r["cover"]) if c == cover]) for k in STATS}


def count(runs: list[dict], test: str, cover: str, key: str = "after", size=None, thick=1.0) -> list[int]:
    """How many were found, of how many, leaving out the places already marked."""
    hits = total = 0
    for r in runs:
        for one in r["tests"][test]:
            for c, b, a, s, g, n in zip(r["cover"], one["before"], one[key], one["sizes"],
                                        r["ground_per_m2"], r["points_per_m2"]):
                if c == cover and not b and (size is None or size(s)) and (thick == 1.0 or g <= thick * n):
                    hits, total = hits + a, total + 1
    return [hits, total]


def summary(runs: list[dict]) -> dict:
    kinds = ("trees", "mixed", "open")
    levels = []
    for way in ("given", "again"):
        for share in SHARES:
            group = [r for r in runs if r["way"] == way and r["share"] == share]
            if not group:
                continue
            level = {"ground": way, "share_of_points": share, "cover": {}}
            for kind in kinds:
                v = gather(group, kind)
                level["cover"][kind] = {
                    "places": len(v["slope"]),
                    "tree_height_m_median": round(float(np.median(v["tree_height"])), 1),
                    "ground_per_m2_median": round(float(np.median(v["ground_per_m2"])), 2),
                    "ground_share_percent": [round(float(np.percentile(v["ground_per_m2"] / v["points_per_m2"], q) * 100), 1)
                                             for q in (5, 50, 95)],
                    "places_with_less_than_0.5_percent": round(float((v["ground_per_m2"] < 0.5).mean() * 100), 1),
                    "empty_cells_of_2m_percent": round(float(v["empty_2m"].mean() * 100), 1),
                    "height_difference_m_median": round(float(np.median(v["error"])), 3),
                    "slope_deg_median": round(float(np.median(v["slope"])), 1),
                    "marks_with_no_mound_per_km2": round(
                        sum(r["marks_alone"][kind] for r in group) / sum(r["km2"][kind] for r in group), 1),
                    "tamtoc": count(group, "tamtoc", kind),
                    "tamtoc_in_range": count(group, "tamtoc", kind, size=lambda s: 14 <= s[1] and s[0] <= 35),
                }
                if (way, share) == ("given", 1.0):
                    level["cover"][kind]["round"] = {f"{w}x{h}": count(group, f"{w}x{h}", kind) for w, _, h in ROUND}
                if way == "given":
                    level["cover"][kind]["tamtoc_flat_ground"] = count(group, "tamtoc", kind, "flat")
            rate = {k: level["cover"][k]["tamtoc"][0] / level["cover"][k]["tamtoc"][1] for k in kinds}
            level["trees_over_open"] = round(rate["trees"] / rate["open"], 3)
            level["works"] = rate["trees"] >= 0.9 * rate["open"]
            # Added after the first run: the places where the trees let least through.
            v = gather(group, "trees")
            limit = float(np.percentile(v["ground_per_m2"] / v["points_per_m2"], 25))
            level["thickest_quarter"] = {
                "ground_share_percent_at_most": round(limit * 100, 1),
                "tamtoc": count(group, "tamtoc", "trees", thick=limit),
            }
            levels.append(level)
    return {"tiles": TILES, "km2": TILES * (SIDE / 1000) ** 2, "tamtoc_mounds": len(tamtoc()), "levels": levels}


def check() -> int:
    """Known answers on invented ground, and cases where it has to fail."""
    limits = better.frozen()[0]
    dice = np.random.default_rng(3)
    x, y = dice.uniform(0, SIDE, (2, 1_000_000))
    slope = 0.1 * x + dice.normal(0, 0.03, len(x))
    mounds = sets(dice)["20x2.0"][0]
    up = raised(x, y, mounds)
    assert abs(up.max() - 2) < 0.01, "the mound does not have its height"
    volume = up.sum() / len(x) * SIDE**2 / len(mounds)
    assert abs(volume - np.pi * 10 * 10 * 2 / 2) < 5, "the mound does not have its volume"
    long = [{"x": 250, "y": 250, "long": 40, "short": 10, "height": 1, "turn": 0.0}]
    r = raised(np.array([268.0, 250.0]), np.array([250.0, 268.0]), long)
    assert r[0] > 0 and r[1] == 0, "the long mound is turned the wrong way"
    assert all(found(mounds, marks(terrain(x, y, slope + up), limits))), "clear mounds were missed"
    assert not any(found(mounds, marks(terrain(x, y, slope), limits))), "it found mounds that are not there"
    low = sets(dice)["20x0.5"][0]
    tiny = [m | {"height": 0.1} for m in low]
    assert not any(found(tiny, marks(terrain(x, y, slope + raised(x, y, tiny)), limits))), "it found bumps of 10 cm"
    # Trees on 80% of the points: the filter has to take them out and leave the mounds.
    trees = dice.random(len(x)) < 0.8
    cloud = slope + up + np.where(trees, dice.uniform(1, 15, len(x)), 0)
    ground = separate(x, y, cloud)
    assert ground[~trees].mean() > 0.95, "the filter lost the ground"
    assert ground[trees].mean() < 0.05, "the filter kept the trees"
    assert np.mean(found(mounds, marks(terrain(x[ground], y[ground], cloud[ground]), limits))) > 0.9
    # No point reaches the ground, and the plants start at a different height
    # every 8 m: it has to do badly.
    patch = dice.uniform(0, 6, (63, 63))[(y // 8).astype(int), (x // 8).astype(int)]
    blind = slope + up + patch + dice.uniform(0, 9, len(x))
    ground = separate(x, y, blind)
    assert np.mean(found(mounds, marks(terrain(x[ground], y[ground], blind[ground]), limits))) < 0.5
    # Two tiles with different numbers: each cover must give its own.
    fake = [{"cover": ["trees", "open"]} | {k: [1.0 + n, 10.0 + n] for k in STATS} for n in range(2)]
    assert list(gather(fake, "trees")["slope"]) == [1, 2] and list(gather(fake, "open")["slope"]) == [10, 11]
    print("The test is right in the known cases, and it fails when it has to.")
    return 0


def main() -> int:
    names = [t[0] for t in chosen()]
    if "--one" in sys.argv:
        r = run((names[0], 1.0, sys.argv[-1]))
        summary([r | {"cover": (list(COVERS[:3]) * 9)[:25], "km2": dict.fromkeys(COVERS, 1)}])
        print({k: r["cover"].count(k) for k in set(r["cover"])}, f"{r['seconds']:.0f} s")
        return 0
    tasks = [(n, s, w) for w in ("again", "given") for s in SHARES for n in names]
    if STRICT:
        tasks = [(n, 1.0, "given") for n in names]
    with ProcessPoolExecutor(WORKERS) as pool:
        runs = list(pool.map(run, tasks))
    out = summary(runs)
    RESULT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    task = {"download": download, "check": check}.get(sys.argv[1] if len(sys.argv) > 1 else "", main)
    sys.exit(task())
