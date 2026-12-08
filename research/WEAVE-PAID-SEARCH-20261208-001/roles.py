"""Which free name meets which condition: A, B, C on stretch 0 of sample 0, by the free name's place in the close.

The centre of a close is the name whose two partners were not held together before it. Every close with three upper-born
names after two earlier closes, up to the given number of births, is tested with each free name (exact.conditions, the
first version), and tallied by (births, centre or partner, operands sharing a knot or apart, A, B, C).
Run from the repository root:
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/roles.py 0 0 8
"""
import sys, json
from collections import deque, Counter
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from search import Growth, sample, prefix_at, windows, moves, canonical
from exact import Stage, allowed_patterns, conditions
seed, wi, B = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
base = prefix_at(sample(seed), 60); n = 60
w = windows(Growth.replay(base), 6)[wi]
allowed = allowed_patterns(base, list(w))
seen = {frozenset()}; frontier = deque([()]); tally = Counter(); tested = set()
for depth in range(1, B + 1):
    nxt = deque()
    while frontier:
        seq = frontier.popleft()
        g = Growth.replay(list(base) + list(seq))
        born, closes = [], []
        for k in seq:
            if max(k) >= n and max(k) not in born: born.append(max(k))
            else: closes.append(k)
        st = None
        for t in moves(g, w, n):
            if t[-1] < len(g.incident) and all(v >= n for v in t) and len(closes) >= 2:
                key = (canonical(seq, n), canonical(seq + (t,), n))
                if key not in tested:
                    tested.add(key)
                    # centre: the name of t whose pair of other names is not held before (the close joins the partners)
                    held = {frozenset(p) for k in list(base) + list(seq) for p in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2]))}
                    centre = [c for c in t if frozenset(v for v in t if v != c) not in held]
                    st = st or Stage(w, born, allowed)
                    res = conditions(st, list(seq), t, closes)
                    for f, (a, b, c) in res.items():
                        role = 'centre' if centre == [f] else ('partner' if len(centre) == 1 else 'unclear')
                        p, q = [v for v in t if v != f]
                        share = any(p in k and q in k for k in list(seq))
                        tally[(depth, role, 'share' if share else 'apart', a, b, c)] += 1
            if depth < B:
                child = seq + (t,); ck = canonical(child, n)
                if ck not in seen: seen.add(ck); nxt.append(child)
    frontier = nxt
rows = [list(k) + [tally[k]] for k in sorted(tally)]
for row in rows: print(row)
import pathlib
(pathlib.Path(__file__).resolve().parent / 'roles.json').write_text(json.dumps({'seed': seed, 'stretch': wi, 'births': B, 'rows': rows}, indent=1) + '\n')
