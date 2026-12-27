"""How small can a mound be and still show in INEGI's 5 m LiDAR model?

Needs only Python 3. The densities are the minimum averages that INEGI declares
for each sensor: see docs/sources.md. The mounds are in reference/tamtoc_mounds.csv.
"""

import csv
import math
from pathlib import Path

CELL_M = 5
DENSITY = {"ALS40": 0.018, "ALS50-II": 0.020, "ALS60": 0.035, "Fugro 2007": 0.433}
PLAZA_MOUNDS = 23  # Group A. The book gives averages, not one size for each.
REFERENCE = Path(__file__).resolve().parent.parent / "reference" / "tamtoc_mounds.csv"


def main() -> None:
    print("Mean distance between points:")
    for sensor, density in DENSITY.items():
        print(f"  {sensor:<11} {density:.3f} points/m2  {1 / math.sqrt(density):.1f} m")

    print("\nRound mound: cells across, and laser points on it before any is removed")
    print("  width  cells  " + "  ".join(f"{s:>10}" for s in DENSITY))
    for width in (10, 11.5, 15, 20, 30, 40, 50):
        area = math.pi * width**2 / 4
        points = "  ".join(f"{area * d:>10.0f}" for d in DENSITY.values())
        print(f"  {width:>4} m  {width / CELL_M:>5.1f}  {points}")

    with REFERENCE.open(newline="") as file:
        mounds = list(csv.DictReader(file))
    measured = [m for m in mounds if m["short_m"]]
    total = len(mounds) + PLAZA_MOUNDS
    print(f"\nTamtoc: {total} mounds, {PLAZA_MOUNDS} in the plaza and {len(mounds)} outside.")
    print(f"Outside, {len(measured)} have a published width and {len(mounds) - len(measured)} do not.")
    for limit in (20, 30):
        ids = [m["id"] for m in measured if float(m["short_m"]) >= limit]
        print(f"  Narrowest side of {limit} m or more: {len(ids)} ({', '.join(ids)})")


if __name__ == "__main__":
    main()
