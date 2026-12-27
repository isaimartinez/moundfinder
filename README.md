# moundfinder

A small test with one question: **can a program find, in public LiDAR data, the archaeological mounds that are already known?** And if it can, how dense does that data have to be?

It started with Tamtoc, in the Huasteca of San Luis Potosí, Mexico. [There is no public LiDAR for it](docs/tamtoc.md). So the detector is tested first where the data does exist, starting with the barrows around Stonehenge, in England. The long-term goal is to come back to the Huasteca with a drone, knowing what the flight has to deliver.

**Status: early.** The LiDAR of Stonehenge has 2.13 ground points per m², and 107 of its 144 standing barrows rise above the ground around them. A simple detector, adjusted in the south half, found 36 of the 70 in the north half, with 1.1 false marks per km². It needs about 0.5 ground points per m², and what INEGI declares for Mexico is 0.018 to 0.035. A drone could give that and much more, but no flight over Tamtoc is legal without INAH: [the plan](docs/flight-plan.md) puts the permits first, and nothing has flown. In a real tropical forest, with invented mounds, the trees hid few of them, and the size decided much more. The details are in [`docs/STATUS.md`](docs/STATUS.md).

## What this is not

- It does not look for new sites, and it does not lead to digging, collecting or entering any land.
- A mound on a map is a "candidate", and nothing more. Anything that looks like an unregistered site is reported to the heritage authority of that country, such as INAH in Mexico.
- Coordinates of possible sites never leave the owner's computer. They go in `privado/`, which git ignores.

## Run it

The checks of Tamtoc need only Python 3:

```bash
python3 scripts/check_inegi.py
```

```bash
python3 scripts/minimum_size.py
```

```bash
python3 scripts/flight_plan.py --check
```

The first asks INEGI's catalog what exists for Tamtoc and its neighbors, and needs a connection. The second calculates how small a mound can be with that data. The third calculates the flight over Tamtoc, on paper.

Stonehenge needs some libraries, and downloads 188 MB:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
python3 scripts/download_stonehenge.py
```

One command repeats everything else, in one or two minutes. It stops if the result is not the same:

```bash
scripts/run_all.sh
```

This one also removes points to measure the density, and takes about eight minutes:

```bash
scripts/run_all.sh density
```

The test under tropical trees downloads 459 MB and takes about ten minutes:

```bash
.venv/bin/python scripts/forest.py download
```

```bash
scripts/run_all.sh forest
```

Then open `reporte/index.html`. It is in Spanish and works with no connection.

## Folders

| Where | What |
| --- | --- |
| `docs/` | Status, the flight plan, decisions, sources and what went wrong |
| `reference/` | The known barrows of Stonehenge, the limits of the detector and its result, the published sizes of the mounds of Tamtoc, the calculated flight, and the result under trees |
| `scripts/` | The checks, the terrain, the detector, the flight, the forest and the report |
| `reporte/` | The page with the maps |
| `datos/`, `privado/` | Downloads and coordinates. Never in git |
