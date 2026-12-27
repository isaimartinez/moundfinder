# tamtoc-lidar

A small test with one question: **with public LiDAR data, can a program find the mounds that are already known?** The test site is Tamtoc, an archaeological zone open to the public in Tamuín, San Luis Potosí.

**Answer so far: not with what INEGI publishes.** Its download catalog has no LiDAR for the map sheet of Tamtoc. Where it does have LiDAR nearby, the points are about 5 to 7 m apart, too far for most of these mounds. The table and what is left to decide are in [`docs/STATUS.md`](docs/STATUS.md).

## What this is not

- It does not look for new sites, and it does not lead to digging, collecting or entering any land.
- A mound on a map is a "candidate", and nothing more. Anything that looks like an unregistered site is reported to INAH.
- Coordinates of possible sites never leave the owner's computer. They go in `privado/`, which git ignores.

## Run it

Python 3 is enough. There is nothing to install.

```bash
python3 scripts/check_coverage.py
```

```bash
python3 scripts/minimum_size.py
```

The first asks INEGI's catalog what exists for Tamtoc and its neighbors, and needs a connection. The second calculates how small a mound can be.

## Folders

| Where | What |
| --- | --- |
| `docs/` | Status, decisions, sources and what went wrong |
| `reference/` | Published sizes of the mounds of Tamtoc, with no coordinates |
| `scripts/` | The two checks of phase 0 |
| `reporte/` | The page with the maps, from phase 2. It does not exist yet |
| `datos/`, `privado/` | Downloads and coordinates. Never in git |
