"""Check 3b: is there an attachable pattern that holds a native set's fact? The obvious candidate is the history itself:
the prefix of the set's history up to the write that completes its eight missed words, written in its own order, launched
on an entrance pair inside the start knot (0, 1, 2) (the first write (0, 1, 2) then pays it with a fresh third).
Conditions of SELF-LAYER-LAW proof.md part 2, checked with the referee's own code:
  (i) every prefix faithful: each history prefix is a whole gated stage; re-read here by the own reader on every prefix
      for the sets named in FULL_IDXS, and on 12 evenly spaced prefixes for the rest;
  (ii) no pair (i, j) other than y, z with (i, j, y) and (i, j, z) both written;
  (iii) each later write has at most one name not yet present, pays a held pair (or the entrance pair) without it, and an
        old third is reached from the paid pair by a route of partners through present names.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check3b_history_prefix.py OUT.json FULL_IDXS
"""
from collections import deque
from itertools import combinations
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rlib as R   # noqa: E402

sets = json.loads(R.SETS.read_text())
full = {int(x) for x in sys.argv[2].split(',') if x}
stages = {}
res = []
for idx, r in enumerate(sets):
    h, S, miss = r['history'], r['set'], sorted(r['missing'])
    if h not in stages:
        stages[h] = R.stage(h)
    P = stages[h]
    assert P[0] == (0, 1, 2)
    wl = [[R.L(v, int(b)) for v, b in zip(S, w)] for w in miss]
    sel = R.Sel(P)
    lo, hi = 0, len(P)          # least c with P[:c] missing all eight words
    while lo < hi:
        mid = (lo + hi) // 2
        if any(sel.sat(range(mid), lits) for lits in wl):
            lo = mid + 1
        else:
            hi = mid
    sel.close()
    H = P[:lo]
    assert R.missing_words(H, S) == miss and R.parts_free(H, S)
    rec = {'index': idx, 'history': h, 'set': S, 'prefix_writes': len(H), 'prefix_names': len({v for t in H for v in t}),
           'entrances': {}}
    for y, z in ((0, 1), (0, 2), (1, 2)):
        have = set(H)
        others = sorted({v for t in H for v in t} - {y, z})
        inc = [(i, j) for i, j in combinations(others, 2) if tuple(sorted((i, j, y))) in have and tuple(sorted((i, j, z))) in have]
        ok3 = True; present = {y, z}; held = {frozenset((y, z))}; nb = {}
        for k, t in enumerate(H):
            new = [v for v in t if v not in present]
            if len(new) > 1:
                ok3 = False; break
            if new:
                good = frozenset(v for v in t if v != new[0]) in held
            else:
                good = False
                for p in combinations(t, 2):
                    if frozenset(p) not in held:
                        continue
                    third = next(v for v in t if v not in p)
                    seen = set(p); dq = deque(p)
                    while dq and not good:
                        v = dq.popleft()
                        for w in nb.get(v, ()):
                            if w == third:
                                good = True; break
                            if w not in seen and w in present:
                                seen.add(w); dq.append(w)
                    if good:
                        break
            if not good:
                ok3 = False; break
            present |= set(t); held |= {frozenset(p) for p in combinations(t, 2)}
            for v in t:
                nb.setdefault(v, set()).update(u for u in t if u != v)
        rec['entrances'][f'{y},{z}'] = {'incidence_violations': len(inc), 'example': inc[:3], 'pays_and_routes': ok3}
    ks = range(1, len(H) + 1) if idx in full else sorted({max(1, len(H) * q // 12) for q in range(1, 13)})
    rec['prefixes_read'] = len(ks)
    rec['prefixes_faithful'] = all(R.faithful(H[:k])[0] for k in ks)
    rec['attachable_on_some_start_pair'] = rec['prefixes_faithful'] and any(
        e['incidence_violations'] == 0 and e['pays_and_routes'] for e in rec['entrances'].values())
    res.append(rec)
    print(idx, h, S, len(H), rec['prefix_names'], {k: (e['incidence_violations'], e['pays_and_routes']) for k, e in rec['entrances'].items()},
          rec['prefixes_faithful'], rec['attachable_on_some_start_pair'], flush=True)
summ = {'sets': len(res), 'attachable_on_some_start_pair': sum(r['attachable_on_some_start_pair'] for r in res),
        'by_law': {L: sum(r['attachable_on_some_start_pair'] for r in res if r['history'].startswith(L)) for L in ('A_', 'W_')},
        'all_pay_and_route': all(e['pays_and_routes'] for r in res for e in r['entrances'].values()),
        'all_prefixes_read_faithful': all(r['prefixes_faithful'] for r in res)}
print(json.dumps(summ))
Path(sys.argv[1]).write_text(json.dumps({'summary': summ, 'rows': res}, indent=1) + '\n')
