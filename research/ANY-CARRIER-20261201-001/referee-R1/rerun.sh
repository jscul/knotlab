#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
py=../../../.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
ulimit -v 1953125
TIMEFORMAT='pilot %3R s'

time "$py" -B minimal_audit.py --pilot > /dev/null
"$py" -B minimal_audit.py > minimal_audit.json
time "$py" -B pair_audit.py --pilot --output pair_audit_pilot.json
"$py" -B pair_audit.py --output pair_audit.json
time "$py" -B top_audit.py --limit-per-class 32 > top_audit_pilot.json
"$py" -B top_audit.py > top_audit.json
"$py" -B top_audit_controls.py > top_audit_controls.json
time "$py" -B role_audit.py --pilot --output role_audit_pilot.json
"$py" -B role_audit.py --output role_audit.json
time "$py" -B role_audit.py --survivors --pilot --output role_audit_survivors_pilot.json
"$py" -B role_audit.py --survivors --output role_audit_survivors.json
time "$py" -B role_audit.py --two-takes --pilot --output role_audit_two_takes_pilot.json
"$py" -B role_audit.py --two-takes --output role_audit_two_takes.json
time "$py" -B role_audit_engine.py --pilot --output role_audit_engine_pilot.json
"$py" -B role_audit_engine.py --output role_audit_engine.json
time "$py" -B pair_audit_laws.py --pilot --output pair_audit_laws_pilot.json
"$py" -B pair_audit_laws.py --output pair_audit_laws.json
time "$py" -B pair_audit_laws.py --pilot --ordering-survivors role_audit_survivors.json --output pair_audit_survivors_pilot.json
"$py" -B pair_audit_laws.py --ordering-survivors role_audit_survivors.json --output pair_audit_survivors.json
time "$py" -B obstruction_audit.py --pilot > /dev/null
"$py" -B obstruction_audit.py > obstruction_audit.json
time "$py" -B four_triple_bound.py --first 1 > /dev/null
"$py" -B four_triple_bound.py --write > /dev/null
time "$py" -B five_orbits.py --block-limit 1 > /dev/null
"$py" -B five_orbits.py --output five_orbits.json > /dev/null
time "$py" -B record_audit.py --pilot
"$py" -B record_audit.py
PYTHONPATH=../../../tools "$py" -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json > top_relation.json
