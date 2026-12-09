#!/bin/sh
# Run from the repository root: sh research/LIFT-KNOT-20261209-001/run.sh
D=research/LIFT-KNOT-20261209-001
mkdir -p $D/out
.venv/bin/python -B $D/bases.py $D/out/bases > $D/out/bases.log 2>&1
(for b in $D/out/bases/base_*.json; do n=$(basename $b .json); echo "$b $D/out/seen_$n.json --stages all --mode seen"; echo "$b $D/out/own_$n.json --stages all --mode own"; done
 echo "$D/out/bases/control_A_s0_b300.json $D/out/control_seen.json --stages all --mode seen") | \
  xargs -P 12 -L 1 sh -c 'prlimit --as=8589934592 .venv/bin/python -B research/LIFT-KNOT-20261209-001/lift.py "$@" > "${2%.json}.log" 2>&1' _
echo all done
