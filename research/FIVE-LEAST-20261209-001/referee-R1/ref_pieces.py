"""Is every unordered stage 'in pieces' because ONE knot shares no pair with the rest, or can the pieces be larger?
Reads the authors' check outputs (order flags) and recomputes the pieces with code written here.
Usage: ref_pieces.py OUT.json"""
import json, sys
from collections import Counter
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
def pieces(kn):
    kn = [tuple(k) for k in kn]; P = [set(combinations(k, 2)) for k in kn]
    left = set(range(len(kn))); out = []
    while left:
        s = left.pop(); comp = {s}; todo = [s]
        while todo:
            x = todo.pop()
            for y in list(left):
                if P[x] & P[y]:
                    left.discard(y); comp.add(y); todo.append(y)
        out.append(len(comp))
    return sorted(out)
res = {}
for cell in ('eq_same_10', 'eq_same_11', 'eq_opp_11', 'neq_11'):
    rows = [r for p in sorted((HERE.parent / 'out/checks').glob(f'{cell}_p*.json')) for r in json.loads(p.read_text())]
    un = [r for r in rows if r['pair_rule_order'] is None]
    sizes = Counter(tuple(pieces(r['stage_knots'])) for r in un)
    single = sum(1 for r in un if 1 in pieces(r['stage_knots']))
    k019 = sum(1 for r in un if [0, 1, 9] in r['stage_knots'] and pieces([k for k in r['stage_knots'] if k != [0, 1, 9]]) == [len(r['stage_knots']) - 1]) if cell == 'eq_same_10' else None
    res[cell] = {'unordered': len(un), 'with_a_lone_knot': single, 'piece_patterns': {str(k): v for k, v in sizes.most_common(8)}, 'lone_knot_is_019': k019}
    print(cell, res[cell], flush=True)
Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + '\n')
