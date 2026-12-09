"""Referee R1: standing offers at 650 births on one history (every kind of the study's census at 650, every name, every
held pair it follows), with my own plain solver and gate, against the study's offers_end.
Usage: check_offers650.py LAW SEED HISTFILE OUT.json"""
from itertools import product
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as L  # noqa: E402

law, seed, hf, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
t0 = time.time()
start, acc, _ = L.load(hf)
H = L.Hist(start, acc)
st = json.loads((HERE.parent / 'out' / f'nb_{law}_{seed}.json').read_text())[0]
stored = None
for f in (HERE.parents[2] / 'research/KIND-RATE-20261209-001/out').glob(f'rate_{law}_*.json'):
    for r in json.loads(f.read_text())['rows']:
        if r['seed'] == seed:
            stored = r['reads']['150']['sets']
ended = {tuple(S) for S in st['kinds_150_not_at_end']}
kinds = [x['set'] for x in stored if tuple(x['set']) not in ended] + [e['set'] for e in st['new_kinds']]
s = L.solver_of(H.knots(len(acc)))
cache = {}


def words(S):
    k = tuple(S)
    if k not in cache:
        cache[k] = frozenset(w for w in product((0, 1), repeat=len(S)) if s.solve(assumptions=[L.lit(v, b) for v, b in zip(S, w)]))
    return cache[k]


def f(O, p, q):
    U = list(O) + [v for v in (p, q) if v not in O]
    out = set()
    for w in words(U):
        val = dict(zip(U, w))
        for c in (0, 1):
            if not (val[p] == c and val[q] == c):
                out.add(w[:len(O)] + (c,))
    return frozenset(out)


G = L.Gate(H.knots(len(acc)))
offers, ex, rf = [], 0, 0
for S in kinds:
    w = words(S)
    for v in S:
        Sx = [u for u in S if u != v]
        for (p, q) in sorted(G.cen.get(v, ())):
            if p in S and q in S:
                continue
            ex += 1
            ref = G.refused(p, q)
            rf += ref
            if f(Sx, p, q) == L.to_last(S, v, w):
                offers.append((tuple(S), v, (p, q), ref))
mine = sorted(offers)
study = sorted((tuple(o['set']), o['name'], tuple(o['pair']), o['refused']) for o in st['offers_end'])
res = {'law': law, 'seed': seed, 'examined': [ex, st['follower_triples_examined_end']], 'refused': [rf, st['follower_triples_refused_end']],
       'offers': [len(mine), len(study)], 'agree': mine == study,
       'open_pairs': [len({o[2] for o in mine if not o[3]}), len({o[2] for o in study if not o[3]})],
       'held_end': [len(G.fol), st['held_pairs_end']], 'admitted_end': [G.admitted(), st['admissible_pairs_end']],
       'seconds': round(time.time() - t0, 1)}
Path(outp).write_text(json.dumps(res) + '\n')
print(json.dumps(res))
