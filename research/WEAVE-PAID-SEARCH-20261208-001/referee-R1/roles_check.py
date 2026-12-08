"""Referee R1: the roles claim (stretch 0 of sample 0, up to eight births, per kept stage as the study counts):
the centre as free name always meets A and never B; a partner meets B on 122 and A on 651, never both.
Run from the repository root: .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/roles_check.py"""
import json, sys
from collections import Counter, deque
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_lib import load_base, selvage_windows, Menu, author_key, allowed_patterns, Table, conds, births_and_closes, pairs_of
base = load_base(0); w = selvage_windows(base)[0]; menu = Menu(base, 60, w); al = allowed_patterns(base, list(w))
frontier, tested, tally = deque([()]), set(), Counter()
for depth in range(1, 9):
    nxt, seen = deque(), set()
    while frontier:
        seq = frontier.popleft()
        born, closes, _ = births_and_closes(seq, 60)
        new = 60 + len(born)
        tab = None
        held = {p for k in base + list(seq) for p in pairs_of(k)}
        for t in sorted(menu.offers(seq)):
            if new not in t and all(v >= 60 for v in t) and len(closes) >= 2:
                ks, ren = author_key(seq, 60)
                key = (ks, tuple(sorted(ren.get(v, v) for v in t)))
                if key not in tested:
                    tested.add(key)
                    tab = tab or Table(w, born, al)
                    res = conds(tab, list(seq), t)
                    centre = [c for c in t if tuple(sorted(v for v in t if v != c)) not in held]
                    assert len(centre) == 1
                    for f, r in res.items():
                        role = 'centre' if f == centre[0] else 'partner'
                        tally[(role, 'A' if r['A'] else '-', 'B' if r['B'] else '-')] += 1
            if depth < 8:
                c = seq + (t,); k = author_key(c, 60)[0]
                if k not in seen:
                    seen.add(k); nxt.append(c)
    frontier = nxt
rows = {' '.join(k): v for k, v in sorted(tally.items())}
print(rows)
(HERE / 'roles_check.json').write_text(json.dumps(rows, indent=1) + '\n')
