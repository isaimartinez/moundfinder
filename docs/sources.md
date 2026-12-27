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

## Other places that were considered

| What it says | Source |
| --- | --- |
| Lidar Survey of Middle Usumacinta Region, Mexico, June 2019 | [doi:10.5069/G95B00NF](https://doi.org/10.5069/G95B00NF), in OpenTopography. Its terms were not checked |
| Cahokia has more than 100 mounds, and some no longer show in LiDAR | [Cahokia: The Plazas](https://rthunen.domains.unf.edu/prehistoric/cahokia-the-plazas). Read only through a search engine |

## Flying in Mexico

| What it says | Source |
| --- | --- |
| A drone with LiDAR in Chiapas got 15 to 65 ground points per m² in six areas, at about 80 m above the ground. 1 to 4 km² in a day | Schroder and others, "UAV LiDAR Survey for Archaeological Documentation in Chiapas, Mexico", *Remote Sensing* 13, 4731, 2021. [doi:10.3390/rs13234731](https://doi.org/10.3390/rs13234731), table 3 |
| Drones are ruled by NOM-107-SCT3-2019, with classes by weight (up to 2 kg, up to 25 kg, and more) and by use | [DOF, 2019-11-14](https://dof.gob.mx/nota_detalle_popup.php?codigo=5578813). Only a summary was read |
| In Chichén Itzá, a drone needs a special permit from INAH | [Posta](https://www.posta.com.mx/yucatan/esta-permitido-sobrevolar-chichen-itza-con-un-dron-como-mr-beast/vl2038845), a newspaper. Read only through a search engine. The rule for Tamtoc was not found |
