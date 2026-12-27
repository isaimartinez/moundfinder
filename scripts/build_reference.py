"""Build the reference of known barrows around Stonehenge (sheet SU14sw).

It uses two open and official lists of Historic England, and no LiDAR:

- Aerial Investigation Mapping: one outline for each barrow, drawn in 2002.
- National Heritage List for England: the protected monuments.

The rule that decides which barrows should show was fixed before the terrain
was seen. It must not change after a detector has run.

    python3 scripts/build_reference.py           writes the reference
    python3 scripts/build_reference.py --check   compares it with the one in git
"""

import csv
import io
import json
import math
import sys
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datos" / "stonehenge"
OUT = ROOT / "reference" / "stonehenge_barrows.csv"

SERVICES = "https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/arcgis/rest/services/"
LAYERS = {
    "mapping": "HE_AIM_data/FeatureServer/0",
    "project": "HE_AIM_data/FeatureServer/2",
    "list": "National_Heritage_List_for_England_NHLE_v02_VIEW/FeatureServer/6",
}

# The sheet, in metres of the British National Grid.
WEST, SOUTH, EAST, NORTH = 410_000, 140_000, 415_000, 145_000
# South of this line the detector is adjusted. North of it, it is measured.
# It leaves about the same number of standing barrows on each side.
SPLIT = 142_000

MOUND_TYPES = {"BOWL BARROW", "BELL BARROW", "ROUND BARROW", "LONG BARROW", "BARROW"}
LOW_TYPES = {"DISC BARROW", "SAUCER BARROW"}
GONE = ("LEVELLED", "DESTROYED", "CONJECTURAL", "UNCERTAIN")


def load(name: str) -> list[dict]:
    """Return the features of a layer. They are downloaded only once."""
    path = DATA / f"{name}.geojson"
    if not path.exists():
        query = {
            "where": "1=1",
            "geometry": f"{WEST},{SOUTH},{EAST},{NORTH}",
            "geometryType": "esriGeometryEnvelope",
            "inSR": 27700,
            "outSR": 27700,
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "*",
            "f": "geojson",
        }
        url = f"{SERVICES}{LAYERS[name]}/query?{urllib.parse.urlencode(query)}"
        request = urllib.request.Request(url, headers={"User-Agent": "lidar-research-script/1.0"})
        with urllib.request.urlopen(request, timeout=60) as reply:
            body = reply.read()
        answer = json.loads(body)
        if not answer.get("features"):
            raise SystemExit(f"{name}: the service returned nothing")
        if answer.get("exceededTransferLimit") or (answer.get("properties") or {}).get("exceededTransferLimit"):
            raise SystemExit(f"{name}: the answer is cut, so the list would be incomplete")
        DATA.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    return json.loads(path.read_text())["features"]


def polygons(geometry: dict) -> list:
    return geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]


def area_and_centre(ring: list) -> tuple[float, float, float]:
    """Area and centre of a closed ring, measured from its first point."""
    x0, y0 = ring[0][:2]
    area = cx = cy = 0.0
    for a, b in zip(ring, ring[1:]):
        ax, ay, bx, by = a[0] - x0, a[1] - y0, b[0] - x0, b[1] - y0
        cross = ax * by - bx * ay
        area += cross / 2
        cx += (ax + bx) * cross / 6
        cy += (ay + by) * cross / 6
    if not area:
        return 0.0, x0, y0
    return abs(area), x0 + cx / area, y0 + cy / area


def inside(x: float, y: float, geometry: dict) -> bool:
    hit = False
    for polygon in polygons(geometry):
        across, up = [p[0] for p in polygon[0]], [p[1] for p in polygon[0]]
        if not (min(across) <= x <= max(across) and min(up) <= y <= max(up)):
            continue
        for ring in polygon:
            for a, b in zip(ring, ring[1:]):
                if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
                    hit = not hit
    return hit


def classify(types: set[str], evidence: str, layer: str, hole: float) -> str:
    """Say what a barrow should look like in the terrain.

    standing  drawn as a raised shape, and recorded as an earthwork
    low       disc and saucer barrows: a wide ring with little height
    hollow    pond barrows: a depression, not a mound
    doubtful  levelled, destroyed, uncertain, or drawn as a ring
    flat      only a ditch or a mark in the crops

    One more comes from build(): "listed" is protected as a barrow, and the
    mapping draws none there. Nothing says if it still stands.
    """
    barrows = {name for name in types if "BARROW" in name}
    if "POND BARROW" in barrows:
        return "hollow"
    if barrows and barrows <= LOW_TYPES:
        return "low"
    if layer != "BANK":
        return "flat"
    if any(word in evidence for word in GONE) or barrows & LOW_TYPES or not barrows & MOUND_TYPES:
        return "doubtful"
    if "EARTHWORK" not in evidence.split("\\"):
        return "flat"
    return "doubtful" if hole > 0.02 else "standing"


def build() -> list[dict]:
    project = load("project")
    corners = [(x, y) for x in (WEST + 1, EAST - 1) for y in (SOUTH + 1, NORTH - 1)]
    if not all(any(inside(x, y, area["geometry"]) for area in project) for x, y in corners):
        raise SystemExit("The mapping does not cover the whole sheet")

    protected = [f for f in load("list") if "barrow" in f["properties"]["Name"].lower()]
    drawings: dict[str, list[dict]] = {}
    for feature in load("mapping"):
        if "BARROW" in (feature["properties"]["MONUMENT_TYPE"] or ""):
            drawings.setdefault(feature["properties"]["HE_UID"], []).append(feature)

    rows = []
    for uid, features in drawings.items():
        # A barrow can have two drawings, mound and ditch. The mound is preferred.
        feature = next((f for f in features if f["properties"]["LAYER"] == "BANK"), features[0])
        shape = polygons(feature["geometry"])
        parts = [area_and_centre(p[0]) for p in shape]
        area = sum(part[0] for part in parts)
        if not area:
            raise SystemExit(f"{uid}: a drawing with no area")
        x = sum(part[0] * part[1] for part in parts) / area
        y = sum(part[0] * part[2] for part in parts) / area
        if not (WEST <= x < EAST and SOUTH <= y < NORTH):
            continue
        hole = sum(area_and_centre(ring)[0] for p in shape for ring in p[1:]) / area
        info = feature["properties"]
        entry = next((f["properties"]["ListEntry"] for f in protected if inside(x, y, f["geometry"])), "")
        rows.append(
            {
                "id": uid,
                "type": info["MONUMENT_TYPE"].replace("\\", "; ").lower(),
                "evidence": info["EVIDENCE_1"].replace("\\", "; ").lower(),
                "expected": classify(
                    set(info["MONUMENT_TYPE"].split("\\")), info["EVIDENCE_1"], info["LAYER"], hole
                ),
                "width_m": round(2 * math.sqrt(area / math.pi), 1),
                "easting": round(x, 1),
                "northing": round(y, 1),
                "half": "adjust" if y < SPLIT else "measure",
                "list_entry": entry,
            }
        )

    centres = [(row["easting"], row["northing"]) for row in rows]
    for feature in protected:
        shape = feature["geometry"]
        area, x, y = max(area_and_centre(p[0]) for p in polygons(shape))
        if not (WEST <= x < EAST and SOUTH <= y < NORTH) or any(inside(*c, shape) for c in centres):
            continue
        entry = feature["properties"]["ListEntry"]
        rows.append(
            {
                "id": f"list-{entry}",
                "type": "not mapped",
                "evidence": "",
                "expected": "listed",
                "width_m": "",
                "easting": round(x, 1),
                "northing": round(y, 1),
                "half": "adjust" if y < SPLIT else "measure",
                "list_entry": entry,
            }
        )
    return sorted(rows, key=lambda row: (row["expected"] == "listed", int(str(row["id"]).removeprefix("list-"))))


def as_csv(rows: list[dict]) -> str:
    text = io.StringIO()
    writer = csv.DictWriter(text, rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue()


def main() -> int:
    rows = build()
    text = as_csv(rows)
    if "--check" in sys.argv:
        same = OUT.exists() and OUT.read_text() == text
        print("The reference is the same." if same else "THE REFERENCE CHANGED.")
        return 0 if same else 1
    OUT.write_text(text)

    print(f"{len(rows)} records in the sheet.")
    for name, count in Counter(row["expected"] for row in rows).most_common():
        print(f"  {name:9} {count}")
    standing = [row for row in rows if row["expected"] == "standing"]
    print("Standing, by half:", dict(Counter(row["half"] for row in standing)))
    print("Standing and protected:", sum(bool(row["list_entry"]) for row in standing), "of", len(standing))
    widths = sorted(row["width_m"] for row in standing)
    print(f"Width of the standing ones: {widths[0]} to {widths[-1]} m, middle {widths[len(widths) // 2]} m")
    for limit in (10, 20, 30):
        print(f"  {limit} m or more: {sum(width >= limit for width in widths)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
