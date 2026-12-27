# Status

**Now:** phase 2 is finished, on 2026-12-27, and the project is stopped so the owner can look at `reporte/index.html`. **The medium and large barrows of Stonehenge can be seen with the naked eye.** That is the reading of the agent, and the owner has not given theirs. No detector has been written.

The project was `tamtoc-lidar`, for one site in Mexico. It is `moundfinder`, for any part of the world.

**The question:** can a program find the mounds that are already known, and how dense does the LiDAR have to be?

**The long-term goal:** nobody publishes LiDAR good enough for the Huasteca, so the owner wants to map it with a drone. This project says first if the detector works, and what that flight has to deliver.

| Phase | Delivers | State |
| --- | --- | --- |
| **0. Tamtoc: does the data exist?** | The table of products and the smallest mound that shows | Done. [It does not exist](tamtoc.md) |
| **1. Stonehenge: is the data good enough?** | One LiDAR tile downloaded, its real density, and the reference of known barrows, fixed before any detector. **Stop** | Done. [The data is enough](#phase-1-what-was-measured) |
| **2. See it** | The terrain, checked with two or three cross sections, and four views side by side in `reporte/index.html`. **Stop** | Done. [What it shows](#phase-2-what-can-be-seen) |
| **3. Detect and measure** | A simple detector, adjusted in one half and measured in the other. Hits, misses and false marks per km², also in a zone with no known mounds | Next, when the owner says so |
| **4. How dense does it have to be?** | The same detector with fewer and fewer points, down to the density of INEGI. The result is the lowest density that works for each size of mound | Not started |
| **5. The Huasteca, with a drone** | A flight plan for a known site, with the density of phase 4. Nothing flies before the permits | Not started |

## Phase 2: what can be seen

The page has four views side by side (light from four directions, local relief, sky view and slope) in three squares of 600 m, and three cross sections. It opens with no marks, so the eye goes first. A button shows the known barrows.

- **The large and medium ones are clear,** and many show the ditch around them. The local relief is the view where they stand out most.
- **Many of the small and flat ones cannot be told apart** from the ground.
- **The filter did not erase the barrows that were cut.** In the sections, the terrain follows the laser points. They are the highest barrow of the south half, the middle one, and the lowest of 10 m or more.
- **The lowest one has no rise where it was drawn in 2002,** and there is a low rise about 12 m to the east. The drawing may be out of place. It was not checked.
- **One record can be two mounds.** In Normanton Down, one outline covers a barrow with two tops. A detector can mark both, and phase 3 has to count that as one hit and no false mark.

The terrain is a grid of 1 m. 6.5% of its cells had no ground point and were filled. Hiding 124,918 known cells and filling them again gave a middle error of 1 cm. In holes of 8 m it was 4 cm.

**Only the south half was drawn.** The north half is where the detector is measured, and it has not been looked at.

## Phase 1: what was measured

One sheet of 5 by 5 km, SU14sw, flown on 2021-04-04. Repeat it with `scripts/measure_density.py`.

| | Result |
| --- | --- |
| Points | 65,837,377, in one file of 188 MB |
| Density, all the points | 2.63 per m² |
| **Density, only ground** | **2.13 per m²**. INEGI declares 0.018 to 0.035 for all its points |
| Cells with no ground point | 6.5% at 1 m, 2.0% at 2 m, 0.7% at 5 m |
| Coordinates | British National Grid, EPSG 27700. The file does not say its height reference |
| Classes | It comes classified: ground, plants, buildings and 1,534 points of noise |

**The filter did not remove the barrows.** It kept as ground 97% of the points on them and 95% around them. It took too much from two of the 144: 870405, a cairn of 6 m with no ground point in its centre, and 932672, which is under trees and still rises 1.2 m.

### Do the barrows rise above the ground?

The centre of each barrow was compared with the ring around it. It "shows" with more than 0.3 m. This is not a detector: it looks where the barrow is already known to be.

| Width | Show | Of |
| --- | --- | --- |
| Less than 10 m | 1 | 9 |
| 10 to 20 m | 31 | 55 |
| 20 to 30 m | 57 | 60 |
| 30 m or more | 18 | 20 |
| **All** | **107 (74%)** | **144** |
| Control: 5,000 random places | 6.4% | |

- **37 of the 144 do not rise 0.3 m.** A detector by height will probably miss them. They may have been flattened since the mapping of 2002, or be lower than that. It was not checked which.
- They stay in the reference. Taking them out now would make the result look better than it is.

## The reference

`reference/stonehenge_barrows.csv` has 367 records, from two official lists and with no LiDAR. The rule was written before the terrain was seen, and `scripts/build_reference.py --check` says if the file changed.

| Group | Records | How it counts in phase 3 |
| --- | --- | --- |
| **standing** | 144 | The detector has to find them |
| flat | 115 | Only a ditch or a mark in the crops. Not expected |
| listed | 37 | Protected as barrows, and not drawn in the mapping. Not a hit and not a false mark |
| doubtful | 33 | Levelled, destroyed or uncertain. The same |
| low | 28 | Disc and saucer barrows. The same |
| hollow | 10 | Pond barrows, which are not mounds. The same |

The detector is adjusted south of northing 142000, with 74 standing barrows, and measured north of it, with 70.

## Why Stonehenge first

| | Tamtoc | Stonehenge |
| --- | --- | --- |
| LiDAR | None published | A point cloud with 2.13 ground points per m² |
| List of known mounds | Drawings with approximate sizes, all rights reserved | An official and open mapping, with one outline for each barrow |
| License | | Open Government Licence |

- **It is an easy place.** It is mostly open grass on chalk, and the Huasteca has tall plants. A good result there does not prove that it works in the Huasteca.

## What a drone could give

A drone with LiDAR in Chiapas got 15 to 65 points per m² **on the ground**, in six areas with different plants, flying at about 80 m. Its authors say that 1 to 4 km² can be done in a day. INEGI declares about 0.02, so it is hundreds of times more.

That was a research machine. What a drone that can be bought or rented gives was not checked.

- **The drone needs LiDAR.** A camera sees the top of the plants, not the ground under them.
- **Permits come first.** INAH, the owners of the land and the aviation rules. What is known is in [`sources.md`](sources.md#flying-in-mexico), and it is not enough to fly.

## What is needed from the owner

- **To open `reporte/index.html` and say if the barrows can be seen.** If they cannot, the project ends here, and that is a valid result.
- **To say if phase 3 starts.** It needs no more downloads and no more tools.
- **For phase 5, and with no hurry:** which permit INAH asks for to fly LiDAR over an archaeological zone. It takes time, so it is better to ask early.

## Not verified

- **If the 144 still stand.** The mapping is from 2002, and nobody visited them for this.
- **Why 37 of them do not rise.** It can be the ground, or the outline of 2002 can be out of place.
- **The reference is not complete.** Of the protected records with a clear number in their name, some have fewer barrows drawn than the name says. Phase 3 has to look at each false mark against the protected areas.
- **The error of the heights.** It was not compared with anything measured on the ground.
- **The permits to fly.** Only summaries were read, not the rules.
- What was left open about Tamtoc is in [`tamtoc.md`](tamtoc.md#not-verified).
