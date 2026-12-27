"""Draw the views, the cross sections and the result, and write reporte/index.html.

The four views only have the south half, where the detector was adjusted. The
north half is drawn once it has been measured, and only with the barrows of the
official lists. The false marks are never drawn: their place stays in privado/.

    .venv/bin/python scripts/build_report.py
"""

import csv
import json
import sys
from pathlib import Path
from string import Template

import laspy
import numpy as np
import rasterio
from PIL import Image
from rasterio.windows import Window
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datos" / "stonehenge"
REPORT = ROOT / "reporte"
WEST, SOUTH, EAST, SPLIT, TOP = 410_000, 140_000, 415_000, 142_000, 145_000
MARGIN = 100  # metres around the half, so its edges are well calculated
SIDE = 600  # metres
EDGE = 25  # also mark the barrows that enter a square from outside
# The three squares with the most standing barrows of the south half.
ZONES = [
    ("Normanton Down", 411_650, 140_750),
    ("Lake", 410_750, 140_050),
    ("Winterbourne Stoke", 410_050, 141_400),
]
SMOOTH = 20  # metres. The local relief is the terrain minus this smoothing
SKY_REACH, SKY_WAYS = 20, 16
# One missed barrow for each cause, with what is seen in it.
EXAMPLES = {
    "858720": "Chicos: tres en fila, claros a la vista, pero de menos de 10 m a media altura.",
    "219489": "Alargado: es un túmulo largo, y el detector busca formas redondas.",
    "219708": "Dañado: le falta un pedazo y ya no cuenta como redondo.",
    "219438": "Cortado: un camino hundido le quitó un lado.",
    "219444": "Aplanado: en el terreno ya no queda nada.",
}
SECTION, STRIP = 60, 1  # half length and half width of a cross section


def shift(a: np.ndarray, down: int, right: int) -> np.ndarray:
    """Move the array, repeating its edge."""
    rows = np.clip(np.arange(a.shape[0]) + down, 0, a.shape[0] - 1)
    columns = np.clip(np.arange(a.shape[1]) + right, 0, a.shape[1] - 1)
    return a[rows][:, columns]


def slope_and_light(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Slope in degrees, and shade with light from four directions.

    The four lights come from the southwest to the north. Each one weighs more
    on the sides that it only grazes, where it shows more shape. Equal lights
    all around were tried first: they cancel, and the steepest sides turn black.
    """
    down, east = np.gradient(z)
    slope = np.arctan(np.hypot(down, east))
    facing = np.arctan2(-east, down)  # compass direction that the side looks at
    steep = np.arctan(2 * np.tan(slope))  # twice as steep, so low mounds can be seen
    height, light = np.radians(45), np.zeros_like(z)
    for way in np.radians((225, 270, 315, 360)):
        shade = np.sin(height) * np.cos(steep) + np.cos(height) * np.sin(steep) * np.cos(way - facing)
        light += np.sin(facing - way) ** 2 * np.clip(shade, 0, 1)
    return np.degrees(slope), light / 2


def sky_view(z: np.ndarray) -> np.ndarray:
    """Share of the sky that is seen from each cell, from 0 to 1."""
    hidden = np.zeros_like(z)
    for way in np.arange(SKY_WAYS) * 2 * np.pi / SKY_WAYS:
        steepest = np.zeros_like(z)
        for far in (1, 2, 3, 4, 6, 8, 10, 13, 16, SKY_REACH):
            down, right = round(-np.cos(way) * far), round(np.sin(way) * far)
            steepest = np.maximum(steepest, (shift(z, down, right) - z) / np.hypot(down, right))
        hidden += steepest / np.sqrt(1 + steepest**2)
    return 1 - hidden / SKY_WAYS


def ramp(a: np.ndarray, low: float, high: float, colors: list[str]) -> np.ndarray:
    stops = np.array([[int(c[i : i + 2], 16) for i in (1, 3, 5)] for c in colors], float)
    place = np.clip((a - low) / (high - low), 0, 1) * (len(stops) - 1)
    return np.stack([np.interp(place, range(len(stops)), stops[:, k]) for k in range(3)], -1).astype(np.uint8)


GRAY = ["#000000", "#ffffff"]
RELIEF = ["#0e3d7e", "#338ced", "#efefef", "#eb6263", "#8f1d1e"]
STEEP = ["#ffffff", "#b6d5f8", "#519ced", "#1757ac", "#0b2a57"]


def save(pixels: np.ndarray, name: str, width: int) -> None:
    image = Image.fromarray(pixels)
    size = (width, round(width * image.height / image.width))
    image.resize(size, Image.Resampling.LANCZOS).save(REPORT / "img" / name, quality=88, optimize=True)


def choose_sections(records: list[dict]) -> list[dict]:
    """The highest barrow, the middle one, and the lowest of 10 m or more."""
    rises = {b["id"]: b["rise_m"] for b in json.loads((DATA / "density.json").read_text())["barrows"]}
    known = [r | {"rise": rises[r["id"]]} for r in records if rises.get(r["id"]) is not None]
    known.sort(key=lambda r: -r["rise"])
    wide = [r for r in known if float(r["width_m"]) >= 10]
    return [known[0], known[len(known) // 2], wide[-1]]


def cut(barrow: dict, terrain: np.ndarray) -> dict:
    """Points and terrain in a line from west to east over the centre."""
    cx, cy = float(barrow["easting"]), float(barrow["northing"])
    ground, other = [], []
    for path in sorted((DATA / "laz").glob("*.laz")):
        with laspy.open(path) as reader:
            for points in reader.chunk_iterator(8_000_000):
                y = np.asarray(points.y)
                near = np.abs(y - cy) <= STRIP
                x = np.asarray(points.x[near])
                keep = np.abs(x - cx) <= SECTION
                z, kind = np.asarray(points.z[near])[keep], np.asarray(points.classification[near])[keep]
                pairs = np.column_stack([x[keep] - cx, z]).round(2)
                ground += pairs[kind == 2].tolist()
                other += pairs[(kind != 2) & (kind != 7)].tolist()
    columns = np.arange(int(cx) - SECTION, int(cx) + SECTION + 1)
    columns = columns[(columns >= WEST) & (columns < EAST)]
    line = terrain[int(TOP - cy), columns - WEST]
    return {
        "id": barrow["id"],
        "width": float(barrow["width_m"]),
        "rise": round(barrow["rise"], 2),
        "ground": ground,
        "other": other,
        "line": [[round(c + 0.5 - cx, 2), round(float(v), 2)] for c, v in zip(columns, line)],
    }


def result(records: list[dict], relief: np.ndarray) -> dict:
    """The barrows of the north half, found and missed, and a few of the missed."""
    out = json.loads((ROOT / "reference" / "result.json").read_text())
    said = f"encontró {out['found']} de {out['barrows']} y marcó {out['false']} falsos"
    if said not in (ROOT / "scripts" / "report.template.html").read_text():
        raise SystemExit("The text of the report does not say what the result says")
    north = {r["id"]: r for r in records if r["half"] == "measure" and r["expected"] == "standing"}
    marks = [
        {
            "x": round(float(r["easting"]) - WEST),
            "y": round(TOP - float(r["northing"])),
            "w": float(r["width_m"]),
            "found": key in out["found_ids"],
        }
        for key, r in north.items()
    ]
    pixels = ramp(relief, -1, 1, RELIEF)
    save(pixels, "norte_relieve.jpg", 2500)
    for key in EXAMPLES:
        if key not in out["missed_because"]:
            raise SystemExit(f"{key} is not a missed barrow any more. Choose the examples again")
        row, column = int(TOP - float(north[key]["northing"])), int(float(north[key]["easting"]) - WEST)
        save(pixels[row - 40 : row + 40, column - 40 : column + 40], f"perdido_{key}.jpg", 400)
    return {"marks": marks, "examples": EXAMPLES}


def forest_words() -> list[str]:
    """What the report has to say about the test under trees."""
    first, second = (json.loads((ROOT / "reference" / f"forest_result{end}.json").read_text())["levels"][0]["cover"]
                     for end in ("", "_2"))

    def percent(pair: list[int]) -> str:
        return f"{100 * pair[0] / pair[1]:.0f}"

    said = [
        f"encontró {percent(d['trees']['tamtoc'])} de cada 100 montículos bajo los árboles"
        f" y {percent(d['open']['tamtoc'])} de cada 100 en campo abierto"
        for d in (first, second)
    ]
    said.append(f"bajo árboles puso {second['trees']['marks_with_no_mound_per_km2']} marcas por km² donde yo no puse nada,"
                f" y el anterior {first['trees']['marks_with_no_mound_per_km2']}.")
    for width, height in ((12, 1), (12, 2), (20, 0.5), (20, 1), (20, 2), (30, 0.5), (30, 1)):
        size = f"{width}x{float(height)}"
        said.append(f"<td>{width} m de ancho y {height} m de alto</td>"
                    + "".join(f"<td>{percent(d[cover]['round'][size])} %</td>" for cover in ("trees", "open") for d in (first, second)))
    return said


def exam_words() -> list[str]:
    """What the report has to say about the final test."""
    exam = json.loads((ROOT / "reference" / "exam_result.json").read_text())
    after = json.loads((ROOT / "reference" / "exam_after.json").read_text())
    total, sheets = exam["total"], exam["sheets"]
    first, second = total["first"], total["second"]
    said = [
        f"encontró {second['found']} de {total['barrows']} y marcó {second['false']} falsos, {second['false_per_km2']} por km².",
        f"<th>{total['barrows']} túmulos en {total['km2']:.1f} km²</th>",
        f"<td>{first['found']}</td><td>{second['found']}</td>",
        f"<td>{first['false']}, {first['false_per_km2']} por km²</td><td><b>{second['false']}, {second['false_per_km2']} por km²</b></td>",
        f"De los {after['missed_by_the_second']} que se le fueron, {after['missed_that_rise_less_than_0.3_m']} no sobresalen",
        f"{after['found_by_both']} de los {second['found']} coinciden",
        f"marcó {sheets['SU14se']['second']['false']} en una carta y {sheets['SU14ne']['second']['false']} en la otra",
    ]
    for width, name in (("0-10", "Menos de 10 m de ancho"), ("10-20", "10 a 20 m"), ("20-30", "20 a 30 m"), ("30-999", "30 m o más")):
        cells = ""
        for way in ("first", "second"):
            found, of = np.sum([s[way]["found_by_width"][width] for s in sheets.values()], axis=0)
            cells += f"<td>{found} de {of}</td>"
        said.append(f"<td>{name}</td>{cells}")
    return said


def main() -> int:
    (REPORT / "img").mkdir(parents=True, exist_ok=True)
    with (ROOT / "reference" / "stonehenge_barrows.csv").open() as file:
        everything = list(csv.DictReader(file))
    records = [r for r in everything if r["half"] == "adjust"]
    with rasterio.open(DATA / "terrain_1m.tif") as file:
        first = TOP - SPLIT - MARGIN
        z = file.read(1, window=Window(0, first, EAST - WEST, file.height - first)).astype(np.float64)
        whole = file.read(1)

    slope, light = slope_and_light(z)
    relief = z - gaussian_filter(z, SMOOTH, mode="nearest")
    sky = sky_view(z)
    low, high = np.percentile(light, (0.2, 99.8))
    dark = np.percentile(sky, 1)
    views = {
        "luz": ramp(light, low, high, GRAY),
        "relieve": ramp(relief, -1, 1, RELIEF),
        "cielo": ramp(sky, dark, 1, GRAY),
        "pendiente": ramp(slope, 0, 20, STEEP),
    }
    save(views["relieve"][MARGIN:], "sur_relieve.jpg", 2500)

    zones = []
    for index, (name, west, south) in enumerate(ZONES):
        top = SPLIT + MARGIN - (south + SIDE)
        for view, pixels in views.items():
            part = pixels[top : top + SIDE, west - WEST : west - WEST + SIDE]
            save(part, f"zona{index + 1}_{view}.jpg", 1200)
        zones.append(
            {
                "name": name,
                "x": west - WEST,
                "y": SPLIT - south - SIDE,
                "marks": [
                    {
                        "x": round(float(r["easting"]) - west, 1),
                        "y": round(south + SIDE - float(r["northing"]), 1),
                        "w": float(r["width_m"] or 12),
                        "standing": r["expected"] == "standing",
                    }
                    for r in records
                    if -EDGE <= float(r["easting"]) - west < SIDE + EDGE
                    and -EDGE <= float(r["northing"]) - south < SIDE + EDGE
                ],
            }
        )

    sections = [cut(b, whole) for b in choose_sections([r for r in records if r["expected"] == "standing"])]
    for section in sections:
        if not section["ground"]:
            raise SystemExit(f"{section['id']}: a cross section with no ground points")
    high = whole.astype(np.float64)
    high = (high - gaussian_filter(high, SMOOTH, mode="nearest"))[: TOP - SPLIT]
    text = (ROOT / "scripts" / "report.template.html").read_text()
    flight = json.loads((ROOT / "reference" / "flight_plan.json").read_text())["plan"]
    largest = flight["areas"]["largest published"]
    for said in (
        f"<td>{flight['height_m']} m y {flight['speed_m_s']} m/s</td>",
        f"<td>{flight['between_lines_m']} m</td>",
        f"<td>{flight['ground_per_m2_worst_cover']:.0f}</td>",
        f"<td>{largest['hours_in_the_air']} horas, {largest['batteries']} baterías</td>",
        f"desde al menos {largest['takeoff_places']} lugares",
        *forest_words(),
        *exam_words(),
    ):
        if said not in text:
            raise SystemExit(f"The report does not say what the results have: {said}")
    page = Template(text)
    density = json.loads((ROOT / "reference" / "density_result.json").read_text())["levels"]
    data = json.dumps({"zones": zones, "sections": sections, "side": SIDE, "result": result(everything, high), "density": density}, separators=(",", ":"))
    (REPORT / "index.html").write_text(page.substitute(data=data))
    for zone in zones:
        print(zone["name"], sum(m["standing"] for m in zone["marks"]), "standing of", len(zone["marks"]))
    for s in sections:
        print("Section", s["id"], f"{s['width']} m wide, rises {s['rise']} m,", len(s["ground"]), "ground,", len(s["other"]), "other")
    print(f"Relief from {relief.min():.1f} to {relief.max():.1f} m. Sky, 1 in 100 below {dark:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
