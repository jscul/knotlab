"""Referee R1: one cell of the independent encoding. From the repository root:
  .venv/bin/python -B research/PARITY-STAGE-20261208-001/referee-R1/cell.py CLASS N SOLVER [sym] [inside]
'sym' adds the authors' symmetry clause (re-implemented); 'lex' adds my lex-leader clauses ('lexout': on outside names only); 'inside' forbids
knots inside S. Default: none of them.
Appends one JSON line to referee-R1/out/cells.jsonl. A found stage is checked by brute force and by growth.faithful.
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ref   # noqa: E402

cls, n, solver = sys.argv[1], int(sys.argv[2]), sys.argv[3]
sym = 'sym' in sys.argv[4:]
inside = 'inside' in sys.argv[4:]
lex = 'lex' in sys.argv[4:] or 'lexout' in sys.argv[4:]
lex_S = 'lexout' not in sys.argv[4:]
out, secs, ncl, nv = ref.solve(n, cls, solver=solver, symmetry=sym, forbid_inside=inside, lex=lex, lex_S=lex_S)
rec = {'class': cls, 'n': n, 'solver': solver, 'symmetry': sym, 'lex': lex, 'lex_on_S': lex and lex_S, 'forbid_inside': inside, 'clauses': ncl, 'vars': nv,
       'sat': bool(out), 'seconds': secs}
if out:
    st = out[0]
    ok, bad = ref.faithful_brute(st)
    sol = ref.solutions(n, st)
    rec.update(stage=[list(t) for t in st], brute_faithful=ok, gate_faithful=ref.gate_faithful(st),
               projection_S=ref.projection(sol, (0, 1, 2, 3)),
               class_ok=ref.projection(sol, (0, 1, 2, 3)) == sorted(ref.CLASSES[cls]))
(HERE / 'out').mkdir(exist_ok=True)
with open(HERE / 'out' / 'cells.jsonl', 'a') as f:
    f.write(json.dumps(rec) + '\n')
print(json.dumps(rec))
