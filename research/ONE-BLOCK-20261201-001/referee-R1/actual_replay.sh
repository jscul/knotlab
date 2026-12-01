#!/usr/bin/env bash
set -eu
ulimit -v 2097152
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
r=research/ONE-BLOCK-20261201-001/referee-R1
py=.venv/bin/python

c++ -std=c++17 -O3 -shared -fPIC "$r/actual_cover.cpp" -o "$r/actual_cover.so"
"$py" -B "$r/actual_top.py" --control --limit 3 --out "$r/actual_control_pilot.json"
"$py" -B "$r/actual_top.py" --control --out "$r/actual_control.json"
PYTHONPATH=tools "$py" -B -m knotlab check --cnf 'a b c; ~a ~b ~c' --loops a b --contact c --json > "$r/actual_control_knot.json"

"$py" -B "$r/actual_top.py" --cases 'MN,1598,8;MN,1991,12' --out "$r/actual_within_pilot.json"
"$py" -B "$r/actual_top.py" --out "$r/actual_within_archive.json"
"$py" -B "$r/actual_rosters.py" --internal --participating --varied --cases 'MN,1598,8;MN,1991,12;MC-HOLD,1297,10' --out "$r/actual_rosters_pilot.json"
"$py" -B "$r/actual_rosters.py" --internal --participating --varied --out "$r/actual_rosters_archive.json"

"$py" -B "$r/actual_top.py" --all-stages --cases 'MN,2639,12;MN,1312,11;MN,1598,8;MC-HOLD,1297,10' --out "$r/actual_all_within_pilot.json"
"$py" -B "$r/actual_top.py" --all-stages --out "$r/actual_all_within_archive.json"
"$py" -B "$r/actual_rosters.py" --all-stages --varied --cases 'MN,2639,12;MN,1312,11;MN,1598,8;MC-HOLD,1297,10' --out "$r/actual_all_varied_pilot.json"
"$py" -B "$r/actual_rosters.py" --all-stages --varied --out "$r/actual_all_varied_archive.json"
"$py" -B "$r/actual_images.py" --cases 'MN,2639,12;MN,1991,12' --output "$r/actual_images_pilot.json"
"$py" -B "$r/actual_images.py" --output "$r/actual_images_archive.json"
"$py" -B "$r/actual_images.py" --all-stages --output "$r/actual_all_images_archive.json"

wide="$r/recount_wide.jsonl.gz"
wide_pilot="$r/recount_pilot_indexed.jsonl.gz"
"$py" -B "$r/actual_top.py" --inventory "$wide_pilot" --cases 'MN,1565,12;MC-HOLD,1297,12' --out "$r/actual_within_wide_pilot.json"
"$py" -B "$r/actual_rosters.py" --inventory "$wide_pilot" --cases 'MN,1565,12;MC-HOLD,1297,12' --internal --participating --varied --out "$r/actual_rosters_wide_pilot.json"
"$py" -B "$r/actual_top.py" --inventory "$wide" --all-stages --out "$r/actual_all_within_wide.json"
"$py" -B "$r/actual_rosters.py" --inventory "$wide" --internal --participating --varied --out "$r/actual_rosters_wide.json"
"$py" -B "$r/actual_rosters.py" --inventory "$wide" --all-stages --varied --out "$r/actual_all_varied_wide.json"
"$py" -B "$r/actual_images.py" --inventory "$wide" --all-stages --output "$r/actual_all_images_wide.json"

"$py" -B "$r/actual_verify.py" --limit 1 --out "$r/actual_verify_pilot.json"
"$py" -B "$r/actual_verify.py" --out "$r/actual_verify.json"
"$py" -B "$r/actual_round8.py" --starts 1751 1991 --out "$r/actual_round8_pilot.json"
"$py" -B "$r/actual_round8.py" --out "$r/actual_round8.json"
"$py" -B "$r/actual_summary.py" --inventory "$r/recount_triples.jsonl.gz" --out "$r/actual_summary.json"
