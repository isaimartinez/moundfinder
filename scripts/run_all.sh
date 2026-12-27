#!/bin/sh
# Repeat everything from the files that are already downloaded in datos/.
# The detector keeps its limits: this measures it again, and does not adjust it.
#
#   scripts/run_all.sh           two or three minutes
#   scripts/run_all.sh density   also removes points, in about 15 minutes
#   scripts/run_all.sh forest    also tests it under tropical trees, in about 25
#   scripts/run_all.sh exam      also repeats the final test, in about five
set -e
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
python=.venv/bin/python
test -f datos/stonehenge/point_cloud_SU14sw.zip || { echo "First run: python3 scripts/download_stonehenge.py"; exit 1; }
$python scripts/build_reference.py --check
$python scripts/flight_plan.py --check
# These do not need each other, so they run at the same time.
$python scripts/measure_density.py > /dev/null &
density=$!
# The outlines of Chactún are optional: docs/sources.md says where they come from.
chactun=
if [ -f datos/chactun/masks.zip ]; then
    cp reference/chactun_result.json datos/stonehenge/before.chactun_result.json
    { $python scripts/chactun.py check && $python scripts/chactun.py > /dev/null; } &
    chactun=$!
fi
$python scripts/build_terrain.py
wait $density
same() {
    if cmp "reference/$1" "datos/stonehenge/before.$1"; then
        echo "$1 is the same."
    else
        echo "$1 changed. The one before is in datos/stonehenge/before.$1"
        exit 1
    fi
}
if [ -n "$chactun" ]; then
    wait $chactun
    same chactun_result.json
fi
cp reference/result.json datos/stonehenge/before.result.json
cp reference/detector_2.json datos/stonehenge/before.detector_2.json
$python scripts/better.py adjust > /dev/null &
second=$!
$python scripts/detect.py measure --again
same result.json
wait $second
same detector_2.json
$python scripts/better.py check
if [ "$1" = density ]; then
    cp reference/density_result.json datos/stonehenge/before.density_result.json
    $python scripts/thin.py
    same density_result.json
    cp reference/density_result_2.json datos/stonehenge/before.density_result_2.json
    $python scripts/thin.py --second
    same density_result_2.json
fi
if [ "$1" = forest ]; then
    cp reference/forest_result.json datos/stonehenge/before.forest_result.json
    $python scripts/forest.py check
    $python scripts/forest.py > /dev/null
    same forest_result.json
    cp reference/forest_result_2.json datos/stonehenge/before.forest_result_2.json
    cp reference/forest_result_2_strict.json datos/stonehenge/before.forest_result_2_strict.json
    $python scripts/forest.py check --second
    $python scripts/forest.py --second > /dev/null
    same forest_result_2.json
    $python scripts/forest.py --strict > /dev/null
    same forest_result_2_strict.json
fi
if [ "$1" = exam ]; then
    cp reference/exam_result.json datos/stonehenge/before.exam_result.json
    cp reference/exam_after.json datos/stonehenge/before.exam_after.json
    $python scripts/exam.py measure --again > /dev/null
    same exam_result.json
    $python scripts/exam.py after > /dev/null
    same exam_after.json
fi
$python scripts/build_report.py
