#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
python="$repo/.venv/bin/python"
runner="$repo/scripts/longrun.py"
out="$here/recount_rerun"
mkdir -p "$out"
g++ -O3 -std=c++20 -shared -fPIC -march=native "$here/lower_search.cpp" -o "$here/lower_search.tmp.so"
mv "$here/lower_search.tmp.so" "$here/lower_search.so"
"$python" -B "$here/lower_controls.py"
"$python" -B "$here/lower_sign_control.py"
"$python" -B "$here/lower_predicate_controls.py"
PYTHONPATH="$repo/tools" "$python" -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json > "$here/lower_nae_check.json"
run_panel() {
  local name=$1 panel=$2 shard=$3 slices=$4 group=$5
  if [[ ! -e "$out/$name/job.json" ]]; then
    "$python" -B "$runner" launch "$here/recount_job.py" --out "$out/$name" --unit "every-take-lower-$name" --prepare-only \
      --workers 1 --case-timeout 150 --case-mem 1450M --mem-max 3G --retry memory,timeout,crashed \
      --param panel="$panel" --param shard="$shard" --param slices="$slices" --param group="$group"
  fi
  "$python" -B "$runner" run --out "$out/$name" --foreground
}
(run_panel saved saved_dev 0 1 1 && run_panel depart-a-of3 dev_other 0 3 1) &
first=$!
(run_panel signs weighted_sign 0 1 1 && run_panel depart-b-of3 dev_other 1 3 1 && \
 run_panel weighted-b-of3 weighted_rest 1 3 6) &
second=$!
(run_panel weighted-a-of3 weighted_rest 0 3 6 && run_panel depart-c-of3 dev_other 2 3 1 && \
 run_panel weighted-c-of3 weighted_rest 2 3 6) &
third=$!
wait "$first"
wait "$second"
wait "$third"
runs=("$out/saved" "$out/signs" "$out/weighted-a-of3" "$out/weighted-b-of3" "$out/weighted-c-of3"
      "$out/depart-a-of3" "$out/depart-b-of3" "$out/depart-c-of3")
shopt -s nullglob
for config in "$out/repair/job.json" "$out"/repair-*/job.json; do
  [[ -f "$config" ]] || continue
  repair=${config%/job.json}
  "$python" -B "$runner" run --out "$repair" --foreground
  runs+=("$repair")
done
"$python" -B "$here/recount_compare.py" "${runs[@]}" --output "$out/summary.json" --missing-keys "$out/missing.json"
if [[ $(<"$out/missing.json") != '[]' ]]; then
  digest=$(sha256sum "$out/missing.json")
  digest=${digest%% *}
  name="repair-wide-$digest"
  keys="$out/$name-keys.json"
  if [[ ! -f "$keys" ]]; then cp "$out/missing.json" "$keys"; fi
  cmp -s "$out/missing.json" "$keys"
  if [[ ! -f "$out/$name/job.json" ]]; then
    "$python" -B "$runner" launch "$here/recount_heavy.py" --out "$out/$name" --unit "every-take-lower-repair-${digest:0:12}" --prepare-only \
      --workers 1 --case-timeout 420 --case-mem 2250M --mem-max 3500M --param "keys=recount_rerun/$name-keys.json"
    "$python" -B "$runner" run --out "$out/$name" --foreground
    runs+=("$out/$name")
  fi
fi
"$python" -B "$here/recount_compare.py" "${runs[@]}" --output "$out/summary.json" \
  --missing-keys "$out/missing.json" --sign-out "$out/signs.jsonl.gz" --inventory "$out/inventory.jsonl.gz"
if [[ $(<"$out/missing.json") != '[]' ]]; then
  "$python" -B -c 'import json,sys; print(len(json.load(open(sys.argv[1]))),"scheduled stages remain unread",file=sys.stderr)' "$out/missing.json"
  exit 1
fi
"$python" -B "$here/recount_sign_coverage.py" "$here/recount_sign.jsonl.gz" "$out/signs.jsonl.gz" \
  "$out/summary.json" --output "$out/sign_coverage.json"
"$python" -B "$here/recount_witness.py" "${runs[@]}" --output "$out/carrier_witness.json"
"$python" -B "$here/recount_strength.py" "${runs[@]}" --output "$out/strength.json"
"$python" -B "$here/recount_small_stage.py" "$out/inventory.jsonl.gz" --output "$out/stage_witness_3878.json"
"$python" -B "$here/recount_route_witness.py" "$out/inventory.jsonl.gz" --output "$out/history_witness_388.json"
