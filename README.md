# moundfinder

![Relief map of 600 by 600 m of Normanton Down, near Stonehenge. Round barrows are dark red spots, most of them inside a blue ring, which is their ditch. A wide blue band, a small valley, crosses the lower half.](reporte/img/zona1_relieve.jpg)

*Normanton Down, near Stonehenge. Red is higher than the ground around, and blue is lower. LiDAR © Environment Agency, [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Map made by this project.*

A small test with one question: **can a program find, in public LiDAR data, the archaeological mounds that are already known?** And if it can, how dense does that data have to be?

It started with Tamtoc, in the Huasteca of San Luis Potosí, Mexico. [There is no public LiDAR for it](docs/tamtoc.md). So the detector is tested first where the data does exist, starting with the barrows around Stonehenge, in England. The long-term goal is to come back to the Huasteca with a drone, knowing what the flight has to deliver.

| | Second detector, the one to use | First detector |
| --- | --- | --- |
| **Known barrows found** | 64 of 104, 61.5% | 64 of 104, 61.5% |
| **False marks** | 46, 0.97 per km² | 92, 1.93 per km² |
| **Lowest density that works** | 0.12 ground points per m² | 0.06 ground points per m² |

- **Found and false** are from two sheets next to Stonehenge, 47.6 km², that no detector had seen. By the rule written before, the second is not better, because it had to find more. It is used because it is wrong half as often.
- **The density** is from Stonehenge, by removing points. The advice is still 0.5, because removing points is the best case. What INEGI declares for Mexico is 0.018 to 0.035.
- **In tropical forest it was only tested with invented mounds.** They were added by computer to the real LiDAR of a forest in Mexico, with the sizes of Tamtoc. The second detector found 409 of 589 under the trees, 69.4%, with 10.7 marks per km² where no mound was added. **Nobody has measured how many real mounds it finds under trees.**
- **Nothing has flown.** No flight over Tamtoc is legal without INAH, and [the plan](docs/flight-plan.md) puts the permits first.

The details are in [`docs/STATUS.md`](docs/STATUS.md).

## What this is not

- It does not look for new sites, and it does not lead to digging, collecting or entering any land.
- A mound on a map is a "candidate", and nothing more. Anything that looks like an unregistered site is reported to the heritage authority of that country, such as INAH in Mexico.
- Coordinates of possible sites never leave the owner's computer. They go in `privado/`, which git ignores.
- **If you run it, it writes marks on your computer too,** in your own `privado/`. Most are houses and banks, and three are not known. Do not publish them and do not go to look: tell Historic England, or the authority of that country.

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

One command repeats everything else, in two or three minutes. It stops if the result is not the same:

```bash
scripts/run_all.sh
```

This one also removes points to measure the density, and takes about 15 minutes:

```bash
scripts/run_all.sh density
```

The test under tropical trees downloads 459 MB and takes about 25 minutes:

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

## Licenses

The code and the text are under the [MIT license](LICENSE). The data and what is made from it keep their own terms:

- **Stonehenge:** the maps in `reporte/img/` and the list in `reference/stonehenge_barrows.csv` contain public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). LiDAR © Environment Agency. Barrows © Historic England 2026, obtained on 2026-12-26. Contains Ordnance Survey data © Crown copyright and database right 2026. The most up to date data is at [historicengland.org.uk](https://historicengland.org.uk).
- **The tropical forest:** Inomata, T. (2022), National Center for Airborne Laser Mapping, distributed by OpenTopography, CC BY 4.0. [doi:10.5069/G95B00NF](https://doi.org/10.5069/G95B00NF).
- **Chactún:** Kokalj and others (2023), CC BY 4.0. [doi:10.6084/m9.figshare.22202395](https://doi.org/10.6084/m9.figshare.22202395).
- **The position of Tamtoc:** © OpenStreetMap contributors, ODbL.

For the last three, only results or one position are here, and not the data. Every source is in [`docs/sources.md`](docs/sources.md).
