"""Referee brute-force check of the two fixed 14-name control stages (class on the stated set, faithfulness), from the
closure record (STOCK-CLOSURE out/7.json, reverse closed) and the PARITY-STAGE 21-knot even stage plus (0,8,12), (0,12,13).
Usage: ref_controls.py OUT.json"""
import json, sys
from pathlib import Path
from ref_common import classify, solutions, words_on, faithful_states
ROOT = Path(__file__).resolve().parents[3]
d = json.loads((ROOT / 'research/STOCK-CLOSURE-20261209-001/out/7.json').read_text())
rev = d['reverse'] if isinstance(d['reverse'], dict) else eval(d['reverse'])
EVEN = [(0,3,10),(0,3,11),(0,8,11),(0,8,9),(0,9,10),(2,9,10),(1,2,9),(1,2,7),(1,6,9),(1,6,11),(1,7,11),(2,5,7),(2,5,10),
        (3,4,10),(3,4,6),(3,4,7),(3,7,11),(4,5,7),(4,5,10),(6,8,9),(6,8,11)]
cases = [('closure 14-name stage', [tuple(k) for k in rev['closed']], d['set'], d['pin']),
         ('built 14-name stage', EVEN + [(0,8,12),(0,12,13)], [12,13,1,2,3], None)]
out = []
for name, kn, S, pin in cases:
    names = sorted({v for k in kn for v in k}); m = {v: i for i, v in enumerate(names)}
    kk = [tuple(sorted(m[v] for v in k)) for k in kn]
    X = solutions(len(names), kk)
    SS = sorted(m[v] for v in S)
    cl = classify(words_on(X, SS), [names[i] for i in SS])
    r = {'case': name, 'names': len(names), 'knots': len(kn), 'set': sorted(S), 'pin': pin, 'classes': cl,
         'faithful': faithful_states(X, range(len(names)), kk), 'states': int(len(X))}
    out.append(r); print(r)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, default=list) + '\n')
