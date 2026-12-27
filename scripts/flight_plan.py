"""Calculate a LiDAR flight over Tamtoc, on paper. Nothing here flies.

It answers three things: how many ground points per m² the flight would give,
how long it takes, and if it stays inside the numbers of NOM-107. Permits are
not a number, and they come first: docs/flight-plan.md.

    python3 scripts/flight_plan.py            calculate and write the result
    python3 scripts/flight_plan.py --check    test it, and compare with the file

It is a calculation on flat ground. It was not compared with a real flight.
"""

import json
import sys
from math import asin, atan2, ceil, cos, pi, radians, sin, sqrt, tan
from pathlib import Path

RESULT = Path(__file__).resolve().parent.parent / "reference" / "flight_plan.json"

# Read in a source. All of them are in docs/sources.md.
NEEDED = 0.5  # ground points per m², from phase 4
AREAS = {"smallest published": 133, "largest published": 175}  # hectares
PULSES, FIELD = 240_000, 70  # Zenmuse L2: pulses per second, degrees to the sides
GROUND_WORST, GROUND_BEST = 0.04, 0.174  # share of ground points, Chiapas
MAX_HEIGHT, MAX_DISTANCE = 122, 457  # metres, NOM-107 6.2.1
AIRPORT_CIRCLE = 9.2  # km, NOM-107 4.10.1
AIRPORT = (22 + 2 / 60 + 18.54 / 3600, -(98 + 48 / 60 + 28.61 / 3600))  # NOM-107
SITE = (21.9246, -98.8138)  # centre of Tamtoc in OpenStreetMap, open to the public
SITE_RADIUS = 1.0  # km, more than any point of that outline

# Chosen for this plan. The first two are the ones of the flight in Chiapas.
HEIGHT, SPEED, OVERLAP, WAYS = 80, 10, 0.5, 2
MARGIN = 10  # the plan has to give ten times what is needed, in the worst cover
# Assumed, with no source. The person who flies has to correct them.
TURN, USEFUL_BATTERY = 15, 25  # seconds for each turn, minutes for each battery


def swath(height: float, field: float = FIELD) -> float:
    """Width of ground that one line sees."""
    return 2 * height * tan(radians(field / 2))


def lowest_density(height: float, speed: float, spacing: float, pulses: float = PULSES) -> float:
    """Pulses per m² in the worst place between two lines, flying one way.

    The pulses leave at equal angles, so there are fewer of them at the edges.
    """
    half = radians(FIELD / 2)
    along = pulses / speed / (2 * half) / height

    def at(x: float) -> float:
        reach = ceil(swath(height) / spacing) + 1
        angles = (atan2(x - i * spacing, height) for i in range(-reach, reach + 1))
        return sum(along * cos(a) ** 2 for a in angles if abs(a) <= half)

    return min(at(spacing * i / 200) for i in range(200))


def kilometres(a: tuple, b: tuple) -> float:
    p = pi / 180
    h = sin((b[0] - a[0]) * p / 2) ** 2
    h += cos(a[0] * p) * cos(b[0] * p) * sin((b[1] - a[1]) * p / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def plan(height=HEIGHT, speed=SPEED, overlap=OVERLAP, ways=WAYS, pulses=PULSES,
         distance=MAX_DISTANCE, site=SITE) -> dict:
    spacing = swath(height) * (1 - overlap)
    mean = pulses / (speed * spacing) * ways
    lowest = lowest_density(height, speed, spacing, pulses) * ways
    side = distance * sqrt(2)  # the largest square inside the allowed circle
    lines = ceil(side / spacing) + 1
    minutes = ways * lines * (side / speed + TURN) / 60
    airport = kilometres(site, AIRPORT) - SITE_RADIUS
    problems = []
    if height > MAX_HEIGHT:
        problems.append("higher than NOM-107 allows")
    if distance > MAX_DISTANCE:
        problems.append("farther from the pilot than NOM-107 allows")
    if airport < AIRPORT_CIRCLE:
        problems.append("inside the circle of the airport of Tamuín")
    if lowest * GROUND_WORST < NEEDED * MARGIN:
        problems.append("not enough ground points under the worst cover")
    areas = {}
    for name, hectares in AREAS.items():
        stations = ceil(hectares * 10_000 / side**2)
        areas[name] = {
            "hectares": hectares,
            "takeoff_places": stations,
            "hours_in_the_air": round(stations * minutes / 60, 1),
            "batteries": stations * ceil(minutes / USEFUL_BATTERY),
        }
    return {
        "height_m": height,
        "speed_m_s": speed,
        "swath_m": round(swath(height)),
        "between_lines_m": round(spacing),
        "ways": ways,
        "pulses_per_m2_mean": round(mean),
        "pulses_per_m2_lowest": round(lowest),
        "ground_per_m2_worst_cover": round(lowest * GROUND_WORST, 1),
        "ground_per_m2_best_cover": round(lowest * GROUND_BEST, 1),
        "ground_share_that_still_works_percent": round(NEEDED / lowest * 100, 2),
        "square_from_one_place_m": round(side),
        "minutes_for_each_place": round(minutes),
        "km_to_the_airport_at_least": round(airport, 1),
        "areas": areas,
        "problems": problems,
    }


def check() -> None:
    """Known answers, and plans that have to be refused."""
    assert abs(swath(100, 90) - 200) < 1e-9, "a field of 90 degrees sees twice the height"
    assert abs(kilometres((0, 0), (1, 0)) - 111.19) < 0.01, "one degree of latitude"
    # Count the pulses across one line: together they have to be all of them.
    half, height, steps = radians(FIELD / 2), 80, 100_000
    width = swath(height)
    along = PULSES / 10 / (2 * half) / height
    xs = (-width / 2 + width * (i + 0.5) / steps for i in range(steps))
    total = sum(along * cos(atan2(x, height)) ** 2 for x in xs) * width / steps
    assert abs(total - PULSES / 10) < 1, "pulses were lost"
    good = plan()
    assert good["pulses_per_m2_lowest"] <= good["pulses_per_m2_mean"]
    assert not good["problems"], good["problems"]
    bad = {
        "higher": plan(height=130),
        "farther": plan(distance=600),
        "airport": plan(site=(22.0, -98.81)),
        "ground": plan(pulses=2_400),
    }
    for word, result in bad.items():
        assert any(word in p for p in result["problems"]), f"a bad plan passed: {word}"
    print(f"The calculation is right in the known cases, and {len(bad)} bad plans were refused.")


def main() -> int:
    check()
    result = {"plan": plan(), "other_heights": [plan(height=h) for h in (60, 100, 120)]}
    text = json.dumps(result, indent=1) + "\n"
    if "--check" in sys.argv:
        if RESULT.read_text() != text:
            print("flight_plan.json is not the same.")
            return 1
        print("flight_plan.json is the same.")
        return 0
    RESULT.write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
