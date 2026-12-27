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
