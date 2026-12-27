# Sources

Read on 2026-12-26. "Declared" means that the source says it, and that it was not measured here.

## Elevation data

| Data | Source | Resolution | Terms |
| --- | --- | --- | --- |
| INEGI's catalog of elevation models | [Relieve continental, downloads](https://www.inegi.org.mx/temas/relieve/continental/#descargas) | | [Free use](https://www.inegi.org.mx/inegi/terminos.html), also commercial, with credit to INEGI |
| LiDAR terrain model, edition 2012: F14B81F3, F14B22C3, F14A29E1 and F14B84B1. Downloaded to read their metadata | The same catalog, by sheet | 5 m. The files have centimeters, and the metadata declares 1 m of vertical resolution | The same |
| Terrain model, edition 2026, sheet F14B81A1. Downloaded to read its metadata | The same catalog | 5 m, from satellite photos | The same |
| Terrain model, edition 2026, sheet F14D41C1 | [Its page](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551181225) | 1.5 m, from satellite photos | The same |
| Continuo de Elevaciones Mexicano 4.0 | [Its page](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551151600) | 15 m | The same |
| OpenTopography | [Its catalog](https://portal.opentopography.org/API/otCatalog), asked for the zone of Tamtoc | No point cloud | Not used |
| NASA G-LiHT | [CMR](https://cmr.earthdata.nasa.gov/search/), asked for the zone of Tamtoc | No data there | Not used |

Credit: Fuente: INEGI, Modelos Digitales de Elevación de Alta Resolución LiDAR, 2012.

## INEGI's LiDAR

| What it confirms | Source |
| --- | --- |
| Minimum average densities of 0.018 (ALS40), 0.020 (ALS50-II) and 0.035 (ALS60) points per m². 0.433 in the flights that Fugro made in 2007. INEGI's flights went from 2004 to 2010 | [Proceso y ajuste de nube de puntos LiDAR en el INEGI](https://cloud.sdsc.edu/v1/AUTH_opentopography/www/shortcourses/15_NPAC/Presentacion_Taller_Nube_de_Puntos_INEGI.pdf), slides by INEGI |
| Points of plants, buildings and flying objects are removed to make the terrain model | [Modelo digital de elevación de alta resolución LiDAR](https://www.inegi.org.mx/contenidos/temas/mapas/relieve/continental/metadatos/lidar_alta_resolucion.pdf) |
| The classification is made by a program and then by hand | Metadata of sheet F14B81F3 |
| Coverage is partial | [Fichas técnicas](https://www.inegi.org.mx/contenidos/temas/relieve/continental/doc/fichas_tecnicas.pdf) |
| A mound of Tres Zapotes was classified as vegetation. The point cloud often had less than one point per m² | Venter, Shields and Cuevas Ordóñez, "Mapping Matacanela", *Ancient Mesoamerica* 29(1), 2018. [doi:10.1017/S0956536117000128](https://doi.org/10.1017/S0956536117000128). The case is a personal communication from Loughlin, of 2014 |

## Tamtoc

| What it confirms | Source | Terms |
| --- | --- | --- |
| About 60 mounds, 23 of them in the Plaza Ceremonial | Corona Lozada, Osorio Cemé, Mendoza Cruz and Arias Ramos, [Catálogo cerámico de Tamtok](https://revistas.inah.gob.mx/index.php/arqueologia/article/download/22205/23707/46287), INAH, first page. It is a catalog of ceramics and has no plan of the site | Only cited |
| About 60 mounds, and large hills that are generally natural | Stresser-Péan and Stresser-Péan, *Tamtok, sitio arqueológico huasteco*, vol. I, 2001, [chapter III](https://books.openedition.org/cemca/4333) | The text, under the OpenEdition Books license. Images, all rights reserved |
| 56 mounds in seven groups, with the approximate sizes of those outside the plaza | The same book, [chapter VI](https://books.openedition.org/cemca/4336) | The same |
| Round mounds of the plaza with an average of 11.5 m, and others of 12 by 16 m | The same book, [chapter XIV](https://books.openedition.org/cemca/4345) | The same |
| Position of Tamtoc and Tamohi | [OpenStreetMap](https://www.openstreetmap.org/way/27038659), and [Wikipedia](https://es.wikipedia.org/wiki/Tamtoc) for Tamtoc | ODbL and CC BY-SA |

## Other sites

| What it says | Source |
| --- | --- |
| El Sabinito is open to the public, with more than 600 structures, two large round buildings and a pyramid | [INAH](https://lugares.inah.gob.mx/en/zonas-arqueologicas/zonas/1828-el-sabinito.html). Read only through a search engine: the site did not open from here |
| Positions of El Sabinito and Balcón de Montezuma | OpenStreetMap and Wikipedia |
| Position of Las Flores | Wikipedia, in English |

## Stonehenge

| What it says | Source | Terms |
| --- | --- | --- |
| 231 scheduled monuments with "barrow" in their name, between 51.14 and 51.22 N, and 1.74 and 1.90 W. Asked for on 2026-12-26 | National Heritage List for England, [public map service](https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/arcgis/rest/services/National_Heritage_List_for_England_NHLE_v02_VIEW/FeatureServer/6) | Open Government Licence. Crown Copyright, Historic England |
| One outline for each barrow, in the project "Stonehenge World Heritage Site", of 2002. 330 barrows in the sheet. Asked for on 2026-12-26 | Aerial Investigation Mapping, [public map service](https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/arcgis/rest/services/HE_AIM_data/FeatureServer). [Report 133/2002](https://historicengland.org.uk/research/results/reports/133-2002), not read | Open Government Licence. Historic England 2026 |
| Point cloud SU14sw, flown on 2021-04-04. 188.2 MB. sha256 `7c61a5838529bd43387a3fbc6a8b8efe0a6dea6f1386b99c089e0598e8fcb0a6`. Downloaded on 2026-12-26 | National LIDAR Programme, Environment Agency, from [Defra Survey Data Download](https://environment.data.gov.uk/survey) | Open Government Licence, as said in [its record](https://www.data.gov.uk/dataset/f0db0249-f17b-4036-9e65-309148c97ce4/national-lidar-programme) |

### The final test

| What it says | Source | Terms |
| --- | --- | --- |
| Point cloud SU14se, flown on 2021-04-04. 232.7 MB. sha256 `1b8225655a49601e847a293c08f26517b07fb0bb499a711efde1eb8a8418bd5c`. Downloaded on 2026-12-27 | National LIDAR Programme, Environment Agency, from [Defra Survey Data Download](https://environment.data.gov.uk/survey) | Open Government Licence |
| Point cloud SU14ne, flown on 2021-04-04. 173.3 MB. sha256 `2db840774b0ece81286f152eb982e8f989e942106d1c0edb258fd5052132f18b`. Downloaded on 2026-12-27 | The same | Open Government Licence |
| The barrows of both sheets, from the same two lists as in Stonehenge. Asked for on 2026-12-27 | Aerial Investigation Mapping and National Heritage List for England, Historic England, from the services above | Open Government Licence. Historic England 2026 |

## Other places that were considered

| What it says | Source |
| --- | --- |
| Chactún, in Campeche, under tropical forest: 9,303 buildings and 2,110 platforms in 130 km². The open files (CC BY 4.0) have views of the LiDAR and no terrain heights. The heights exist, with 12.8 ground points per m², and are not public, to prevent looting. A person who wants them writes to ZRC SAZU with the topic and goals of the project. Only the outlines were downloaded, on 2026-12-27: 4.7 MB, 2,094 tiles of 240 m at 0.5 m, with no places. sha256 `6472715da999c5962249f00be955e68acbde4694d5858a8a32fca3b2027006f4` | Kokalj and others, *Scientific Data* 10, 558 (2023). [doi:10.1038/s41597-023-02455-x](https://doi.org/10.1038/s41597-023-02455-x). Searched by words on 2026-12-27, not read whole. The data: [doi:10.6084/m9.figshare.22202395](https://doi.org/10.6084/m9.figshare.22202395) |
| Archaeoscape, in Cambodia: 31,141 outlines in 888 km² (the paper also says 31,411 and 31,144), 14,400 of them mounds. Terrain at 0.5 m, with no place and no laser points. Only for people who accept its license and are given access. [What was decided](decisions.md#34-cambodia-is-not-the-next-step). Nothing was asked for, accepted or downloaded | EFEO. [The paper](https://arxiv.org/abs/2412.05203), in part, and [the license and the form](https://archaeoscape.ai/data/2024/request), whole. Read on 2026-12-27 |
| Northern Guatemala: 61,480 structures. The places were changed on purpose, and there is no terrain | [doi:10.5061/dryad.k51j708](https://doi.org/10.5061/dryad.k51j708), CC0. Only its record was read, and the number comes from a search engine |
| Romania: burial mounds with outlines, in land with few trees. The terrain is given only by request | [doi:10.5281/zenodo.3628795](https://doi.org/10.5281/zenodo.3628795), CC BY 4.0. Only its record was read |
| Cahokia has more than 100 mounds, and some no longer show in LiDAR | [Cahokia: The Plazas](https://rthunen.domains.unf.edu/prehistoric/cahokia-the-plazas). Read only through a search engine |

## The tropical forest

| What it says | Source | Terms |
| --- | --- | --- |
| Lidar Survey of Middle Usumacinta Region, Mexico, flown from 2019-06-09 to 2019-06-18. 943 km², 17.9 points per m². It comes classified. 24 tiles, 459 MB, and the index of tiles. Downloaded on 2026-12-27 | Inomata, T. (2022), National Center for Airborne Laser Mapping. Distributed by OpenTopography. [doi:10.5069/G95B00NF](https://doi.org/10.5069/G95B00NF) | CC BY 4.0 |
| How it was flown and classified, and its error against 962 points measured on the ground: 0.02 m | [Report of the survey](https://object.cloud.sdsc.edu/v1/AUTH_opentopography/www/metadata/MX19_Inomata_metadata.pdf), 2020 | Only cited |
| How to download single tiles from the index | OpenTopography, [guide of 2025-11-24](https://opentopography.org/node/3598) | Only cited |
| The published database of the region has whole sites, not single mounds | Inomata and others, *Nature Human Behaviour* 5, 2021. [doi:10.1038/s41562-021-01218-1](https://doi.org/10.1038/s41562-021-01218-1). The article was searched, and the database was not opened | Only cited |

## Flying in Mexico

All of it was read on 2026-12-27. The laws and official rules are public texts.

| What it says | Source | How it was read |
| --- | --- | --- |
| Drones are forbidden in archaeological zones, LiDAR included, unless INAH gives permission and NOM-107 is followed | *Herramientas para la protección técnica y legal de los bienes muebles y de los asociados a inmuebles competencia del INAH*, [2025](https://conservacion.inah.gob.mx/pdf/herramientas/cuadernillo_herramientas_2025.pdf), page 27, note 2. It is a guide for conservation projects | The note, directly |
| Permission to take data from the air: what it covers, papers, times, the opinion of SEDENA, the copy of the data, and the permission needed over archaeological zones (article 32, I, j) | INEGI, *Norma para la Autorización de Levantamientos Aéreos y Levantamientos de Información Geográfica en el Territorio Nacional*, [DOF, 2024-02-13](https://dof.gob.mx/nota_detalle_popup.php?codigo=5716684) | Directly, articles 1 to 44 |
| Drones by weight, registration, pilot, insurance, manual, heights and distances. The position of the airport of Tamuín. It does not mention archaeological zones | NOM-107-SCT3-2019, [DOF, 2019-11-14](https://dof.gob.mx/nota_detalle_popup.php?codigo=5578813) | The main numbers, directly. The rest, in a summary of the full text |
| Who can explore monuments, and the penalties: articles 30, 31, 32 and 47. It does not mention drones or remote sensing | [Ley Federal sobre Monumentos y Zonas Arqueológicos, Artísticos e Históricos](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFMZAAH.pdf), last reform of 2025-11-14 | Directly |
| A new rule for archaeological research is in force since 2024-06-11 | INAH, [bulletin 343](https://inah.gob.mx/boletines/entra-en-vigor-nueva-norma-para-la-investigacion-arqueologica-en-mexico) | The bulletin. **The rule itself could not be opened** |
| Tamtoc opened again on 2024-12-29, after floods closed the road | INAH, bulletin 787 of 2024 | Through a search engine |
| Tamtoc has 133 ha, and other sources say up to 175 | *La Jornada*, 2006, and other press | Through a search engine. The official area was not found |
| A drone with LiDAR in Chiapas: 80 m high, 10 m/s, 15 to 65 ground points per m² and 4 to 17.4% of the points on the ground, in six areas. With permission of INAH and with the communities. Low plants taken for ground are its most common error | Schroder and others, "UAV LiDAR Survey for Archaeological Documentation in Chiapas, Mexico", *Remote Sensing* 13, 4731, 2021. [doi:10.3390/rs13234731](https://doi.org/10.3390/rs13234731), table 3. CC BY | The table and part of the text |
| Zenmuse L2: 905 g, 240,000 pulses per second, 70 degrees to the sides. Matrice 350 RTK: 6.47 kg with batteries, up to 12 m/s of wind | The maker's pages: [L2](https://enterprise.dji.com/zenmuse-l2/specs), [Matrice 350](https://enterprise.dji.com/matrice-350-rtk/specs) | In a summary of each page |
| INAH uses a drone with LiDAR of its own in Uxmal | INAH, [bulletin about Uxmal](https://www.inah.gob.mx/boletines/con-el-promeza-el-inah-emprende-estudios-de-digitalizacion-ineditos-en-la-zona-arqueologica-de-uxmal-en-yucatan) | Through a search engine |
