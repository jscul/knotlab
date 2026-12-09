"""Referee R1: the matched controls whose five-name part reads 24 words or fewer at the end: is that part a kind
(24 words, every part free, two conditions), and what did it read at 150 names?
  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/control_parts.py
"""
from itertools import combinations, product
from pathlib import Path
import json, sys
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_traj import regrow, add_knot, describe, assume  # noqa: E402
ROOT = Path(__file__).resolve().parents[3]
rows = {}
for f in (ROOT / 'research/KIND-RATE-20261209-001/out').glob('rate_A_*.json'):
    for r in json.loads(f.read_text())['rows']:
        rows[r['seed']] = r
d = json.loads((HERE / 'out/fwd_A.json').read_text())
out = []
for r in d:
    hits = [(e, p) for e in r['sets'] if e.get('control') for p, v in e['control']['five_parts_at_end'].items() if v <= 24]
    if not hits:
        continue
    start, acc = regrow('A', r['seed'])
    b150 = rows[r['seed']]['reads']['150']['births']
    s150, send = Solver(name='m22'), Solver(name='m22')
    for k in start + acc[:b150]: add_knot(s150, k)
    for k in start + acc: add_knot(send, k)
    for e, p in hits:
        S = [int(x) for x in p.split()]
        w150 = {w for w in product((0, 1), repeat=5) if s150.solve(assumptions=assume(S, w))}
        wend = {w for w in product((0, 1), repeat=5) if send.solve(assumptions=assume(S, w))}
        out.append({'seed': r['seed'], 'control': e['control']['set'], 'part': S, 'at_150': describe(w150, 5), 'at_end': describe(wend, 5)})
        print(out[-1])
(HERE / 'out/control_parts.json').write_text(json.dumps(out, indent=1) + '\n')
