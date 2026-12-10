"""Referee R1: regrow histories with the frozen growers and store their knots (for the feature reader).
  prlimit --as=8589934592 .venv/bin/python -B research/FIRST-FORCE-20261210-001/referee-R1/ref_hist.py LAW SEEDS OUT.json
"""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_reader import regrow  # noqa: E402

law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
out = {}
for sd in seeds:
    start, acc = regrow(law, sd)
    out[str(sd)] = {'start': [list(k) for k in start], 'acc': [list(k) for k in acc]}
    Path(outp).write_text(json.dumps(out) + '\n')
    print(sd, flush=True)
