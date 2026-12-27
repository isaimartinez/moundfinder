"""Measure the point cloud of Stonehenge: what is in it, and how dense it is.

It answers four questions of phase 1:

1. How many points per square metre are there, and how many are ground?
2. How much of the sheet has no ground point at all, at each cell size?
3. Did the filter that separates the ground remove the known barrows?
4. How many of them rise above what is around, compared with random places?

Run it with the project environment:

    .venv/bin/python scripts/measure_density.py
"""

import csv
import json
import struct
import sys
import zipfile
from pathlib import Path

import laspy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datos" / "stonehenge"
CLOUD = DATA / "point_cloud_SU14sw.zip"
OUT = DATA / "density.json"
WEST, SOUTH, SIZE = 410_000, 140_000, 5_000
GROUND, NOISE = 2, (7, 18)
CELLS = (1, 2, 5)
# A place "shows" when its core is this much higher than its ring, in metres.
SHOWS = 0.3
RANDOM_PLACES = 5_000


def clouds() -> list[Path]:
    """Unpack the .laz files once, by their name only."""
    folder = DATA / "laz"
    folder.mkdir(exist_ok=True)
    found = []
    with zipfile.ZipFile(CLOUD) as archive:
        for item in archive.infolist():
            if not item.filename.lower().endswith((".laz", ".las")):
                continue
            path = folder / Path(item.filename).name
            if not path.exists() or path.stat().st_size != item.file_size:
                with archive.open(item) as source, path.open("wb") as target:
                    while block := source.read(1 << 22):
                        target.write(block)
            found.append(path)
    if not found:
        raise SystemExit("There is no point cloud in the file")
    return found


def coordinate_codes(records: list) -> dict | str:
    """EPSG codes written in the file: 3072 is the map grid, 4096 the height."""
    for record in records:
        if record.record_id == 34735:
            keys = struct.unpack(f"<{len(record.record_data_bytes()) // 2}H", record.record_data_bytes())
            found = {keys[i]: keys[i + 3] for i in range(4, len(keys) - 3, 4)}
            return {"grid": found.get(3072), "height": found.get(4096)}
    return "not written in the file"


def look(ground, every, height, cx: float, cy: float, width: float) -> dict:
    """Compare a circle with the ring around it.

    rise_m is the mean height of the core of the circle over the ring. It is
    None when one of them has no ground point.
    """
    radius = width / 2
    reach = int(radius * 2 + 12)
    top, left = max(0, int(cy) - reach), max(0, int(cx) - reach)
    box = (slice(top, int(cy) + reach + 1), slice(left, int(cx) + reach + 1))
    g, e, z = ground[box], every[box], height[box]
    y, x = np.mgrid[top : top + g.shape[0], left : left + g.shape[1]] + 0.5
    far = np.hypot(x - cx, y - cy)
    inner, core = far <= max(radius, 1), far <= max(radius / 2, 1.5)
    ring = (far > radius * 1.5 + 3) & (far <= radius * 2 + 10)
    empty = not g[core].sum() or not g[ring].sum()
    return {
        "ground_per_m2": float(g[inner].mean()),
        "ground_share": float(g[inner].sum() / max(1, e[inner].sum())),
        "ground_share_around": float(g[ring].sum() / max(1, e[ring].sum())),
        "rise_m": None if empty else float(z[core].sum() / g[core].sum() - z[ring].sum() / g[ring].sum()),
    }


def shows(rise: float | None) -> bool:
    return rise is not None and rise > SHOWS


def main() -> int:
    ground = np.zeros((SIZE, SIZE), np.uint16)
    every = np.zeros((SIZE, SIZE), np.uint16)
    height = np.zeros((SIZE, SIZE), np.float64)
    classes = np.zeros(256, np.int64)
    returns = np.zeros(16, np.int64)
    outside = total = 0
    files = []

    for path in clouds():
        with laspy.open(path) as reader:
            head = reader.header
            files.append(
                {
                    "name": path.name,
                    "points": head.point_count,
                    "version": str(head.version),
                    "scale_m": [float(v) for v in head.scales],
                    "crs": coordinate_codes(head.vlrs),
                    "z_m": [float(head.mins[2]), float(head.maxs[2])],
                }
            )
            for points in reader.chunk_iterator(4_000_000):
                total += len(points)
                kind = np.asarray(points.classification)
                classes += np.bincount(kind, minlength=256)
                returns += np.bincount(np.asarray(points.return_number), minlength=16)[:16]
                column = np.floor(np.asarray(points.x) - WEST).astype(np.int64)
                row = np.floor(np.asarray(points.y) - SOUTH).astype(np.int64)
                good = (column >= 0) & (column < SIZE) & (row >= 0) & (row < SIZE)
                outside += int((~good).sum())
                good &= ~np.isin(kind, NOISE)
                cell = row * SIZE + column
                every += np.bincount(cell[good], minlength=SIZE * SIZE).reshape(SIZE, SIZE).astype(np.uint16)
                soil = good & (kind == GROUND)
                ground += np.bincount(cell[soil], minlength=SIZE * SIZE).reshape(SIZE, SIZE).astype(np.uint16)
                height += np.bincount(
                    cell[soil], weights=np.asarray(points.z)[soil], minlength=SIZE * SIZE
                ).reshape(SIZE, SIZE)

    if total != sum(item["points"] for item in files):
        raise SystemExit("Fewer points were read than the file declares")
    if not ground.any():
        raise SystemExit("No point is classified as ground")

    with (ROOT / "reference" / "stonehenge_barrows.csv").open() as file:
        records = list(csv.DictReader(file))
    places = [(float(r["easting"]) - WEST, float(r["northing"]) - SOUTH) for r in records]
    known, widths = [], []
    for record, (cx, cy) in zip(records, places):
        if record["expected"] == "standing":
            widths.append(float(record["width_m"]))
            known.append({"id": record["id"], "width_m": widths[-1]} | look(ground, every, height, cx, cy, widths[-1]))

    # Control: the same measure, in random places far from every record.
    dice, chance = np.random.default_rng(7), []
    while len(chance) < RANDOM_PLACES:
        cx, cy = dice.uniform(60, SIZE - 60, 2)
        if np.hypot(*(np.array(places) - (cx, cy)).T).min() >= 80:
            chance.append(look(ground, every, height, cx, cy, widths[len(chance) % len(widths)])["rise_m"])

    result = {
        "files": files,
        "points": total,
        "outside_the_sheet": outside,
        "classes": {str(k): int(v) for k, v in enumerate(classes) if v},
        "returns": {str(k): int(v) for k, v in enumerate(returns) if v},
        "all_per_m2": float(every.mean()),
        "ground_per_m2": float(ground.mean()),
        "ground_per_m2_percentiles_5m": {},
        "empty_share": {},
        "random_places_that_show": sum(map(shows, chance)) / len(chance),
        "barrows": known,
    }
    for size in CELLS:
        blocks = ground.reshape(SIZE // size, size, SIZE // size, size).sum(axis=(1, 3))
        result["empty_share"][f"{size} m"] = float((blocks == 0).mean())
        if size == 5:
            marks = np.percentile(blocks / 25, (5, 25, 50, 75, 95))
            result["ground_per_m2_percentiles_5m"] = dict(zip(("5", "25", "50", "75", "95"), map(float, marks)))
    OUT.write_text(json.dumps(result, indent=1))

    for item in files:
        print(item)
    print(f"Points: {total:,}. Outside the sheet: {outside:,}")
    print("Classes:", result["classes"], "\nReturns:", result["returns"])
    print(f"All: {every.mean():.2f} per m2. Ground: {ground.mean():.2f} per m2")
    print("Ground per m2, in cells of 5 m:", {k: round(v, 2) for k, v in result["ground_per_m2_percentiles_5m"].items()})
    print("Cells with no ground:", {k: f"{v:.1%}" for k, v in result["empty_share"].items()})
    shares = np.array([[b["ground_share"], b["ground_share_around"], b["ground_per_m2"]] for b in known])
    print(f"{len(known)} standing barrows. Ground per m2 on them, middle: {np.median(shares[:, 2]):.2f}")
    print(f"Share of points kept as ground, middle: {np.median(shares[:, 0]):.0%} on them, {np.median(shares[:, 1]):.0%} around")
    print("Barrows where the filter kept less than half than around:", [b["id"] for b in known if b["ground_share"] < b["ground_share_around"] / 2])
    print(f"Core over {SHOWS} m above its ring: {sum(shows(b['rise_m']) for b in known)} of {len(known)} barrows")
    print(f"The same, in {len(chance)} random places: {result['random_places_that_show']:.1%}")
    for low, high in ((0, 10), (10, 20), (20, 30), (30, 999)):
        group = [b for b in known if low <= b["width_m"] < high]
        print(f"  {low} to {high} m wide: {sum(shows(b['rise_m']) for b in group)} of {len(group)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
