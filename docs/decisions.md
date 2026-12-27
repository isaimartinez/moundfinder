# Decisions

Taken during phase 0, on 2026-12-26. The owner has not reviewed them yet.

## 1. Name and visibility

`tamtoc-lidar`, private, in the account `isaimartinez`. The name only has a site that is open to the public.

## 2. Documents in English, and the report in Spanish

The owner's other repositories have their code, docs and commits in English, so this one does too. The report in `reporte/index.html` will be in Spanish, because it is for the owner. The folders `datos/`, `privado/` and `reporte/` keep the names of the original request.

## 3. Status goes in `docs/`

The request said `STATUS.md`. It is in `docs/STATUS.md`, as in the owner's other repositories.

## 4. No page yet

`reporte/index.html` is for the maps, and phase 0 has none. It is created in phase 2.

## 5. Only products called LiDAR count

Since 2024, INEGI publishes models of 5 m and 1.5 m made from satellite photos, in the same web folder as the LiDAR ones. A photo sees the top of the plants and not the ground under them, so they do not answer the question.

## 6. An empty search needs a control

`scripts/check_coverage.py` first asks for a sheet that is known to have LiDAR. If that one comes back empty, the script ends with an error. It was seen failing with a sheet that has none.

## 7. Published sizes, and not the plans

`reference/tamtoc_mounds.csv` has the sizes written in the book of the French mission. Its drawings are "all rights reserved", so they are not in the repository. The book says that several are approximate, so phase 3 would need to check if they are precise enough.
