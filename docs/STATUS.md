# Status

**Now:** phase 7, a better detector, is finished, on 2026-12-27, and the project is stopped again. **In the final test it finds the same barrows with half of the false marks:** 64 of 104, and 1.0 false marks per km² and not 1.9.

- **Can a program find known barrows? Yes, but not all:** 64 of 104, 61%, with 46 false marks, 0.97 per km². That is in two sheets next to Stonehenge that nobody had looked at. The first test, in the north half of Stonehenge with the first detector, was 36 of 70 with 1.1 per km².
- **How dense does the data have to be? 0.5 ground points per m²,** one every 1.4 m. What INEGI declares, 0.018 to 0.035, is not enough.
- **Can the Huasteca be flown? Not today.** First INAH has to say yes. The flight itself is short: about 3 hours for all of Tamtoc. [The plan](flight-plan.md).
- **Do tropical trees hide the mounds? Hardly, in the forest that was tested.** With invented mounds of the sizes of Tamtoc, it found 37% under trees and 39% in the open. The size decides much more than the trees. But it also made about ten marks per km² with no mound, and nobody knows what they are.

The project was `tamtoc-lidar`, for one site in Mexico. It is `moundfinder`, for any part of the world.

**The question:** can a program find the mounds that are already known, and how dense does the LiDAR have to be?

**The long-term goal:** nobody publishes LiDAR good enough for the Huasteca, so the owner wants to map it with a drone. This project says first if the detector works, and what that flight has to deliver.

| Phase | Delivers | State |
| --- | --- | --- |
| **0. Tamtoc: does the data exist?** | The table of products and the smallest mound that shows | Done. [It does not exist](tamtoc.md) |
| **1. Stonehenge: is the data good enough?** | One LiDAR tile downloaded, its real density, and the reference of known barrows, fixed before any detector. **Stop** | Done. [The data is enough](#phase-1-what-was-measured) |
| **2. See it** | The terrain, checked with two or three cross sections, and four views side by side in `reporte/index.html`. **Stop** | Done. [What it shows](#phase-2-what-can-be-seen) |
| **3. Detect and measure** | A simple detector, adjusted in one half and measured in the other. Hits, misses and false marks per km², also in a zone with no known mounds | Done. [Half of them](#phase-3-what-the-detector-found) |
| **4. How dense does it have to be?** | The same detector with fewer and fewer points, down to the density of INEGI. The result is the lowest density that works for each size of mound | Done. [0.5 ground points per m²](#phase-4-how-dense-it-has-to-be) |
| **5. The Huasteca, with a drone** | A flight plan for a known site, with the density of phase 4. Nothing flies before the permits | Done, [on paper](flight-plan.md). Nothing has flown or been asked |
| **6. Under tropical trees** | The same detector in a real forest of the Middle Usumacinta, with invented mounds | Done. [The trees hide little](#phase-6-under-tropical-trees) |
| **7. A better detector** | A second detector that weighs ten measures of the ground, and one test in sheets that nobody has looked at | Done. [Half of the false marks, and the same barrows](#phase-7-a-better-detector) |

## Phase 7: a better detector

The first detector looked in the right places, and then threw away good barrows: 129 of the 144 had a candidate on them, and only 83 passed the six limits. `scripts/better.py` looks at the same places, but adds up ten measures of the shape of the ground, so a barrow that fails one of them can still pass. [The rule](decisions.md#38-the-rule-to-make-the-detector-better) was written before any change was tried.

### The final test

SU14se and SU14ne, the sheets to the east and northeast of Stonehenge. [The rule](decisions.md#39-the-rule-of-the-final-test), both detectors and the list of barrows were saved in git before the LiDAR was downloaded. It was measured once.

| 104 standing barrows, 47.6 km² | First detector | Second detector |
| --- | --- | --- |
| Found | 64, 61.5% | 64, 61.5% |
| **False marks** | 92, 1.93 per km² | **46, 0.97 per km²** |
| SU14se, found of 59 and false | 40 and 74 | 39 and 35 |
| SU14ne, found of 45 and false | 24 and 18 | 25 and 11 |

- **By its rule, it is not better,** because it had to find more. What it does is to be wrong half as often. [What was decided](decisions.md#40-the-second-detector-is-the-one-to-use-and-it-did-not-pass-as-better).
- **The improvement in Stonehenge was partly from Stonehenge.** There it found 13 more, with a detector that had not seen each square. In new sheets it found none more.
- **13 of the 40 that it missed do not rise 0.3 m.** The other 27 do, and could be found.
- **61 of the 64 are the same barrows** in both.
- **After the test:** with only 20 false marks, 0.42 per km², it would have found 60. That limit was not chosen before, so it is not a result.
- **What the 46 false marks are is not known.** Nobody looked at them.

### How it was made

**None of this is a final result.** The sheet of Stonehenge was already known, and the mounds of the forest are invented.

| Stonehenge, the whole sheet, 144 barrows | Found | False marks |
| --- | --- | --- |
| The first way | 83 | 23 |
| **The second way** | **96** | **17** |

Each square was marked by a detector made without it, limits included. With only 5 false marks, the second way still finds 86.

| Middle Usumacinta, mounds with the sizes of Tamtoc | Under trees | In the open | Marks with no mound per km², under trees / in between / open |
| --- | --- | --- | --- |
| First detector | 217 of 589, 37% | 212 of 545, 39% | 7.1 / 16.5 / 5.6 |
| **Second, frozen** | 409 of 589, 69% | 416 of 545, 76% | 10.7 / 23.1 / 5.0 |
| Second, with a higher limit | 346 of 592, 58% | 361 of 546, 66% | 5.1 / 12.0 / 1.1 |

- **The small mounds are what changes most.** Round ones of 12 m by 2 m under trees go from 12% to 91%, and of 12 m by 1 m from 1% to 84%. The mounds of the plaza of Tamtoc are 11.5 m wide on average.
- **It does not pass the rule in the forest.** The rule asked for no more marks with no mound, and there are more. With the higher limit it finds many more with fewer marks, but that limit was tried after seeing this result, so it is only a sign that the detector is better, and not only looser.
- **The trees hide a little more from it:** it finds 91% of what it finds in the open, and 86% with a sixteenth of the points separated again.
- **Mounds of 20 and 30 m get slightly worse,** by 1 to 4 points under trees.
- **It needs less density.** In Stonehenge it keeps working down to 0.12 ground points per m². The advice is still 0.5, for the reasons of [decision 24](decisions.md#24-the-advice-is-05-and-not-the-lowest-that-works).

## Phase 6: under tropical trees

`scripts/forest.py` takes 24 tiles of 500 m of open LiDAR from the Middle Usumacinta, 6 km², chosen by chance. It raises the real laser points in the shape of a mound and runs the detector with no change. [The rule](decisions.md#31-the-rule-of-the-forest-test) was written before the points were downloaded.

**The mounds are invented, so this is not how many real ones it would find.** No open list with the place of each mound, in a tropical forest with open heights, was found.

### With the sizes of Tamtoc

The 23 mounds outside the plaza with all their measures, three in each place.

| Ground | Points used | Ground points per m² under trees | Under trees | In the open | Trees against open | |
| --- | --- | --- | --- | --- | --- | --- |
| As it was delivered | All | 4.1 | 217 of 589, 37% | 212 of 545, 39% | 95% | Works |
| | A quarter | 1.0 | 217 of 589, 37% | 213 of 545, 39% | 94% | Works |
| | A sixteenth | 0.26 | 220 of 589, 37% | 215 of 545, 39% | 95% | Works |
| Separated again, with a simple program | All | 5.1 | 215 of 589, 37% | 209 of 545, 38% | 95% | Works |
| | A quarter | 1.3 | 212 of 587, 36% | 212 of 545, 39% | 93% | Works |
| | A sixteenth | 0.32 | 202 of 584, 35% | 216 of 545, 40% | **87%** | **Does not** |

- **The trees take away little.** In the quarter of the places where they let least through, 11% of the points or fewer on the ground, it found 52 of 150, 35%.
- **It passes the rule, but by less than the chance.** The difference is 2 points, and with these numbers it could be from 8 fewer to 4 more. A small loss cannot be ruled out.
- **The 0.5 of phase 4 holds.** It only fails with 0.32 ground points per m² and a simple way to separate the ground.

### The size is what decides

Round mounds, with all the points. This is why it finds only 37% of the ones of Tamtoc.

| Width | Height | Under trees | In the open |
| --- | --- | --- | --- |
| 12 m | 0.5 m | 1% | 1% |
| 12 m | 1 m | 1% | 0% |
| 12 m | 2 m | 12% | 16% |
| 20 m | 0.5 m | 61% | 73% |
| 20 m | 1 m | 90% | 94% |
| 20 m | 2 m | 97% | 99% |
| 30 m | 0.5 m | 48% | 59% |
| 30 m | 1 m | 84% | 91% |
| 30 m | 2 m | 95% | 96% |

- **The low ones do lose under trees:** with 0.5 m, 11 to 12 points fewer.
- **The mounds of the plaza of Tamtoc, of 11.5 m on average, would almost all be missed.** The detector asks for 10 m at half the height, and a round mound of 12 m has 8.5. The limits were chosen for the barrows of Stonehenge.

### The marks with no mound

| | Marks per km² |
| --- | --- |
| Under trees | 7.1 |
| In between | 16.5 |
| In the open | 5.6 |
| Stonehenge, north half, false marks | 1.1 |

**This is the bad news.** They can be houses, natural rises, or real mounds, because the region has many. [Nobody looked at them](decisions.md#32-what-the-detector-marks-by-itself-there-is-not-looked-at), and where they are was not saved. So the share of false marks in the tropics is not known, and it can be much worse than in Stonehenge.

### What this forest is like

The trees are 11 m high (the middle of the places), and 16.5% of the points reach the ground, between 6 and 32% in most places. In Chiapas it was 4 to 17%. The ground is almost flat, 1.5 degrees. A taller and thicker forest, or one with hills, was not tested.

## Phase 5: the flight, on paper

The plan is in [`flight-plan.md`](flight-plan.md), for Tamtoc, and `scripts/flight_plan.py` does the calculation.

- **The permits are the difficult part.** INAH's guide forbids drones over archaeological zones, LiDAR included, unless INAH gives permission. After it come the owners of the land, AFAC, and INEGI with the Army.
- **The points are not.** An example drone at 80 m would give about 33 ground points per m² under the worst cover of Chiapas, and 0.5 are needed.
- **A legal flight has to give a copy of the data to INEGI.** So the rule about coordinates cannot stay as it is written. The owner decides it, and only if there is a flight.
- **The calculation was tested** with known answers, and it refused four bad plans: too high, too far, too close to the airport and with too few points. It was not compared with a real flight.

## Phase 4: how dense it has to be

`scripts/thin.py` removes ground points at random, builds the terrain again and runs the detector of phase 3 with the same limits. Five times for each density. [What counts as working](decisions.md#23-when-a-density-works-and-when-it-fails) was written before the first run.

| Ground points per m² | One every | Found in the north, of 70 | Worst and best | False per km² | Found in the south, of 74 | |
| --- | --- | --- | --- | --- | --- | --- |
| 2.13, all | 0.7 m | 36 | | 1.1 | 47 | |
| 1 | 1.0 m | 35.8 | 35 to 37 | 0.9 | 46.2 | Works |
| **0.5** | **1.4 m** | **35.4** | 34 to 37 | **1.0** | **45.4** | **Works** |
| 0.25 | 2.0 m | 34.8 | 33 to 37 | 1.0 | 44.6 | Works |
| 0.12 | 2.9 m | 33.6 | 32 to 36 | 1.0 | 43.8 | Works |
| 0.06 | 4.1 m | 33.2 | 31 to 34 | 1.2 | 39.4 | Works in the north. In the south it would not |
| 0.03 | 5.8 m | 24.4 | 22 to 29 | 1.2 | 33.8 | Gets worse |
| 0.015 | 8.2 m | 17.8 | 16 to 19 | 1.1 | 24.4 | Fails |

**By width,** over the barrows that it finds with all the points, in the two halves:

| Width | 2.13 | 0.5 | 0.25 | 0.12 | 0.06 | 0.03 | 0.015 | Lowest that keeps 90% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 to 20 m | 24 | 22.2 | 20.6 | 19.8 | 16.0 | 9.4 | 4.2 | **0.5** |
| 20 to 30 m | 46 | 44.6 | 44.2 | 44.0 | 42.4 | 34.6 | 26.2 | **0.06** |
| 30 m or more | 13 | 13 | 13 | 11.8 | 11.4 | 11.4 | 9.0 | 0.12, but there are only 13 |

It finds no barrow of less than 10 m at any density, because the limits leave them out.

### Why 0.5 and not less

The points of this flight have good heights. With a separate error added to each point, the mean of three times in the north was:

| Ground points per m² | Error | Found | False marks |
| --- | --- | --- | --- |
| 0.5 | 0.1 m | 35 | 16 |
| 0.5 | 0.2 m | 34 | 18 |
| 0.06 | 0.1 m | 30 | 21 |
| 0.06 | 0.2 m | 27 | **73** |

With 0.5 there are enough points to cancel the errors. With 0.06 there are not. This was added after seeing the first table, as a check, and it is not part of the rule.

### What it means

- **For INEGI:** with 0.03 it finds two of each three that it found with all the points, and with 0.015 half. Of the ones of 10 to 20 m it finds 9 and 4 of 24.
- **For the drone:** 0.5 is the least **on the ground, after removing the plants**. The flight in Chiapas got 15 to 65, so the number of points is not the difficult part. Separating the ground from the plants is.
- **This is the best case.** Only points that were already well classified were removed. With few points between tall plants, that classification can also fail, and it was not tested.
- **More than 2.13 was not tested,** because the data has no more. It is not known if a denser flight would find the small ones.

### The checks

- With all the points it gives exactly the result of phase 3.
- With almost none, 0.002 per m², it finds 0 and 1. So the test can fail.
- Below 0.2 points per m² the holes are filled in another way, because the first one leaves gaps. At 0.25, 0.5 and 1 the two ways differ in 1 to 3 barrows.

## Phase 3: what the detector found

`scripts/detect.py` has rules and no trained model. A candidate is higher than the ring around it, and six limits decide if it stays. They were chosen with the south half, frozen in `reference/detector.json`, and measured once in the north half.

| | South, where it was adjusted | **North, where it was measured** |
| --- | --- | --- |
| Standing barrows | 74 | **70** |
| Found | 47 (64%) | **36 (51%)** |
| Missed | 27 | **34** |
| False marks | 5, 0.5 per km² | **17, 1.1 per km²** |
| Marks on other records, not counted | 7 | 9 |

- **The number to use is the north one.** The south one is better because the limits were made for it.
- With 70 barrows, the real share can be between 40% and 63% (95% interval).
- Barrows in random places would give 0.3 of 70.
- The result is the same if a mark may be 0, 5, 10 or 15 m out of the outline.

| Width | Found | Of |
| --- | --- | --- |
| Less than 10 m | 0 | 3 |
| 10 to 20 m | 13 | 31 |
| 20 to 30 m | 18 | 26 |
| 30 m or more | 5 | 10 |

It found 33 of the 52 that rise more than 0.3 m, and 3 of the 18 that do not.

**The limits:** 0.4 m high or more, 10 to 35 m wide at half its height, higher than 95% of what is around it, and round (0.8 of 1). The slope of the sides was tried and did not help, so its limit is 0.

### Why 34 were missed

| Cause | Barrows |
| --- | --- |
| Too low, or nothing rises there | 14 |
| Not round, damaged, or joined to a bank or another barrow | 13 |
| Clear, but narrower than the limit | 7 |

The seven narrow ones can be seen with the naked eye. The limits were **not** changed after seeing them, because then the north half would not be a test any more.

### What the 17 false marks are

| What it looks like | Marks |
| --- | --- |
| Houses, terraces and works | 12 |
| A bank next to a track | 1 |
| Very likely a known barrow, drawn 27 m from where it is | 1 |
| Not known | 3 |

This was decided by looking at the relief, not on the ground. The first try in the south also marked natural hills and river edges, and the limit of width took the hills out. The positions are in `privado/`.

### Where there are no known barrows

In 4.75 km² of the north half, with no record inside or within 100 m, it marked 5 places: 1.1 per km². It is the same rate, so a new area should give about one false mark per km². It is the same sheet and not a separate region, and part of it has houses.

## Phase 2: what can be seen

The page has four views side by side (light from four directions, local relief, sky view and slope) in three squares of 600 m, and three cross sections. It opens with no marks, so the eye goes first. A button shows the known barrows.

- **The large and medium ones are clear,** and many show the ditch around them. The local relief is the view where they stand out most.
- **Many of the small and flat ones cannot be told apart** from the ground.
- **The filter did not erase the barrows that were cut.** In the sections, the terrain follows the laser points. They are the highest barrow of the south half, the middle one, and the lowest of 10 m or more.
- **The lowest one has no rise where it was drawn in 2002,** and there is a low rise about 12 m to the east. The drawing may be out of place. It was not checked.
- **One record can be two mounds.** In Normanton Down, one outline covers a barrow with two tops. A detector can mark both, and phase 3 has to count that as one hit and no false mark.

The terrain is a grid of 1 m. 6.5% of its cells had no ground point and were filled. Hiding 124,918 known cells and filling them again gave a middle error of 1 cm. In holes of 8 m it was 4 cm.

**Only the south half was drawn in this phase.** The north half was drawn after it was measured, in phase 3.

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

That was a research machine. For one that is sold today, [the calculation](flight-plan.md#2-the-flight) also gives more than enough.

- **The drone needs LiDAR.** A camera sees the top of the plants, not the ground under them.
- **Permits come first.** INAH, the owners of the land and the aviation rules. They are in [the plan](flight-plan.md#1-the-permits-in-order), in order.

## What is needed from the owner

Nothing is urgent, and the project can end here. To go on, there are two ways, and they can go together:

- **Ask INAH** if a LiDAR of Tamtoc already exists, and which permit a flight needs. The text is in the report. Only the owner can send it.
- **Get a list of known mounds in the tropics,** to measure hits and false marks with real ones and to choose the limits again. INAH has one of Tamtoc. No other one that was found is good enough. The one of Cambodia needs an institution and [its mounds are another thing](decisions.md#34-cambodia-is-not-the-next-step). The Maya buildings of Chactún have the right width, but [they are too long for this detector](decisions.md#36-chactún-is-not-asked-for): 256 fit, and 500 were needed.

## Not verified

- **How many real mounds it finds in the tropics.** Phase 6 used invented ones, with a clean shape. In Stonehenge, 13 of the 34 misses were damaged, joined or not round.
- **What the marks with no mound are** in the Middle Usumacinta. They were not looked at, on purpose.
- **A forest that is taller, thicker or with hills.**
- **What the three unknown false marks are.** They are only candidates, and nobody looked at them on the ground.
- **If it works in another place.** It was tested in three sheets of the same kind of open grass, side by side. With the limits chosen on only 30 barrows of the south, it gave 189 false marks on the other 44. The limits depend on having enough examples.
- **If the 144 still stand.** The mapping is from 2002, and nobody visited them for this.
- **Why 37 of them do not rise.** It can be the ground, or the outline of 2002 can be out of place.
- **The reference is not complete.** Of the protected records with a clear number in their name, some have fewer barrows drawn than the name says. None of the 17 false marks is inside an area protected as a barrow.
- **The error of the heights.** It was not compared with anything measured on the ground.
- **Part of the permits to fly.** INAH's rule of 2024 could not be opened. [The full list](flight-plan.md#not-verified).
- **The flight.** It is only a calculation, and the plants of Tamtoc are not known.
- What was left open about Tamtoc is in [`tamtoc.md`](tamtoc.md#not-verified).
