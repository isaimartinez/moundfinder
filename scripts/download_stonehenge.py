"""Download the point cloud of Stonehenge (sheet SU14sw) into datos/.

Source: Environment Agency, National LIDAR Programme, flown in 2021.
The server does not say the size, so the download stops at 1 GB.
"""

import hashlib
import http.client
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

URL = (
    "https://environment.data.gov.uk/tiles/collections/survey/"
    "national_lidar_programme_point_cloud/2021/1/SU1040"
)
OUT = Path(__file__).resolve().parent.parent / "datos" / "stonehenge" / "point_cloud_SU14sw.zip"
LIMIT = 1_000_000_000
TRIES = 3


def fetch(part: Path) -> tuple[int, str]:
    """Download the file once. Return its size and its sha256."""
    request = urllib.request.Request(URL, headers={"User-Agent": "lidar-research-script/1.0"})
    size, digest = 0, hashlib.sha256()
    with urllib.request.urlopen(request, timeout=120) as reply, part.open("wb") as file:
        while block := reply.read(1 << 20):
            size += len(block)
            if size > LIMIT:
                raise SystemExit("Stopped: more than 1 GB.")
            digest.update(block)
            file.write(block)
    return size, digest.hexdigest()


def main() -> int:
    if OUT.exists():
        print(f"{OUT.name} is already there. Nothing was downloaded.")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    part = OUT.with_suffix(".part")
    # The server cannot continue a download that was cut, so each try starts again.
    for attempt in range(1, TRIES + 1):
        try:
            size, digest = fetch(part)
            with zipfile.ZipFile(part) as archive:
                names = archive.namelist()
                broken = archive.testzip()
            if broken:
                raise zipfile.BadZipFile(f"{broken} is damaged")
        except (OSError, http.client.HTTPException, zipfile.BadZipFile) as error:
            print(f"Try {attempt} of {TRIES} failed: {type(error).__name__}", flush=True)
            time.sleep(10 * attempt)
            continue
        part.rename(OUT)
        print(f"{OUT.name}: {size / 1e6:.1f} MB, sha256 {digest}")
        print("Inside:", *names)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
