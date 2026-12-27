# Status

**Now:** phase 0 is finished, on 2026-12-26, and stopped as planned. **INEGI publishes no LiDAR for Tamtoc.** Phase 1 has not started, and needs [a decision from the owner](#what-is-needed-from-the-owner).

| Phase | Delivers | State |
| --- | --- | --- |
| **0. Does the data exist?** | The table of products, the smallest mound that shows, and the risk of the filtering | Done |
| **1. Prepare the terrain** | The site and 2 km around it, checked with two or three cross sections | Blocked: there is no data |
| **2. See it** | Four views side by side in `reporte/index.html` | Not started |
| **3. Detect and measure** | Hits, misses and false marks per km² | Not started |

## What exists for Tamtoc

Tamtoc is in sheet F14D11, and at 1:10 000 in F14D11B4. With 2 km around it, the zone also touches B1, B2 and B3.

| Product | Resolution or points per m² | Date | Size | Covers the zone? | Useful? |
| --- | --- | --- | --- | --- | --- |
| INEGI LiDAR terrain model | 5 m | Neighbor sheets: source data of 2009 | 8 to 10 MB a sheet | **No.** There is none in all of F14D11 | It would be the minimum |
| INEGI LiDAR point cloud | 0.018 to 0.035 declared, by sensor | Flights of 2004 to 2010 | Not known | **Not in the catalog.** It could exist on request | Not known until INEGI answers |
| INEGI "5 m" model of 2024 and later | 5 m, from satellite photos. **Not LiDAR** | 2021 to 2024 | 3 to 7 MB a sheet | **No** | No |
| INEGI 1.5 m model | 1.5 m, from satellite photos. **Not LiDAR** | 2024 | About 55 MB a sheet | **No.** The closest is about 75 km south | No |
| INEGI CEM 4.0 | 15 m | 2024 | 8.9 GB, the whole country | Yes | No, too coarse |
| INEGI model at 1:50 000, "El Pujal" | Not checked | 2002 | 154 KB | Yes | No. It is not LiDAR |
| OpenTopography | No point cloud. Only global models, the finest of 30 m | | | Yes | No, too coarse |
| NASA G-LiHT | Not checked | | | **No** | No |

The search was checked with a sheet that is known to have LiDAR, and it found its 4 files. See [`sources.md`](sources.md) for the links.

## How small can a mound be?

A cell of 5 m does not mean a measurement every 5 m. INEGI declares at least 0.018 to 0.035 points per m² for its own sensors, so the points are 5 to 7.5 m apart and the model fills in the rest.

| Width of a round mound | Cells across | Points on it, at 0.020 per m² |
| --- | --- | --- |
| 11.5 m, the average of the round ones measured in the plaza | 2.3 | 2 |
| 20 m | 4 | 6 |
| 30 m | 6 | 14 |
| 40 m | 8 | 25 |

These are the points before removing the ones that hit plants. **As a working rule, 20 m is the least that could show as a bump, and 30 m the least that could show a shape.** That rule is ours, not INEGI's, and it has not been tested.

**So, even if this LiDAR covered Tamtoc, about 12 of its 60 mounds could show as bumps, and 3 with a shape.** Of the 37 outside the plaza, 25 have a published width and 12 do not. The 23 of the plaza count as too small: the book calls all but one small.

## Could the filtering have erased the mounds?

**Yes, and it has happened with INEGI data.** In Tres Zapotes, Veracruz, one of a pair of mounds was classified as vegetation. It was noticed only because the site already had a survey made on the ground.

- INEGI classifies the points with a program and then by hand, and removes isolated points, plants and buildings.
- A small, steep mound with two to six points looks like a bush or a house to that process.
- INEGI also publishes the surface model, before the filtering. Comparing both would show part of what was removed.

## Two facts that change the test

- **The big hills of Tamtoc are natural,** according to the French mission that excavated it. They are the easiest thing to see, and they do not count as mounds found.
- **The 60 is approximate.** The catalog of INAH says about 60, with 23 in the plaza, and it was confirmed. The book it comes from says 60 in chapter III and 56 in chapter VI. The groups of chapter VI add up to 60.

## Another public site

Tamohi, the other open site in Tamuín, is in the same sheet and has no LiDAR either. These do have the 5 m LiDAR model:

| Site | Sheet | Source data | Problem |
| --- | --- | --- | --- |
| El Sabinito, Tamaulipas | F14B22C3 | 2009 | 14 ha on a slope, and only three large buildings. No plan with sizes was found |
| Balcón de Montezuma, Tamaulipas | F14A29E1 | 2010 | Its sizes were not checked |
| Las Flores, Tampico | F14B84B1 | 2009 | Inside a city. Its number of mounds was not checked |

**None is a good replacement.** El Sabinito is the least bad, and it could only say if three large buildings show. Whether it counts as Huasteca was not confirmed.

## What is needed from the owner

**Decide how to go on.** The recommendation is the first one.

1. **Ask INEGI for the point cloud of F14D11,** at atencion.usuarios@inegi.org.mx, with its flight year and density. It costs an email. With less than about 0.5 points per m², the test ends with "the data is not enough".
2. **End here.** The answer is "no, with what INEGI publishes today".
3. **Try El Sabinito** with the 5 m model, knowing that it says little about Tamtoc.

## Not verified

- **If the point cloud of F14D11 exists.** It is not in the online catalog. That does not prove that it was never flown.
- **The real density near Tamtoc.** The numbers are the minimum averages that INEGI declares for each sensor. The metadata of the neighbor sheets does not say which sensor was used, nor its density.
- **The boundary of Tamtoc.** Its position comes from OpenStreetMap and Wikipedia, which agree. No official one was found.
- **If every newer "5 m" model comes from photos.** It was read in the metadata of two sheets, F14B81A1 and F14D41C1, not in all.
- **The sizes of the 23 mounds of the plaza,** one by one.
- **`point-cloud-lidar`,** the optional skill, was not read or installed. Phase 0 did not need it.
