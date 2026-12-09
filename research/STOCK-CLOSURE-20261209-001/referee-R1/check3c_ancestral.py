"""Check 3c: a smaller attachable pattern holding a set's fact than the whole history prefix (check 3b): the closed stage
together with its ancestry in the history, written in the history's order.
  Start from the study's least closed stage CL (as indices of the stage P = start + accepted writes before name 200).
  Repeat until nothing is added:
    - for every chosen write, add the write that bore each of its names (the first write holding it) and the first write
      holding the pair it paid (the history's recorded payer);
    - in the history's order, for every prefix Q of the chosen writes, add every write of P inside Q's names, not chosen,
      whose law Q forces (P is faithful, so Q is faithful exactly when there is none).
  Then check, on the chosen writes in the history's order, SELF-LAYER-LAW's (i) every prefix faithful (own reader on every
  prefix), (ii) incidence, for each entrance pair inside the start knot, and (iii) one new name per write, a paid held pair,
  routed old thirds; and that the eight words are missed with every part free.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check3c_ancestral.py OUT.json IDX...
"""
from collections import deque
from itertools import combinations
from pathlib import Path
import gzip
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rlib as R   # noqa: E402

sets = json.loads(R.SETS.read_text())
res = []
for idx in [int(x) for x in sys.argv[2:]]:
    r = sets[idx]; h, S, miss = r['history'], r['set'], sorted(r['missing'])
    d = json.loads(gzip.decompress(R.history_path(h).read_bytes()))
    P = R.stage(h)
    payer = [None] + [tuple(sorted(p)) for p in d['payers'][:len(P) - 1]]
    assert all(set(payer[i]) <= set(P[i]) for i in range(1, len(P)))
    pos = {t: i for i, t in enumerate(P)}
    birth = {}
    for i, t in enumerate(P):
        for v in t:
            birth.setdefault(v, i)
    first_pair = {}
    for i, t in enumerate(P):
        for p in combinations(t, 2):
            first_pair.setdefault(p, i)
    theirs = json.loads((R.OUT / f'{idx}.json').read_text())
    CL = [tuple(t) for t in theirs[theirs['least']]['closed']]
    chosen = {pos[t] for t in CL}
    sel = R.Sel(P)
    rounds = 0
    while True:
        rounds += 1
        stack = list(chosen)
        while stack:
            i = stack.pop()
            need = {birth[v] for v in P[i]}
            if i > 0:
                need.add(first_pair[payer[i]])
            for j in need:
                if j not in chosen:
                    chosen.add(j); stack.append(j)
        order = sorted(chosen)
        added = set()
        for k in range(1, len(order) + 1):
            Q = order[:k]
            nm = {v for i in Q for v in P[i]}
            qs = set(Q)
            for j, t in enumerate(P):
                if j in qs or j in chosen or not set(t) <= nm:
                    continue
                if not sel.sat(Q, [-(t[0] + 1), -(t[1] + 1), -(t[2] + 1)]):
                    assert j < order[k - 1], 'a forced write later than the prefix'
                    added.add(j)
            if added:
                break
        if not added:
            break
        chosen |= added
    sel.close()
    order = sorted(chosen)
    H = [P[i] for i in order]
    rec = {'index': idx, 'history': h, 'set': S, 'closed_knots': len(CL), 'pattern_writes': len(H),
           'pattern_names': len({v for t in H for v in t}), 'rounds': rounds,
           'keeps_eight': R.missing_words(H, S) == miss, 'parts_free': R.parts_free(H, S),
           'every_prefix_faithful_own_reader': all(R.faithful(H[:k], seed=k)[0] for k in range(1, len(H) + 1)),
           'entrances': {}}
    for y, z in ((0, 1), (0, 2), (1, 2)):
        have = set(H)
        others = sorted({v for t in H for v in t} - {y, z})
        inc = [(i, j) for i, j in combinations(others, 2) if tuple(sorted((i, j, y))) in have and tuple(sorted((i, j, z))) in have]
        ok3 = H[0] == (0, 1, 2); present = {y, z}; held = {frozenset((y, z))}; nb = {}
        for t in H:
            if not ok3:
                break
            new = [v for v in t if v not in present]
            if len(new) > 1:
                ok3 = False; break
            if new:
                ok3 = frozenset(v for v in t if v != new[0]) in held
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
                ok3 = good
            present |= set(t); held |= {frozenset(p) for p in combinations(t, 2)}
            for v in t:
                nb.setdefault(v, set()).update(u for u in t if u != v)
        rec['entrances'][f'{y},{z}'] = {'incidence_violations': len(inc), 'pays_and_routes': ok3}
    rec['attachable_on_some_start_pair'] = (rec['keeps_eight'] and rec['every_prefix_faithful_own_reader'] and
                                            any(e['incidence_violations'] == 0 and e['pays_and_routes'] for e in rec['entrances'].values()))
    rec['pattern'] = [list(t) for t in H]
    res.append(rec)
    print(idx, h, S, 'closed', len(CL), 'pattern', len(H), 'writes on', rec['pattern_names'], 'names; eight', rec['keeps_eight'],
          'free', rec['parts_free'], 'faithful prefixes', rec['every_prefix_faithful_own_reader'],
          {k: (e['incidence_violations'], e['pays_and_routes']) for k, e in rec['entrances'].items()}, 'ATTACHABLE' if rec['attachable_on_some_start_pair'] else '', flush=True)
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + '\n')
