# Decisions

All are from 2026-12-26. The owner decided 8 and 9, and has not reviewed the rest.

## 1. First name, and visibility

`tamtoc-lidar` until [decision 8](#8-a-new-name-and-the-whole-world), private, in the account `isaimartinez`. The name only has a site that is open to the public.

## 2. Documents in English, and the report in Spanish

The owner's other repositories have their code, docs and commits in English, so this one does too. The report in `reporte/index.html` will be in Spanish, because it is for the owner. The folders `datos/`, `privado/` and `reporte/` keep the names of the original request.

## 3. Status goes in `docs/`

The request said `STATUS.md`. It is in `docs/STATUS.md`, as in the owner's other repositories.

## 4. No page yet

`reporte/index.html` is for the maps, and phase 0 has none. It is created in phase 2.

## 5. Only products called LiDAR count

Since 2024, INEGI publishes models of 5 m and 1.5 m made from satellite photos, in the same web folder as the LiDAR ones. A photo sees the top of the plants and not the ground under them, so they do not answer the question.

## 6. An empty search needs a control

`scripts/check_inegi.py` first asks for a sheet that is known to have LiDAR. If that one comes back empty, the script ends with an error. It was seen failing with a sheet that has none.

## 7. Published sizes, and not the plans

`reference/tamtoc_mounds.csv` has the sizes written in the book of the French mission. Its drawings are "all rights reserved", so they are not in the repository. The book says that several are approximate, so they would have to be checked before using them as a reference.

## 8. A new name, and the whole world

The owner asked for a new name and for a scope that is not only the Huasteca. They chose `moundfinder`, over `tlaltel` and `bare-earth`, because it says what it does and names no place.

The scope grows in places, not in purpose: it still looks only for mounds that are already known.

## 9. Stonehenge is the first site

Chosen by the owner over these two:

| Site | For | Against |
| --- | --- | --- |
| **Stonehenge, England** | An official and open list of barrows with outlines, and open LiDAR | Open grass, not tall plants. No sample was downloaded yet |
| Cahokia, United States | More than 100 earth mounds | No official list to download was found, and the LiDAR catalog did not answer |
| Middle Usumacinta, Mexico | An archaeological point cloud of 2019, and a terrain more like the Huasteca | No public list was found, and the positions of its sites are sensitive |

The Usumacinta is still a good second site, to see if the detector survives a tropical place.

## 10. One phase about density

The owner's goal is to map the Huasteca with a drone. So phase 4 takes the dense data and removes points little by little, until the detector fails. That number goes into the flight plan. Without it, the flight would be a guess.

## 11. The phases have new numbers

The original request had phases 0 to 3 for Tamtoc. Now 0 is what was done there, 1 checks the data and the reference of Stonehenge, 2 joins the old 1 and 2, 3 is the same, and 4 and 5 are new.

## 12. The mapping is the reference, not the protected list

The National Heritage List puts up to 18 barrows in one outline. The Aerial Investigation Mapping draws them one by one, so it can say if a detector found each one. It was drawn from aerial photographs: only 1 of its 460 drawings of barrows names LiDAR as a source, so it does not repeat the data that is tested.

The protected list is used to check it. That check found 37 protected records with no barrow drawn, which are now in the reference as "listed".

## 13. Which barrows should show

Only the ones that the mapping draws as a raised shape and records as an earthwork, without the words levelled, destroyed, uncertain or conjectural. Disc, saucer and pond barrows are out, because they are low or hollow. The rule was written before the terrain was seen.

## 14. North and south, not east and west

The first cut left 104 standing barrows on one side and 40 on the other. The line at northing 142000 leaves 74 and 70. It was changed before the terrain was seen.

## 15. laspy, and not PDAL

The owner accepted PDAL. Homebrew could not install it without unlinking `fbthrift`, and it wanted to update 42 packages that have nothing to do with this. laspy reads the point cloud and stays inside `.venv`.

## 16. The coordinates of these barrows are in git

They come from an official and open list, so the rule about possible sites does not cover them. Any candidate that is not in that list goes in `privado/`.

## 17. The north half is not drawn

The report only has the south half, where the detector is adjusted. Seeing the north half would let the rules be made for it, without wanting to. For the same reason the stone circle is not in the page: it is about 200 m north of the line.

## 18. The page hides the known barrows at first

If the outlines are there from the start, the eye finds a mound inside each one. The owner looks first, and compares after.

The page marks only what is in the official lists. It does not point at anything else, and it has no coordinates.

## 19. How a hit and a false mark are counted

Written in `scripts/detect.py` before the first run. A mark counts if its centre is inside the outline of a standing barrow, or up to 5 m out of it. Marks on any other record, or in a place protected as a barrow, count as nothing. Two marks on one barrow are one hit. Everything else is false.

## 20. The north half is measured once

The script refuses to change the limits after the north half has been measured. Seven clear barrows were missed for being narrow, and a lower limit would find them. It was not changed: a test that is used to adjust is not a test.

## 21. A limit for the greatest width

The first version had none, and gave 28 false marks in the south, many of them natural hills. With a limit of 35 m, and rounder shapes, it gave 5. This was done looking only at the south half.

## 22. The false marks are not drawn

The report says how many there are and what they look like, but not where. Three of them are not explained, and the rule about possible sites covers them. The map of the north half only marks barrows of the official lists.

## 23. When a density works and when it fails

Written before the first run of phase 4. The detector and its limits are the ones of phase 3 and do not change. Ground points are removed at random, five times for each density, and the terrain is built again each time.

- **Works:** in the north half it finds at least 90% of what it finds with all the points, with no more than 1.5 times the false marks. It uses the mean of the five times.
- **Fails:** it finds less than half of what it finds with all the points.
- **By width:** the same 90%, only over the barrows that it finds with all the points, in the two halves together. One half has too few of each width.

## 24. The advice is 0.5, and not the lowest that works

By the rule of decision 23, 0.06 works in the north half. It is not the advice, for three reasons: the south half would not pass at 0.06, the barrows of 10 to 20 m need 0.5, and with height errors of 0.2 m it gives four times the false marks.

## 25. Two ways to fill the holes

The way of phase 2 averages the neighbors, and with few points it leaves gaps. Below 0.2 points per m² a flat triangle between each three points is used. It was compared with the first way at three densities, and tested with a plane and a mound whose answer is known.

## 26. The flight is planned over Tamtoc, and nothing around it

It is known, open to the public and looked after by INAH, and it has published sizes to compare with. A flight over an area with no known site would be a search, and this project does not do that.

## 27. INAH goes first

The rules of flying do not mention archaeology, so a person could have all the papers of AFAC and still be breaking INAH's rule. INEGI's rule sends the person who asks to get that permission too. And INAH may already have the data.

## 28. The law does not say if a LiDAR flight is a "work", and the plan takes that it is

Article 30 of the monuments law talks about material works. A flight touches nothing. But the penalty is prison, and INAH's guide includes LiDAR in its prohibition. So the plan asks first, and does not use the doubt in its favor.

## 29. Ten times more points than needed

The plan has to give 5 ground points per m² under the worst cover of Chiapas, and not 0.5. The plants of Tamtoc are not known, the points fall in groups between the leaves, and the calculation was not compared with a real flight.
