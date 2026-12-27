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

## 30. Under tropical plants, the mounds are invented and the ground is real

No open list with the place of each mound was found for a tropical forest with open LiDAR. The one of the Middle Usumacinta has whole sites, and the one of Chactún has no terrain heights. So the mounds are added by the program: it raises the real laser points in the shape of a mound, and then looks for it.

- **What it can say:** if the holes, the slopes and the plants of a real forest hide a mound of a known size.
- **What it cannot say:** how many real mounds it would find. Real ones are eroded, cut and joined, and in Stonehenge that was the cause of 13 of the 34 misses.

## 31. The rule of the forest test

Written before the points were downloaded.

- **Place:** 24 tiles of 500 m of the Middle Usumacinta, chosen by chance among the ones with 4.4 million points or more, because plants give more returns. Nobody looks at them first.
- **Mounds:** the main test uses the published sizes of Tamtoc, only the ones with length, width and height. A second one uses round mounds of 12, 20 and 30 m, with 0.5, 1 and 2 m. The shape is a paraboloid. One mound every 95 m.
- **Under trees:** at least 70% of the ground within 20 m has a return more than 5 m above it. **Open:** 10% or less. The rest is counted apart.
- **Detector:** the one of phase 3, with the same limits. A mound is found with a mark inside its outline or up to 5 m out of it. A place where it already marks something with no mound is left out.
- **It works under trees** if it finds at least 90% of what it finds in the open, with the same mounds.
- **It is repeated** with a quarter and a sixteenth of the points, and with the ground separated again by a simple program, because that step is the one that can fail in a cheaper flight.

## 32. What the detector marks by itself there is not looked at

A mark in those tiles with no invented mound could be a real site that nobody registered, and this project does not look for them. The script only counts them. It does not save, draw or print where they are, not even in `privado/`.

## 33. What was added after the first run

The first run had an error in its summary and was repeated. Two counts were added then, so they are not part of the rule: the quarter of the places where the trees let least through, and the marks with no mound for each kind of ground. The way to say if a place is under trees also changed a little, from circles around each place to a map of cells of 2 m, and moved 2 of the 200 places. The hits stayed within 5 of the first run.

## 34. Cambodia is not the next step

Archaeoscape was the only set found with mounds and terrain under tropical trees. Its license, its form and part of its paper were read on 2026-12-27. It would answer part of the question, and there is a better one to ask for first.

- **Access:** the form asks for an affiliation, a position, a supervisor and their email, and a confirmation that the institution supports the request. The license itself says "individuals or entities", so a person alone could ask EFEO. Only the owner can sign.
- **"Mound" is not the same thing there.** The class also has the banks of canals and reservoirs. With the published numbers, 8.6% of 888 km² for 14,400 mounds, the average is 5,300 m², like a circle of 82 m. The detector looks for 10 to 35 m. The average is pulled up by the big ones, and how many small ones there are is not published.
- **No laser points.** The terrain is already made, and the holes under the trees are filled. So the density cannot be tested again, and nobody can see where the ground was not measured.
- **The outlines were drawn mostly from the same LiDAR,** with some checks on the ground. A mound that LiDAR does not show can be missing, so the hits would look better than they are.
- **What is good:** the places are removed, and the authors say that most of what is there is drawn. That would allow counting false marks without finding anybody's site.
- **What the license asks:** no commercial use, no search for the places, and no sharing of any part. Only numbers could go in this repository, and no picture.

**Chactún goes first.** (Its buildings were measured after this was written, and [it is not worth asking for either](#36-chactún-is-not-asked-for).) It is in Mexico, under forest, with buildings and platforms drawn apart from each other. It has two of the same limits: the outlines come from the same LiDAR, with 22% of the buildings checked on the ground, and the size of its buildings was not checked against the detector.

## 35. The rule to say if Chactún is worth asking for

Written before any size was seen. The open outlines have no heights and no places, so this only says if the buildings have the size and the shape that the detector looks for.

- **A building** is one connected part of the mask. The ones cut by the edge of their tile are left out and counted, because their size is not known.
- **It fits** if its width is 10 to 35 m and its roundness is 0.8 or more, the limits of phase 3 with no change. The width is that of a circle with the same area.
- **Two readings of the width.** The detector measures at half the height, and an outline is at the foot. A wall that goes straight up has the same width in both. A mound shaped like a paraboloid has 0.71 of it. The result is given with both, and the rule uses the one with fewer.
- **It stands alone** if no other building fills half or more of any of the 16 parts of the ring where the detector looks for lower ground. It is counted apart, because the detector asks for it too.
- **It is worth asking** if 500 or more buildings fit and stand alone. With 500, a share of hits is known within about 4 points. With fewer, INAH's list of Tamtoc is a better thing to ask for.

## 36. Chactún is not asked for

By the rule above, 256 buildings fit and stand alone, and 500 were needed. `scripts/chactun.py` measured it on 2026-12-27, and `reference/chactun_result.json` has all the numbers.

| Of 5,240 whole buildings | Read as a straight wall | Read as a mound |
| --- | --- | --- |
| 10 to 35 m wide | 3,866 | 2,709 |
| And round enough | 517 | 305 |
| **And alone** | **406** | **256** |

- **The size is right and the shape is not.** The middle one is 14.6 m wide, but only 19% are as round as the detector asks. They are long, like houses. In Tamtoc, 14 of the 25 mounds with a published length and width are round enough.
- **The heights of the whole area would not change it.** The edge of the tiles cuts 2,328 parts, and buildings that touch count as one. With the same share of the 9,303 buildings that the authors drew, it would be about 454 as mounds, and 721 as straight walls.
- **Asking less roundness would give enough.** With 0.7 there are 518, and with 0.5 there are 1,214, as mounds. This was looked at after the rule was applied, so it does not change the answer. It would also be another detector, and this one already makes about ten marks per km² with no mound in the forest.
- **What was not measured:** the heights. A real building that has fallen can be rounder in the terrain than in its outline.

**So the next thing to ask for is INAH's list of Tamtoc,** as the rule said. It has the shapes that this detector is for.

## 37. What a public repository shows, and what it does not

All the history was reviewed on 2026-12-27, before making it public: 117 versions of files, the images, the commit messages and what GitHub shows.

- **It has no position of the 17 false marks,** as coordinates of the country or of the sheet. The search was tested first with positions that it had to find. No image marks them.
- **But the code and the LiDAR are both open, so a person who runs the detector gets the same marks.** Nothing in git can prevent that. It is one of the most studied places of England, 14 of the 17 are works, a bank or a barrow already known, and the relief is already public. The three not known are only candidates.
- **The same is true for the forest.** The script does not save the marks, but it could be changed to do it. That LiDAR was already published by the archaeologists who study the region.
- **So the rule about coordinates covers what this repository says, and not what others can calculate.** The README asks who runs it not to publish the marks.

## 38. The rule to make the detector better

Written on 2026-12-27, before any change was tried. The owner asked for a better quality of what it finds.

- **The first detector and its result stay as they are:** 36 of 70, with 1.1 false marks per km². That was a test, and nothing later replaces it.
- **The north half is not new any more.** Its misses and its false marks were looked at. So the whole sheet of Stonehenge is now for adjusting, and nothing measured in it is a final result.
- **Five groups.** The sheet is cut in squares of 1 km, and they are shared among five groups with about the same number of barrows. Each group is marked by a detector that was made with the other four, limits included. The old way of adjusting is measured in the same way, to compare the two.
- **What is compared:** the barrows found with the same false marks, 1.1 per km², and the false marks with the same barrows found.
- **It is better** if it finds at least 10 more of the 144 barrows with no more false marks than the old one.
- **Only the shape of the ground is used.** What stands on it, like trees and roofs, would help in Stonehenge and not in a forest.
- **It has to keep working where the project wants to go:** with 0.5 ground points per m², and under the trees of the Middle Usumacinta, where it must find more of the invented mounds of Tamtoc with no more marks per km² that have no mound. That forest is not used to adjust it.
- **The final test is a sheet that nobody has looked at,** measured once, with everything frozen before.

## 39. The rule of the final test

Written before the LiDAR of these sheets was downloaded. `scripts/exam.py` does it.

- **Place:** SU14se and SU14ne, the sheets to the east and northeast of the one of Stonehenge. Nobody looked at their terrain. A quick count of the official mapping gives about 62 and 47 barrows that stand.
- **Why these:** their barrows were mapped from 2000 to 2002, with no LiDAR. Other places with as many barrows, like the South Downs, were mapped in 2023, and that list could come from the same data that is tested.
- **What it cannot say:** they are the same kind of ground as Stonehenge. A good result there does not prove that it works in another country.
- **Both detectors are frozen** in `reference/detector.json` and `reference/detector_2.json`, and the list of barrows is built with the rule of phase 1, with no change.
- **It is counted as in phase 3,** without the 60 m next to the edge of each sheet, where a candidate has no ground around it to compare with.
- **The second one is better** if, in the two sheets together, it finds more barrows with no more false marks.
- **It is measured once,** and the result is published, whatever it is.
- The script was tried first with the sheet of Stonehenge, and gave the list, the terrain and the numbers that are in git.

## 40. The second detector is the one to use, and it did not pass as better

In the final test both found 64 of 104, and the second one made 46 false marks and not 92. The rule asked for more barrows found, so by the rule it is not better, and it is not called that way. It is the one to use because half of the false marks is half of the places that somebody has to check.

The limit is not changed after the result. With a stricter one it would have found 60 with only 20 false marks, but that was seen after, and needs another new sheet to be believed. These two sheets are not new any more.
