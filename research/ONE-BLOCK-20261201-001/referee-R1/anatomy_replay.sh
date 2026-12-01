#!/usr/bin/env bash
set -euo pipefail

# Run from the repository root.
folder=research/ONE-BLOCK-20261201-001/referee-R1
scratch=$(mktemp -d "$folder/anatomy_scratch.XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
export OMP_NUM_THREADS=1
ulimit -v 2097152
py=.venv/bin/python
run=(/usr/bin/time -f 'elapsed=%es peak_kb=%M')

"${run[@]}" "$py" -B "$folder/anatomy_pairs.py" --limit 4000 > "$scratch/pair_pilot.json"
"${run[@]}" "$py" -B "$folder/anatomy_pairs.py" > "$folder/anatomy_pairs.json"
c++ -O3 -std=c++20 -Wall -Wextra "$folder/anatomy_rosters.cpp" -o "$scratch/read"
for length in 12 27 40; do
    "${run[@]}" "$scratch/read" "$length" > "$scratch/candidates"
    "${run[@]}" "$py" -B "$folder/anatomy_controls.py" "$length" < "$scratch/candidates"
done
"$py" -B "$folder/anatomy_controls.py" 12 --exclusions > "$scratch/pins"
"$scratch/read" table < "$scratch/pins" > "$scratch/pin_rosters"
"$scratch/read" 12 > "$scratch/transfer_rosters"
cmp "$scratch/pin_rosters" "$scratch/transfer_rosters"
for length in {7..40}; do
    "${run[@]}" "$scratch/read" "$length" > "$scratch/candidates"
    "${run[@]}" "$py" -B "$folder/anatomy_controls.py" "$length" < "$scratch/candidates"
done > "$folder/anatomy_chain.jsonl"

for name in G5 'two G5 sharing a block' six; do
    "${run[@]}" "$py" -B "$folder/anatomy_controls.py" "$name" --exclusions > "$scratch/pins"
    "${run[@]}" "$scratch/read" table < "$scratch/pins" > "$scratch/candidates"
    "${run[@]}" "$py" -B "$folder/anatomy_controls.py" "$name" < "$scratch/candidates"
done > "$folder/anatomy_controls.jsonl"

"$py" -B - "$folder" <<'PY'
import json
from pathlib import Path
import sys

folder = Path(sys.argv[1])
chain = {r['case']: r for r in map(json.loads, (folder / 'anatomy_chain.jsonl').read_text().splitlines())}
archive = json.loads((folder.parent / 'out/chain_sign.json').read_text())
assert sorted(map(int, chain)) == list(range(7, 41))
for length, count in archive.items():
    assert (chain[length]['strict_rosters'], chain[length]['sign_pairs']) == (count['triples'], count['sign pairs'])
controls = {r['case']: r for r in map(json.loads, (folder / 'anatomy_controls.jsonl').read_text().splitlines())}
archive = json.loads((folder.parent / 'out/seeded_controls.json').read_text())
assert set(archive) == set(controls)
for name, count in archive.items():
    for new, old in (('strict_rosters', 'triples'), ('sign_pairs', 'sign pairs'),
                     ('binding_sets', 'any binding set'), ('compatible_triples_through_sign', 'most compatible triples')):
        assert controls[name][new] == count[old]
PY
