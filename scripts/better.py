"""The second detector: it weighs ten measures instead of asking six limits.

It looks at the same places as detect.py. That one drops a barrow as soon as
one limit fails. This one adds up how much each measure speaks for a mound, so a
barrow that is a bit narrow can still be clear for the rest. All the measures
come from the shape of the ground. The rule is number 38 in docs/decisions.md.

    .venv/bin/python scripts/better.py check    known answers on invented ground
    .venv/bin/python scripts/better.py adjust   compare both ways in five groups,
                                                and freeze the weights
"""

import csv
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates, uniform_filter
from scipy.optimize import minimize

import detect

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "reference" / "detector_2.json"
LOWEST = 0.15  # metres. Below this the ground itself moves as much
GROUPS, KM = 5, 1000
SOFT = 10  # how much the weights are held back, so no measure takes over
OLD_RATE = 1.1  # false marks per km2 of the first detector
STRICT = 0.8  # added to the limit, to compare both detectors with a similar number of marks
RATE = 0.6  # what the frozen limit aims at, in the squares it was not made with
MEASURES = ("height", "size", "roundness", "tilt", "uneven_ring", "rough_ring", "rough_mound", "steep_around", "round_profile", "ditch")


def ring_plane(x: np.ndarray, y: np.ndarray, level: np.ndarray) -> np.ndarray:
    """The plane with the least sum of absolute errors."""
    plane, weight = np.column_stack([x, y, np.ones(len(x))]), np.ones(len(x))
    for _ in range(8):
        tilt = np.linalg.lstsq(plane * weight[:, None], level * weight, rcond=None)[0]
        weight = 1 / np.sqrt(np.maximum(np.abs(level - plane @ tilt), 0.02))
    return tilt


def maps(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """How rough the ground is in 9 m, and how much of the 100 m around is steep."""
    # On ground that is exactly flat, the rounding can give less than zero.
    rough = np.sqrt(np.maximum(uniform_filter((z - uniform_filter(z, 5)) ** 2, 9), 0))
    steep = np.degrees(np.arctan(np.hypot(*np.gradient(z)))) > 12
    return rough, uniform_filter(steep.astype(float), 101)


def measure(z: np.ndarray, rough: np.ndarray, steep: np.ndarray, c: dict) -> list[float] | None:
    """The ten measures of one candidate, or None if it is too close to the edge."""
    radius = max(c["width_m"] * 0.65, 4)  # the foot is wider than the half height
    reach, row, column = int(radius * 2.2 + 8), c["row"], c["column"]
    if min(row, column) < reach or row + reach >= z.shape[0] or column + reach >= z.shape[1]:
        return None
    y, x = np.mgrid[-reach : reach + 1, -reach : reach + 1]
    box = z[row - reach : row + reach + 1, column - reach : column + reach + 1]
    far = np.hypot(x, y)
    ring = (far > radius * 1.3 + 1) & (far <= radius * 2 + 6)
    tilt = ring_plane(x[ring], y[ring], box[ring])
    flat = box - (tilt[0] * x + tilt[1] * y + tilt[2])
    up = np.where(far <= radius * 1.2, np.clip(flat, 0, None), 0)
    if up.sum() <= 0:
        return None
    cy, cx = (up * y).sum() / up.sum(), (up * x).sum() / up.sum()
    # The mound seen from its centre: one row for each distance, one column for
    # each of 32 directions. If it is round, a row has the same height all along.
    way, out = np.arange(0, 2 * np.pi, np.pi / 16), np.linspace(0, 1.8, 19)
    spots = [cy + np.outer(out * radius, np.sin(way)) + reach, cx + np.outer(out * radius, np.cos(way)) + reach]
    seen = map_coordinates(flat, spots, order=1, mode="nearest")
    height = max(float(np.median(seen, axis=1)[:4].mean()), 0.02)
    body, rim = seen[out <= 1.3], seen[(out >= 0.95) & (out <= 1.45)]
    lost = ((body - body.mean(axis=1, keepdims=True)) ** 2).sum() / max(((body - body.mean()) ** 2).sum(), 1e-9)
    return [
        float(np.log(max(c["height_m"], 0.02))),
        float((np.log(max(c["width_m"], 1)) - 2.9) ** 2),  # 0 at 18 m of width
        c["roundness"],
        float(np.hypot(tilt[0], tilt[1])),
        float(np.log(seen[out >= 1.2].std() / height + 0.02)),
        float(np.log(np.abs(flat[ring]).mean() + 0.01)),
        float(rough[row, column]),
        float(steep[row, column]),
        float(1 - lost),
        float(-rim.mean(axis=1).min()),
    ]


def look(z: np.ndarray, places: list[dict] | None = None) -> tuple[list[dict], np.ndarray]:
    """Every place that rises enough, with its measures."""
    rough, steep = maps(z)
    kept, rows = [], []
    for c in detect.find(z) if places is None else places:
        values = measure(z, rough, steep, c) if c["height_m"] >= LOWEST else None
        if values is not None:
            kept.append(c)
            rows.append(values)
    if not np.isfinite(rows).all():
        raise SystemExit("A measure is not a valid number")
    return kept, np.array(rows).reshape(-1, len(MEASURES))


def fit(x: np.ndarray, is_mound: np.ndarray, weight: np.ndarray) -> dict:
    """Weights of a logistic regression, each measure put on the same scale."""
    low, high = np.quantile(x, [0.01, 0.99], axis=0)
    inside = np.clip(x, low, high)
    middle, spread = inside.mean(axis=0), inside.std(axis=0) + 1e-9
    z = np.column_stack([(inside - middle) / spread, np.ones(len(x))])

    def cost(b: np.ndarray) -> tuple[float, np.ndarray]:
        u = z @ b
        p = 1 / (1 + np.exp(-np.clip(u, -40, 40)))
        held = np.r_[b[:-1], 0]
        return (weight * (np.logaddexp(0, u) - is_mound * u)).sum() + SOFT * held @ held / 2, z.T @ (weight * (p - is_mound)) + SOFT * held

    b = minimize(cost, np.zeros(z.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 500}).x
    return {"low": low.tolist(), "high": high.tolist(), "middle": middle.tolist(), "spread": spread.tolist(),
            "weights": b[:-1].tolist(), "start": float(b[-1])}


def points(model: dict, x: np.ndarray) -> np.ndarray:
    inside = np.clip(x, model["low"], model["high"])
    return (inside - model["middle"]) / np.array(model["spread"]) @ np.array(model["weights"]) + model["start"]


def marks(z: np.ndarray, model: dict, places: list[dict] | None = None) -> list[dict]:
    """What the frozen detector marks in a terrain, with its points."""
    places, x = look(z, places)
    return [c | {"points": float(p)} for c, p in zip(places, points(model, x)) if p >= model["limit"]] if places else []


def frozen() -> tuple[dict, str]:
    """The detector that a test has to use, and the end of the name of its result.

    forest.py and thin.py use the first one. With --second, they use this one,
    and with --strict, this one with a higher limit.
    """
    if "--strict" in sys.argv:
        model = json.loads(MODEL.read_text())
        return model | {"limit": model["limit"] + STRICT}, "_2_strict"
    if "--second" in sys.argv:
        return json.loads(MODEL.read_text()), "_2"
    return json.loads(detect.LIMITS.read_text())["limits"], ""


def kept(z: np.ndarray, model: dict) -> list[dict]:
    if "weights" in model:
        return marks(z, model)
    return [c for c in detect.find(z) if detect.passes(c, model)]


# From here on, how it is adjusted and compared.


def half(name: str) -> list[dict]:
    z, north = detect.open_half(name)
    places, x = look(z)
    return detect.judge([c | {"measures": v.tolist(), "x": detect.WEST + c["column"] + 0.5, "y": north - c["row"] - 0.5}
                         for c, v in zip(places, x)], name)


def share(known: list[dict]) -> dict[tuple, int]:
    """Give each square of 1 km to a group, with a similar number of barrows."""
    count: dict[tuple, int] = {}
    for b in known:
        count[square(b["easting"], b["northing"])] = count.get(square(b["easting"], b["northing"]), 0) + 1
    squares = [(x, y) for x in range(410, 415) for y in range(140, 145)]
    load, size, group = [0] * GROUPS, [0] * GROUPS, {}
    for s in sorted(squares, key=lambda s: (-count.get(s, 0), s)):
        g = min((g for g in range(GROUPS) if size[g] < len(squares) // GROUPS), key=lambda g: (load[g], size[g], g))
        group[s] = g
        load[g] += count.get(s, 0)
        size[g] += 1
    return group


def square(x: float, y: float) -> tuple[int, int]:
    return int(float(x) // KM), int(float(y) // KM)


class Sheet:
    """All the candidates of the sheet, and the group that each one is in."""

    def __init__(self, judged: list[dict], known: list[dict]):
        self.c = [c for c in judged if c["on"] != "other"]
        self.known, group = known, share(known)
        self.of = {b["id"]: group[square(b["easting"], b["northing"])] for b in known}
        self.name = np.array([c["record"] if c["on"] == "standing" else "" for c in self.c])
        self.mound = self.name != ""
        # A barrow goes with the group of its centre, and so do its candidates.
        self.group = np.array([self.of[n] if n else group[square(c["x"], c["y"])] for c, n in zip(self.c, self.name)])
        self.x = np.array([c["measures"] for c in self.c])
        times = {n: (self.name == n).sum() for n in set(self.name) - {""}}
        # A barrow counts once, however many candidates it has.
        self.weight = np.array([1 / times[n] if n else 1.0 for n in self.name])

    def tally(self, keep: np.ndarray) -> list[int]:
        return [len(set(self.name[keep & self.mound])), int((keep & ~self.mound).sum())]

    def limit(self, p: np.ndarray, where: np.ndarray, most: float) -> float:
        """The lowest limit that leaves no more false marks than that."""
        false = np.sort(p[where & ~self.mound])[::-1]
        return float(np.nextafter(false[int(most)], np.inf))

    def apart(self, train: np.ndarray) -> np.ndarray:
        """The points of each candidate, from a detector that did not see its group."""
        out = np.full(len(self.c), -np.inf)
        for g in np.unique(self.group[train]):
            use, other = train & (self.group != g), train & (self.group == g)
            out[other] = points(fit(self.x[use], self.mound[use], self.weight[use]), self.x[other])
        return out


def old_limits(judged: list[dict], total: int) -> dict:
    """The way of detect.py: the limits with the best balance. Faster, and the same."""
    use = [c for c in judged if c["on"] != "other"]
    value = {k: np.array([c[k] for c in use]) for k in ("height_m", "width_m", "lower_around", "roundness", "slope_deg")}
    names, number = np.unique([c["record"] if c["on"] == "standing" else "" for c in use], return_inverse=True)
    mound, grid = names[number] != "", detect.GRID
    best = None
    for h, w0, w1, a, r in itertools.product(*(grid[k] for k in ("height_m", "width_min_m", "width_max_m", "lower_around", "roundness"))):
        keep = ((value["height_m"] >= h) & (value["width_m"] >= w0) & (value["width_m"] <= w1)
                & (value["lower_around"] >= a) & (value["roundness"] >= r))
        slope, on, n = value["slope_deg"][keep], mound[keep], number[keep]
        for s in grid["slope_min_deg"]:
            hits, false = len(set(n[on & (slope >= s)].tolist())), int((~on & (slope >= s)).sum())
            limits = dict(zip(grid, (h, w0, w1, a, r, s)))
            balance = 2 * hits / max(1, total + hits + false)
            order = (round(balance, 4), -sum(grid[k].index(v) for k, v in limits.items()))
            if best is None or order > best[0]:
                best = (order, limits)
    return best[1]


def fold(task: tuple) -> np.ndarray:
    judged, known, g = task
    s = Sheet(judged, known)
    limits = old_limits([c for c, other in zip(s.c, s.group != g) if other], sum(v != g for v in s.of.values()))
    return np.array([detect.passes(c, limits) for c in s.c]) & (s.group == g)


def adjust() -> int:
    known = detect.barrows("adjust") + detect.barrows("measure")
    with ProcessPoolExecutor() as pool:
        judged = [c for part in pool.map(half, detect.HALVES) for c in part]
        s = Sheet(judged, known)
        old = np.any(list(pool.map(fold, [(judged, known, g) for g in range(GROUPS)])), axis=0)
    all_of_it = np.ones(len(s.c), bool)
    apart = s.apart(all_of_it)
    km2 = 25
    # The honest number: the limit too is chosen without the group that it marks.
    honest = {}
    for name, rate in (("same_rate", OLD_RATE), ("frozen_rate", RATE)):
        keep = np.zeros(len(s.c), bool)
        for g in range(GROUPS):
            train = s.group != g
            keep |= (s.group == g) & (apart >= s.limit(s.apart(train), train, rate * km2 * (GROUPS - 1) / GROUPS))
        honest[name] = s.tally(keep)
    model = fit(s.x, s.mound, s.weight) | {"limit": s.limit(apart, all_of_it, RATE * km2)}
    out = {
        "measures": MEASURES,
        **model,
        "adjusted_with": {"barrows": len(known), "km2": km2},
        "five_groups": {
            "note": "found, false. Each group is marked by a detector made with the other four",
            "first_way": s.tally(old),
            "second_way": honest,
            "second_way_by_false_marks": {str(n): s.tally(apart >= s.limit(apart, all_of_it, n)) for n in (5, 10, 15, 22, 28, 40)},
        },
    }
    MODEL.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["five_groups"], indent=1))
    print("Weights:", {k: round(v, 2) for k, v in sorted(zip(MEASURES, model["weights"]), key=lambda t: -abs(t[1]))})
    return 0


def check() -> int:
    """On invented ground: mounds above, a bank and a house below."""
    dice, model = np.random.default_rng(2), json.loads(MODEL.read_text())
    y, x = np.mgrid[:400, :400].astype(float)
    ground = 0.05 * x + uniform_filter(dice.normal(0, 0.15, x.shape), 5)
    far = np.hypot(x - 120, y - 120) / 11
    mound = 1.2 * np.maximum(0, 1 - far**2)
    bank = 1.2 * np.maximum(0, 1 - ((y - 280) / 6) ** 2)
    house = 1.2 * ((np.abs(x - 280) < 5) & (np.abs(y - 110) < 14))
    where = [(c["column"], c["row"]) for c in marks(ground + mound + bank + house, model)]
    assert any(np.hypot(a - 120, b - 120) < 6 for a, b in where), f"the mound was missed: {where}"
    assert not any(abs(b - 280) < 12 for a, b in where), "the bank was marked"
    assert not any(abs(a - 280) < 12 and abs(b - 110) < 20 for a, b in where), "the house was marked"
    assert not marks(ground, model), "bare ground was marked"
    assert not marks(ground - mound, model), "a hole was marked"
    flat = np.where(x < 200, mound, dice.normal(0, 3, x.shape))  # exactly flat, next to very rough
    assert all(np.isfinite(m).all() for m in maps(flat)), "flat ground gives a number that is not valid"
    print("The second detector gives the known answers.")
    return 0


if __name__ == "__main__":
    task = {"adjust": adjust, "check": check}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    sys.exit(task() if task else __doc__)
