"""Ask INEGI's catalog which elevation models exist for Tamtoc and its neighbors.

Needs only Python 3 and a connection. It ends with an error if the control sheet,
which is known to have LiDAR, comes back empty: then an empty answer proves nothing.
"""

import json
import sys
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

URL = "https://www.inegi.org.mx/app/api/productos/interna_v2/componente/mapas/lista/resultados/"
CONTROL = "F14A36D3"  # INEGI's own example of a LiDAR sheet
SHEETS = {
    "F14D11": "Tamtoc and Tamohi",
    "F14B81": "north",
    "F14B82": "northeast",
    "F14D12": "east",
    "F14D21": "south",
    "F14C19": "west",
}
LIMIT = 100  # results in one answer


def search(text: str) -> list[dict]:
    query = {
        "enti": "", "muni": "", "loca": "", "tema": "193", "titg": None, "esca": None,
        "form": "", "edic": "", "seri": "", "prog": None, "clave": "", "rango": "",
        "busc": text, "tipoB": 2, "adv": False, "wordag": "", "mkeys": "", "mageo": "",
        "formIncl": "", "formExcl": "", "orden": 4, "desc": True, "pag": 0, "tam": LIMIT,
    }
    request = urllib.request.Request(
        URL, json.dumps(query).encode(),
        {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    return answer["list"]["mapas"] if answer.get("success") else []


def kind(title: str) -> str:
    if "LiDAR" in title:
        return "5 m, LiDAR"
    if "1.5 metros" in title:
        return "1.5 m, not LiDAR"
    if "5m" in title:
        return "5 m, satellite and airborne sensors"
    return "1:50 000 model"


def main() -> int:
    keys = [CONTROL, *SHEETS]
    with ThreadPoolExecutor(4) as pool:
        found = dict(zip(keys, pool.map(search, keys)))

    if not any("LiDAR" in item["titulo"] for item in found[CONTROL]):
        print(f"The control sheet {CONTROL} came back with no LiDAR. The search is not working.")
        return 1
    print(f"Control {CONTROL}: {len(found[CONTROL])} files, with LiDAR. The search works.")
    for key, place in SHEETS.items():
        counts = Counter((kind(item["titulo"]), item["edicion"]) for item in found[key])
        cut = f" (first {LIMIT})" if len(found[key]) == LIMIT else ""
        print(f"\n{key}, {place}: {len(found[key])} files{cut}")
        for (name, edition), number in sorted(counts.items()):
            print(f"  {number:>3}  {name}, edition {edition}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
