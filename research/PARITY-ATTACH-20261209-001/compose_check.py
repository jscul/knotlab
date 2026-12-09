"""Post-close check of the advisor's by-hand claim: two copies of the 21-knot stage laid along the shared held pair (0, 8)
give a faithful stage whose six names {1, 2, 3, 1', 2', 3'} hold exactly the even words, every five-name part free; and the
second copy can be laid on (0, 8) one write at a time in its attachable order. Run from the repository root:
  .venv/bin/python -B research/PARITY-ATTACH-20261209-001/compose_check.py
"""
from itertools import combinations
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/PARITY-STAGE-20261208-001'))
from orders import growth   # noqa: E402
sys.path.insert(0, str(ROOT / 'research/KINDS-UP-20261208-001'))
import kinds as K   # noqa: E402

BASE = [(0, 3, 10), (0, 3, 11), (0, 8, 11), (0, 8, 9), (0, 9, 10), (2, 9, 10), (1, 2, 9), (1, 2, 7), (1, 6, 9), (1, 6, 11), (1, 7, 11),
        (2, 5, 7), (2, 5, 10), (3, 4, 10), (3, 4, 6), (3, 4, 7), (3, 7, 11), (4, 5, 7), (4, 5, 10), (6, 8, 9), (6, 8, 11)]
att = json.loads((HERE / 'out/attach.json').read_text())
order = [tuple(k) for k in next(e for e in att[0]['entrance_pairs'] if e['pair'] == [0, 8])['order']]
stage = [tuple(sorted(k)) for k in BASE]
m = {0: 0, 8: 8}; nxt = 12; grown = True
for k in order:
    for v in k:
        if v not in m:
            m[v] = nxt; nxt += 1
    stage.append(tuple(sorted(m[v] for v in k)))
    grown = grown and growth.faithful(stage)
S = [1, 2, 3, m[1], m[2], m[3]]
st = K.Stage(stage); miss = st.missing(S); parts = [len(st.missing([v for v in S if v != u])) for u in S]; st.close()
res = {'knots': len(stage), 'names': len({v for k in stage for v in k}), 'faithful': growth.faithful(stage), 'second_copy_grown_write_by_write': grown,
       'six_names': S, 'missing': len(miss), 'missing_all_odd': all(w.count('1') % 2 for w in miss), 'five_name_parts_missing': parts}
(HERE / 'compose_check.json').write_text(json.dumps(res, indent=1) + '\n')
print(res)
