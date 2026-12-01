#!/usr/bin/env bash
set -euo pipefail

out="$1"
deadline="$2"
shift 2
probe="research/EVERY-TAKE-20261201-001/referee-R1/omitted_probe.py"
plan="research/EVERY-TAKE-20261201-001/referee-R1/omitted_plan.json"
entry=(.venv/bin/python -B "$probe" read "$plan")
ulimit -v 1464843
ulimit -c 0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mapfile -t jobs < <("${entry[@]}" --list "$@")
(set -o noclobber; : > "$out")
end=$((SECONDS + deadline))
TIMEFORMAT='elapsed=%R s'

for job in "${jobs[@]}"; do
    remaining=$((end - SECONDS - 2))
    if ((remaining <= 0)); then
        break
    fi
    allowance=$((remaining < 60 ? remaining : 60))
    printf '%s remaining=%ds case-limit=%ds\n' "$job" "$remaining" "$allowance" >&2
    rc=0
    started=$SECONDS
    time timeout --foreground --kill-after=2s "$allowance" "${entry[@]}" --case "$job" >> "$out" || rc=$?
    if ((rc != 0)); then
        IFS=: read -r start take alternative <<< "$job"
        status='unread: reader failed'
        if ((rc == 124 || rc == 137)); then
            status='unread: time limit'
        fi
        if [[ "$take" == control ]]; then
            printf '{"start":%d,"status":"%s","exit_code":%d,"seconds":%d}\n' \
                "$start" "$status" "$rc" "$((SECONDS - started))" >> "$out"
        else
            printf '{"start":%d,"departure":[%d,%d],"status":"%s","exit_code":%d,"seconds":%d}\n' \
                "$start" "$take" "$alternative" "$status" "$rc" "$((SECONDS - started))" >> "$out"
        fi
    fi
done
