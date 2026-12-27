# Status

**Now:** the project changed its name and its scope on 2026-12-26. It was `tamtoc-lidar`, for one site in Mexico. It is `moundfinder`, for any part of the world. Phase 0 is finished, and phase 1 has not started.

**The question:** can a program find the mounds that are already known, and how dense does the LiDAR have to be?

**The long-term goal:** nobody publishes LiDAR good enough for the Huasteca, so the owner wants to map it with a drone. This project says first if the detector works, and what that flight has to deliver.

| Phase | Delivers | State |
| --- | --- | --- |
| **0. Tamtoc: does the data exist?** | The table of products and the smallest mound that shows | Done. [It does not exist](tamtoc.md) |
| **1. Stonehenge: is the data good enough?** | One LiDAR tile downloaded, its real density, and the reference of known barrows, fixed before any detector. **Stop** | Next |
| **2. See it** | The terrain, checked with two or three cross sections, and four views side by side in `reporte/index.html`. **Stop** | Not started |
| **3. Detect and measure** | A simple detector, adjusted in one half and measured in the other. Hits, misses and false marks per km², also in a zone with no known mounds | Not started |
| **4. How dense does it have to be?** | The same detector with fewer and fewer points, down to the density of INEGI. The result is the lowest density that works for each size of mound | Not started |
| **5. The Huasteca, with a drone** | A flight plan for a known site, with the density of phase 4. Nothing flies before the permits | Not started |

## Why Stonehenge first

| | Tamtoc | Stonehenge |
| --- | --- | --- |
| LiDAR | None published | A national model of 1 m, and the point cloud, declared for all of England |
| List of known mounds | Drawings with approximate sizes, all rights reserved | An official and open list with outlines: 231 records with "barrow" in the zone that was asked for |
| License | | Open Government Licence |

- **A record is not a barrow.** One of them has 13. The real number is counted in phase 1.
- **It is an easy place.** It is mostly open grass on chalk, and the Huasteca has tall plants. A good result there does not prove that it works in the Huasteca.

## What a drone could give

A drone with LiDAR in Chiapas got 15 to 65 points per m² **on the ground**, in six areas with different plants, flying at about 80 m. Its authors say that 1 to 4 km² can be done in a day. INEGI declares about 0.02, so it is hundreds of times more.

That was a research machine. What a drone that can be bought or rented gives was not checked.

- **The drone needs LiDAR.** A camera sees the top of the plants, not the ground under them.
- **Permits come first.** INAH, the owners of the land and the aviation rules. What is known is in [`sources.md`](sources.md#flying-in-mexico), and it is not enough to fly.

## What is needed from the owner

- **Nothing to start phase 1.** It will ask before installing the Python tools (PDAL, GDAL, rasterio), and before any download over 500 MB.
- **For phase 5, and with no hurry:** which permit INAH asks for to fly LiDAR over an archaeological zone. It takes time, so it is better to ask early.

## Not verified

- **The LiDAR of Stonehenge.** The server answered twice that there were too many requests, so no sample was downloaded. That it covers the site, and its density, are declared and not checked.
- **The permits to fly.** Only summaries were read, not the rules.
- What was left open about Tamtoc is in [`tamtoc.md`](tamtoc.md#not-verified).
