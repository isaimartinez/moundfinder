# A LiDAR flight over Tamtoc, on paper

Nothing has flown, and nothing has been asked of anyone. This is not legal advice: it is what the rules say, read on 2026-12-27, and INAH has the last word.

- **Today it cannot be flown.** INAH's guide forbids drones over archaeological zones, LiDAR included, unless INAH gives its permission. Five more things are needed after that one.
- **The flight itself is the easy part.** About 3 hours in the air, from at least 5 places, would give about 33 ground points per m² under the worst cover. The detector needs 0.5.
- **The first step is a question to INAH, and it is free:** does a LiDAR of Tamtoc already exist? If it does, no flight is needed.
- **Do not buy a drone for this.** The sensible way is that INAH or a university leads the project, and a company that already has its papers flies.

## Why Tamtoc

It is known, published and open to the public, so naming it gives nothing away. INAH looks after it, so there is somebody to ask. It has about 60 mounds with [published sizes](../reference/tamtoc_mounds.csv), to know if the detector is right. The plan covers the known site and nothing around it.

## 1. The permits, in order

Each one needs papers from the one before.

| | What | Who gives it | What is known | Time |
| --- | --- | --- | --- | --- |
| 1 | **Permission to fly over the site** | INAH | Drones are forbidden in archaeological zones "excepto en aquellos casos que se cuente con el permiso correspondiente del INAH", and it says that LiDAR is included. Which form it is was not found | Not known |
| 2 | **An archaeologist and an institution that lead it** | INAH, or a scientific institution | By article 30 of the monuments law, only they can do works to find or explore monuments, and with authorization. If a flight counts as such a work is not clear, so the plan takes that it does | Not known |
| 3 | **Permission of the owners of the land** | The owners, or the ejido | AFAC wants the papers of it in the operation manual. Who owns the land of Tamtoc was not found | Not known |
| 4 | **Drone, pilot and operation** | AFAC | The drone's registration, the pilot's authorization, the insurance, the operation manual and the authorization to operate | Not found |
| 5 | **Permission to take the data** | INEGI, which asks the Army (SEDENA) | It covers any data taken from the air with a sensor. Free, through its system SARSSA. It asks for the exact area and the papers of step 4 | 30 working days at most |
| 6 | **Notices before each flight** | The authorities named in the permit | 3 working days before to INEGI, and the flight plan 24 hours before | |

**What can stop it:**

- In step 5, if the Army does not answer in 20 working days, **the answer is no**.
- INEGI's permit lasts 183 days at most, and the area cannot be changed later. So it is asked for last, near the dry months.
- For scientific research, NOM-107 also asks for a permit from SEDENA. If it is the same opinion of step 5 or another paper has to be asked.
- The pilot of a drone of this weight has to be Mexican by birth, with no other nationality, and 18 or older.
- A drone registered in another country cannot be used.
- Digging, removing or exploring a monument without authorization is 3 to 10 years in prison, and the one who pays for it answers too.

### The data does not stay only with the owner

INEGI's rule asks for **a copy of all the data within 90 days**, with the area that was flown. It passes it to the authorities that gave their opinion, and publishes on its site that the data exists. The person who asks can set a time before it is used.

This is against the first rule of this project, that coordinates of possible sites never leave this computer. A legal flight cannot keep it as it is. The proposal is to agree with INAH, before the flight, who receives what and how long it is kept back. **The owner decides it before step 5.**

## 2. The flight

Calculated by `scripts/flight_plan.py`, on flat ground. It was not compared with a real flight.

| | Value | Where it comes from |
| --- | --- | --- |
| Sensor | Zenmuse L2, on a Matrice 350 RTK, about 7.4 kg together | The maker's pages. It is an example and not advice to buy |
| Height | 80 m above the ground | The flight in Chiapas. NOM-107 allows 122 |
| Speed | 10 m/s | The flight in Chiapas |
| Lines | One every 56 m, in two directions that cross | Half of each line repeats the one next to it |
| Points sent | 822 per m² in the worst place | Calculated |
| **On the ground, worst cover** | **33 per m²** | With 4%, the worst of six areas in Chiapas |
| On the ground, best cover | 143 per m² | With 17.4%, the best of the six |
| From one takeoff place | A square of 646 m, in 35 minutes | NOM-107 allows 457 m from the pilot |

| Area of Tamtoc | Takeoff places, at least | In the air | Batteries |
| --- | --- | --- | --- |
| 133 ha, the smallest published | 4 | 2.3 h | 8 |
| 175 ha, the largest published | 5 | 2.9 h | 10 |

- **There is room to be wrong.** It would still give 0.5 with only 0.06% of the points on the ground. In Chiapas all the points together were 250 to 560 per m², fewer than here, and it would still be enough.
- **How dense the plants of Tamtoc are is not known.** The share of points that reaches the ground is of Chiapas. In a forest of the Middle Usumacinta, [the trees hid few mounds](STATUS.md#phase-6-under-tropical-trees), and the detector held with a quarter of the points.
- The time for each turn (15 s) and for each battery (25 min) are assumed. So plan two days of flight and one more for the weather.
- With tall trees the pilot may lose sight of the drone sooner, and then more places are needed.
- **The airport of Tamuín is 12 km away.** Closer than 9.2 km would need a special authorization. Other airfields and heliports were not looked for.

**On the day:** by day, in the dry season, with less than 12 m/s of wind and more than 1.5 km of visibility. At least 30 m from people, and never over them, so with the site closed or in areas with no visitors. Takeoff only from clear places that INAH chooses. Nobody walks on the mounds, and nothing is dug, driven into the ground or picked up.

## 3. How to know if it worked

Written before any flight, like the rule of phase 4. If one of the first three fails, the data is not used.

| Test | Passes with | Why |
| --- | --- | --- |
| Ground points | 0.5 per m² or more in 95% of the squares of 50 m | Phase 4 |
| Holes | No more than 14% of the cells of 2 m with no ground point | It is what 0.5 per m² leaves when the points fall at random. In the plants they fall in groups |
| Heights | An error of 0.1 m or less, against points measured on open ground | Phase 4 held up to 0.2 m |
| Plants taken for ground | 20 sections reviewed by eye, chosen before seeing the terrain | It is the most common error of the flight in Chiapas |

Only then the detector of phase 3 runs, with its limits as they are. The result is the hits, the misses and the false marks per km², as in Stonehenge.

**Before the flight, one thing is missing:** a list with the place of each known mound. The published one has sizes and no coordinates, and the plan of the book has all rights reserved. INAH would have to share its own. It is fixed before anyone sees the LiDAR.

**What to expect:** 25 mounds outside the plaza have a published width. 17 are between 10 and 35 m, which is what the detector looks for. 6 are narrower and 2 wider, so it would miss those 8 even with perfect data. It also misses the long ones. In Stonehenge it found half. With invented mounds of these same sizes in a tropical forest, it found 37%, and it made about ten marks per km² with no mound. So before a flight, the limits have to be chosen again with known mounds of the region.

## 4. What happens with the data

- The points and the full terrain stay in `datos/`. The candidates that are not in the list go in `privado/`, and to INAH. They are not published or visited.
- INEGI receives its copy within 90 days, with the report.
- Whatever INAH says about publishing is followed.

## 5. When to stop

- INAH says no, or does not answer. There is no plan B without INAH.
- The owners of the land say no.
- The Army does not answer in its time.
- INAH already has the LiDAR. That is the best ending: the detector is tested with it.

## What to ask INAH

The text in Spanish is in the report, ready to copy. **It has not been sent.**

1. Is there already a LiDAR or a detailed terrain of Tamtoc? Can it be used for this test?
2. Which permit does a LiDAR flight need when it does not touch the ground, and who can ask for it?
3. Does it need a project approved by the Consejo de Arqueología, with an archaeologist who leads it?
4. What is the official area of the site, and who owns the land?
5. Can INAH share the places of the known mounds, and with which conditions?
6. How should what is not registered be handled, if INEGI also receives a copy?

## Not verified

- **INAH's rule for archaeological research, in force since June 2024.** Its link gives an error and the copy could not be opened. It may change steps 1 and 2.
- **The prohibition was read in a guide for conservation projects,** of 2025. The rule that it comes from was not found.
- **If NOM-107 has changed since 2019.** Only pages that are not official say that it is still in force. AFAC's times and prices were not found.
- **The price of anything.** Nobody was asked for a quote.
- **Who owns the land, the official area and the kind of plants.** The published area goes from 133 to 175 ha.
- **The dry months,** and when the road is open. In 2024 the site was closed by floods.
