#!/bin/sh
# Repeat everything from the files that are already downloaded in datos/.
# The detector keeps its limits: this measures it again, and does not adjust it.
set -e
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
python=.venv/bin/python
test -f datos/stonehenge/point_cloud_SU14sw.zip || { echo "First run: python3 scripts/download_stonehenge.py"; exit 1; }
$python scripts/build_reference.py --check
# These two do not need each other, so they run at the same time.
$python scripts/measure_density.py > /dev/null &
density=$!
$python scripts/build_terrain.py
wait $density
cp reference/result.json datos/stonehenge/result.before.json
$python scripts/detect.py measure --again
if cmp reference/result.json datos/stonehenge/result.before.json; then
    echo "The result is the same."
else
    echo "The result changed. The one before is in datos/stonehenge/result.before.json"
    exit 1
fi
$python scripts/build_report.py
