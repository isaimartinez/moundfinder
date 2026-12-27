"""The final test of both detectors, on sheets that nobody has looked at.

Everything is frozen before the LiDAR of these sheets is downloaded: the two
detectors, the reference and the way to count. The rule is number 39 in
docs/decisions.md. It is measured once.

    .venv/bin/python scripts/exam.py rehearse    the sheet of Stonehenge, already
                                                 known: it has to give what is in git
    .venv/bin/python scripts/exam.py reference   the official lists, with no LiDAR
    .venv/bin/python scripts/exam.py download    the LiDAR of the two sheets
    .venv/bin/python scripts/exam.py measure     once
    .venv/bin/python scripts/exam.py after       what was looked at after the result
"""

import csv
import json
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import rasterio

import better
import build_reference
import build_terrain
import detect
import download_stonehenge

ROOT = Path(__file__).resolve().parent.parent
RESULT = ROOT / "reference" / "exam_result.json"
AFTER = ROOT / "reference" / "exam_after.json"
SIDE = 5_000
# West and south corner, and the name of the file of the National LIDAR Programme.
SHEETS = {"SU14se": (415_000, 140_000, "SU1540"), "SU14ne": (415_000, 145_000, "SU1545")}
REHEARSAL = {"SU14sw": (410_000, 140_000, "SU1040")}
# A candidate needs ground all around it, so nothing can be marked at the edge.
EDGE = 60


def set_up(name: str) -> tuple[int, int]:
    """Point the scripts of Stonehenge at another sheet, with nothing else changed."""
    west, south, _ = (SHEETS | REHEARSAL)[name]
    data = ROOT / "datos" / ("stonehenge" if name in REHEARSAL else name)
    for module in (build_reference, build_terrain, detect):
        module.DATA = data
    build_reference.WEST, build_reference.SOUTH = west, south
    build_reference.EAST, build_reference.NORTH = west + SIDE, south + SIDE
    build_terrain.WEST, build_terrain.NORTH = west, south + SIDE
    build_terrain.OUT = data / ("rehearsal_1m.tif" if name in REHEARSAL else "terrain_1m.tif")
    detect.WEST, detect.EAST, detect.SOUTH, detect.TOP = west, west + SIDE, south, south + SIDE
    detect.HALVES = {"whole": (south, south + SIDE)}
    if name in SHEETS:
        detect.BARROWS = ROOT / "reference" / f"exam_{name}.csv"
    return west, south


def lists(name: str) -> str:
    set_up(name)
    rows = [r | {"half": "whole"} for r in build_reference.build()]
    path = ROOT / "reference" / f"exam_{name}.csv"
    if name in REHEARSAL:
        with detect.BARROWS.open() as file:
            old = [r | {"half": "whole"} for r in csv.DictReader(file)]
        same = [{k: str(v) for k, v in r.items()} for r in rows] == old
        return f"{name}: the list is {'the same' if same else 'NOT THE SAME'} as the one in git"
    path.write_text(build_reference.as_csv(rows))
    standing = [r for r in rows if r["expected"] == "standing"]
    return f"{name}: {len(rows)} records, {len(standing)} standing"


def cloud(name: str) -> str:
    set_up(name)
    data = detect.DATA
    download_stonehenge.URL = download_stonehenge.URL.rsplit("/", 1)[0] + "/" + SHEETS[name][2]
    download_stonehenge.OUT = data / f"point_cloud_{name}.zip"
    if download_stonehenge.main():
        raise SystemExit(f"{name}: it could not be downloaded")
    with zipfile.ZipFile(download_stonehenge.OUT) as archive:
        for item in archive.namelist():
            if item.lower().endswith(".laz"):
                (data / "laz").mkdir(exist_ok=True)
                (data / "laz" / Path(item).name).write_bytes(archive.read(item))
    build_terrain.main()
    return name


def count(judged: list[dict], known: list[dict]) -> dict:
    hits = {c["record"] for c in judged if c["on"] == "standing"} & {b["id"] for b in known}
    widths = {}
    for low, high in ((0, 10), (10, 20), (20, 30), (30, 999)):
        group = [b["id"] for b in known if low <= float(b["width_m"]) < high]
        widths[f"{low}-{high}"] = [len(hits & set(group)), len(group)]
    return {"found": len(hits), "false": sum(c["on"] == "nothing" for c in judged), "found_by_width": widths}


def one(name: str) -> dict:
    west, south = set_up(name)
    if name in REHEARSAL:
        build_terrain.main()

    def well_inside(x: float, y: float) -> bool:
        return west + EDGE <= x < west + SIDE - EDGE and south + EDGE <= y < south + SIDE - EDGE

    with rasterio.open(build_terrain.OUT) as file:
        z = file.read(1).astype(np.float64)
    known = [b for b in detect.barrows() if well_inside(float(b["easting"]), float(b["northing"]))]
    found = detect.find(z)
    limits, model = json.loads(detect.LIMITS.read_text())["limits"], json.loads(better.MODEL.read_text())
    out = {"barrows": len(known), "left_out_at_the_edge": len(detect.barrows()) - len(known),
           "km2": round((SIDE - 2 * EDGE) ** 2 / 1e6, 2)}
    for way, marks in (("first", [c for c in found if detect.passes(c, limits)]), ("second", better.marks(z, model, found))):
        places = [c | {"x": west + c["column"] + 0.5, "y": south + SIDE - c["row"] - 0.5} for c in marks]
        judged = detect.judge([c for c in places if well_inside(c["x"], c["y"])], "whole")
        out[way] = count(judged, known)
        private = ROOT / "privado" / name
        private.mkdir(parents=True, exist_ok=True)
        (private / f"{way}.json").write_text(json.dumps(judged))
    return out


def look_back(name: str) -> dict:
    """Which barrows each detector finds, how high they are, and all the points."""
    west, south = set_up(name)
    with rasterio.open(build_terrain.OUT) as file:
        z = file.read(1).astype(np.float64)
    low, high = west + EDGE, west + SIDE - EDGE
    known = {b["id"] for b in detect.barrows() if low <= float(b["easting"]) < high
             and south + EDGE <= float(b["northing"]) < south + SIDE - EDGE}

    def judged(places: list[dict]) -> list[dict]:
        put = [c | {"x": west + c["column"] + 0.5, "y": south + SIDE - c["row"] - 0.5} for c in places]
        return detect.judge([c for c in put if low <= c["x"] < high and south + EDGE <= c["y"] < south + SIDE - EDGE], "whole")

    found = detect.find(z)
    limits, model = json.loads(detect.LIMITS.read_text())["limits"], json.loads(better.MODEL.read_text())
    every = judged(found)
    rated = judged(better.marks(z, model | {"limit": -np.inf}, found))
    return {
        "known": known,
        "first": {c["record"] for c in every if detect.passes(c, limits)} & known,
        "second": {c["record"] for c in rated if c["points"] >= model["limit"]} & known,
        "height": {i: max([c["height_m"] for c in every if c["record"] == i], default=0.0) for i in known},
        "rated": [(c["points"], c["on"], c["record"]) for c in rated if c["on"] != "other"],
    }


def after() -> int:
    """Looked at after the result, so it explains it and does not change it."""
    with ProcessPoolExecutor() as pool:
        sheets = list(pool.map(look_back, SHEETS))
    flat = {i for s in sheets for i in s["known"] if s["height"][i] < 0.3}
    missed = {i for s in sheets for i in s["known"] - s["second"]}
    hits, false, by_false = set(), 0, {}
    known = set().union(*(s["known"] for s in sheets))
    for _, on, record in sorted((r for s in sheets for r in s["rated"]), reverse=True):
        if on == "nothing":
            by_false.setdefault(false, len(hits))
            false += 1
        elif record in known:
            hits.add(record)
    out = {
        "found_by_both": sum(len(s["first"] & s["second"]) for s in sheets),
        "only_the_first": sum(len(s["first"] - s["second"]) for s in sheets),
        "only_the_second": sum(len(s["second"] - s["first"]) for s in sheets),
        "rise_less_than_0.3_m": len(flat),
        "missed_by_the_second": len(missed),
        "missed_that_rise_less_than_0.3_m": len(missed & flat),
        "second_found_by_false_marks": {str(n): by_false[n] for n in (20, 46, 92)},
    }
    AFTER.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return 0


def rehearse() -> int:
    print(lists("SU14sw"))
    r = one("SU14sw")
    print(json.dumps(r))
    # The first detector on the whole sheet has to give what git says for the
    # two halves together, except at the edge.
    with rasterio.open(detect.DATA / "terrain_1m.tif") as a, rasterio.open(build_terrain.OUT) as b:
        print("The terrain is", "the same" if (a.read(1) == b.read(1)).all() else "NOT THE SAME")
    return 0


def measure() -> int:
    if RESULT.exists() and "--again" not in sys.argv:
        print("It has already been measured. Use --again to repeat it with nothing changed.")
        return 1
    with ProcessPoolExecutor() as pool:
        sheets = dict(zip(SHEETS, pool.map(one, SHEETS)))
    total = {"barrows": sum(s["barrows"] for s in sheets.values()), "km2": round(sum(s["km2"] for s in sheets.values()), 2)}
    for way in ("first", "second"):
        hits, false = (sum(s[way][k] for s in sheets.values()) for k in ("found", "false"))
        total[way] = {"found": hits, "found_percent": round(100 * hits / total["barrows"], 1),
                      "false": false, "false_per_km2": round(false / total["km2"], 2)}
    a, b = total["first"], total["second"]
    total["second_is_better"] = b["found"] > a["found"] and b["false"] <= a["false"]
    RESULT.write_text(json.dumps({"total": total, "sheets": sheets}, indent=1) + "\n")
    print(json.dumps(total, indent=1))
    return 0


if __name__ == "__main__":
    task = sys.argv[1] if len(sys.argv) > 1 else ""
    if task in ("reference", "download"):
        for sheet in SHEETS:
            print((lists if task == "reference" else cloud)(sheet))
        sys.exit(0)
    sys.exit({"rehearse": rehearse, "measure": measure, "after": after}[task]() if task in ("rehearse", "measure", "after") else __doc__)
