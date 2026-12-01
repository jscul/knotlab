#!/usr/bin/env bash
# Run from the repository root after generating stages.jsonl.gz.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../.." && pwd)
python="$root/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 1572864
scratch=$(mktemp -d "$here/first_layer_run.XXXXXX")
finish() {
    if [[ -d "$scratch" ]]; then
        rm -f "$scratch"/pilot{0,1,2}.{gz,log} "$scratch"/full{0,1,2}.{gz,log} \
              "$scratch"/audit_pilot.json "$scratch"/first_layer_search.so
        rmdir "$scratch" 2>/dev/null || true
    fi
}
trap finish EXIT
c++ -std=c++20 -O3 -march=native -fPIC -shared "$here/first_layer_search.cpp" -o "$scratch/first_layer_search.so"
mv "$scratch/first_layer_search.so" "$here/first_layer_search.so"
for phase in pilot full; do
    flags=()
    if [[ $phase == pilot ]]; then flags=(--limit 100); fi
    pids=()
    for shard in 0 1 2; do
        "$python" -B "$here/first_layer.py" "$here/stages.jsonl.gz" "$scratch/$phase$shard.gz" \
            --chunk "$shard/3" "${flags[@]}" > "$scratch/$phase$shard.log" &
        pids+=("$!")
    done
    failed=0
    for pid in "${pids[@]}"; do
        wait "$pid" || failed=1
    done
    if ((failed)); then
        echo "One or more $phase reads failed." >&2
        exit 1
    fi
    tail -qn 1 "$scratch/$phase"{0,1,2}.log
done
"$python" -B "$here/first_layer_audit.py" "$scratch/pilot0.gz" --partial --output "$scratch/audit_pilot.json"
"$python" -B "$here/first_layer_audit.py" "$scratch"/full{0,1,2}.gz \
   --combined "$scratch/first_layer_stages.jsonl.gz" --output "$scratch/first_layer_counts.json"
"$python" -B - "$scratch" <<'PY'
import json
from pathlib import Path
import sys
root = Path(sys.argv[1])
data = json.loads((root / 'first_layer_counts.json').read_text())
if data['archive mismatches']:
    raise ValueError(data['archive mismatches'])
times = {phase: [json.loads((root / f'{phase}{i}.log').read_text().splitlines()[-1])
                 for i in range(3)] for phase in ['pilot','full']}
times['maximum simultaneous compute processes'] = 3
times['per-process virtual-memory ceiling KiB'] = 1572864
times['pilot allocation'] = 'first 100 distinct ordered stages in each of the three fixed partitions'
(root / 'first_layer_performance.json').write_text(json.dumps(times,indent=2)+'\n')
PY
for product in first_layer_stages.jsonl.gz first_layer_counts.json first_layer_performance.json; do
    mv "$scratch/$product" "$here/$product"
done
"$python" -B "$here/first_layer_controls.py" --pilot
"$python" -B "$here/first_layer_controls.py"
