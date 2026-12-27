# moundfinder

A small test with one question: **can a program find, in public LiDAR data, the archaeological mounds that are already known?** And if it can, how dense does that data have to be?

It started with Tamtoc, in the Huasteca of San Luis Potosí, Mexico. [There is no public LiDAR for it](docs/tamtoc.md). So the detector is tested first where the data does exist, starting with the barrows around Stonehenge, in England. The long-term goal is to come back to the Huasteca with a drone, knowing what the flight has to deliver.

**Status: early.** The LiDAR of Stonehenge has 2.13 ground points per m², and 107 of its 144 standing barrows rise above the ground around them. The medium and large ones can be seen with the naked eye. No detector has been written. The plan is in [`docs/STATUS.md`](docs/STATUS.md).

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

The first asks INEGI's catalog what exists for Tamtoc and its neighbors, and needs a connection. The second calculates how small a mound can be with that data.

Stonehenge needs some libraries, and downloads 188 MB:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
python3 scripts/download_stonehenge.py
```

```bash
python3 scripts/build_reference.py --check
```

```bash
.venv/bin/python scripts/measure_density.py
```

```bash
.venv/bin/python scripts/build_terrain.py
```

```bash
.venv/bin/python scripts/build_report.py
```

Then open `reporte/index.html`. It is in Spanish and works with no connection.

## Folders

| Where | What |
| --- | --- |
| `docs/` | Status, decisions, sources and what went wrong |
| `reference/` | The known barrows of Stonehenge, and the published sizes of the mounds of Tamtoc |
| `scripts/` | The checks, the terrain and the report |
| `reporte/` | The page with the maps |
| `datos/`, `privado/` | Downloads and coordinates. Never in git |
