# moundfinder

A small test with one question: **can a program find, in public LiDAR data, the archaeological mounds that are already known?** And if it can, how dense does that data have to be?

It started with Tamtoc, in the Huasteca of San Luis Potosí, Mexico. [There is no public LiDAR for it](docs/tamtoc.md). So the detector is tested first where the data does exist, starting with the barrows around Stonehenge, in England. The long-term goal is to come back to the Huasteca with a drone, knowing what the flight has to deliver.

**Status: early.** No detector has been written. The plan is in [`docs/STATUS.md`](docs/STATUS.md).

## What this is not

- It does not look for new sites, and it does not lead to digging, collecting or entering any land.
- A mound on a map is a "candidate", and nothing more. Anything that looks like an unregistered site is reported to the heritage authority of that country, such as INAH in Mexico.
- Coordinates of possible sites never leave the owner's computer. They go in `privado/`, which git ignores.

## Run it

Python 3 is enough for what exists today. There is nothing to install.

```bash
python3 scripts/check_inegi.py
```

```bash
python3 scripts/minimum_size.py
```

The first asks INEGI's catalog what exists for Tamtoc and its neighbors, and needs a connection. The second calculates how small a mound can be with that data.

## Folders

| Where | What |
| --- | --- |
| `docs/` | Status, decisions, sources and what went wrong |
| `reference/` | Published sizes of the mounds of Tamtoc, with no coordinates |
| `scripts/` | The two checks of phase 0 |
| `reporte/` | The page with the maps, from phase 2. It does not exist yet |
| `datos/`, `privado/` | Downloads and coordinates. Never in git |
