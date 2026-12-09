"""Referee R1, check 1 (last cell): every kind made in one write at a newborn's birth (at 150 names and new by 650) on
the histories given. At the birth R: the kind's words equal f(O, p, q) read just before; each parent set O + {v} (v a
parent not in O) misses the kind's eight missed words with v in the newborn's place and its value flipped, and its state
(kind, part constrained, implied knot); the follower twins and whether each was a standing offer on (p, q) just before.
Usage: check_onewrite.py OUT.json LAW:SEED:HISTFILE ..."""
from itertools import product
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as L  # noqa: E402

outp = sys.argv[1]
res = []
for spec in sys.argv[2:]:
    law, seed, hf = spec.split(':', 2)
    seed = int(seed)
    start, acc, _ = L.load(hf)
    H = L.Hist(start, acc)
    S_ = L.Sel(H)
    st = json.loads((HERE.parent / 'out' / f'nb_{law}_{seed}.json').read_text())[0]
    ks = [(m['set'], m['birth'], '150') for m in st['made'] if m['writes_to_150'] == 1]
    ks += [(e['set'], e['first_change'], 'new') for e in st['new_kinds'] if e['first_is_newborn'] and e['made_at'] == e['first_change']]
    for S, R, where in ks:
        n = H.fresh[R]
        p, q = sorted(set(acc[R - 1]) - {n})
        O = [v for v in S if v != n]
        w = L.to_last(S, n, S_.words(R, S))
        f = L.f_newborn(S_, R - 1, O, p, q)
        missed = set(product((0, 1), repeat=5)) - set(w)
        parents = {}
        for v in (p, q):
            if v in O:
                continue
            P5 = sorted(O + [v])
            pw = L.to_last(P5, v, S_.words(R - 1, P5))
            flipped = {o[:4] + (1 - o[4],) for o in missed}
            free_parts = all(len(S_.words(R - 1, [u for u in P5 if u != x])) == 16 for x in P5)
            g = L.grade(S_.words(R - 1, P5))
            parents[v] = {'misses_flipped_8': not (flipped & set(pw)), 'allowed': len(pw), 'kind': bool(g) and g[0] != 'odd',
                          'constrained_part': not free_parts}
        G = L.Gate(H.knots(R - 1))
        twins = []
        for z in sorted(G.fol.get((p, q), ())):
            if z in S:
                continue
            T = sorted(O + [z])
            g = L.grade(S_.words(R - 1, T))
            if g and g[0] != 'odd':
                twins.append({'z': z, 'offer_open': L.to_last(T, z, S_.words(R - 1, T)) == f})
        res.append({'law': law, 'seed': seed, 'set': S, 'birth': R, 'where': where, 'newborn': n, 'pair': [p, q],
                    'birth_is_f': w == f, 'kind_after': bool(L.grade(S_.words(R, S))), 'parent_in_O': [v for v in (p, q) if v in O],
                    'parents': {str(k): v for k, v in parents.items()}, 'twins': twins,
                    'pair_refused_before': G.refused(p, q)})
Path(outp).write_text(json.dumps(res, indent=1) + '\n')
for r in res:
    print(r['seed'], r['birth'], r['where'], r['set'], r['pair'], 'f', r['birth_is_f'], 'kind', r['kind_after'], 'pin-in-O', r['parent_in_O'],
          r['parents'], 'twins', r['twins'])
