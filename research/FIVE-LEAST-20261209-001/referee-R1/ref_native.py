"""Referee recomputation of native sets (brief item 4): class and completing birth, from the stored histories and the
closure study's records (set, history), with a reader written here (Glucose 4, one call per word up to the flip).

Read 200: the start knot and the accepted births before the first birth that writes a name >= 200.
Completing birth: least m such that start + accepted[:m] has exactly the read-200 words on the set. Missing words only
grow along a history, so I bisect and then confirm m - 1 differs and m agrees directly.

Usage: ref_native.py OUT.json
"""
from itertools import product
from pathlib import Path
import gzip
import json
import random
import sys

from pysat.solvers import Glucose4

from ref_common import classify

ROOT = Path(__file__).resolve().parents[3]
HIST = {f'A_s{s}': f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in range(20)}
HIST.update({f'W_s{s}': f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in range(20)})


def load(name):
    h = json.loads(gzip.decompress((ROOT / HIST[name]).read_bytes()))
    return [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]


def words(knots, S):
    g = Glucose4()
    for k in knots:
        g.add_clause([v + 1 for v in k]); g.add_clause([-(v + 1) for v in k])
    out = set()
    for w in product((0, 1), repeat=5):
        if w[0] == 1:
            continue
        if g.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)]):
            out.add(w); out.add(tuple(1 - x for x in w))
    g.delete()
    return frozenset(out)


def main():
    recs = [json.loads(p.read_text()) for p in (ROOT / 'research/STOCK-CLOSURE-20261209-001/out').glob('*.json')]
    recs.sort(key=lambda r: r['index'])
    theirs = {r['index']: r for r in json.loads((ROOT / 'research/FIVE-LEAST-20261209-001/out/native.json').read_text())}
    rng = random.Random(20261209)
    walk = [r for r in recs if r['history'].startswith('W')]
    lawA = [r for r in recs if r['history'].startswith('A')]
    pick = {r['index'] for r in walk}
    # law A: 7 per class by the authors' label (stratified sample), plus each class's earliest by their record
    for c in ('eq_same', 'eq_opp', 'neq'):
        pool = [r['index'] for r in lawA if theirs[r['index']]['classes'][0][0] == c]
        pick |= set(rng.sample(pool, 7))
        pick.add(min(pool, key=lambda i: theirs[i]['completing_birth']))
    cache = {}
    out = []
    for r in recs:
        if r['index'] not in pick:
            continue
        hn, S = r['history'], list(r['set'])
        if hn not in cache:
            st, acc = load(hn)
            cut = next(i for i, k in enumerate(acc) if max(k) >= 200)
            cache[hn] = (st, acc, cut)
        st, acc, cut = cache[hn]
        final = words(st + acc[:cut], S)
        lo, hi = 0, cut
        while lo < hi:
            mid = (lo + hi) // 2
            if words(st + acc[:mid], S) == final:
                hi = mid
            else:
                lo = mid + 1
        confirm = words(st + acc[:lo], S) == final and (lo == 0 or words(st + acc[:lo - 1], S) != final)
        names_then = max(max(k) for k in st + acc[:lo]) + 1
        cl = classify(final, S)
        t = theirs[r['index']]
        row = {'index': r['index'], 'history': hn, 'set': S, 'pin': r['pin'], 'missing': 32 - len(final),
               'classes': [list(x) for x in cl], 'completing_birth': lo, 'names_then': names_then, 'confirm': confirm,
               'births_to_read_200': cut,
               'agrees': ([list(x) for x in cl] == t['classes'] and lo == t['completing_birth'] and names_then == t['names_then']
                          and cut == t['births_to_read_200'] and 32 - len(final) == t['missing'])}
        out.append(row)
        print(row, flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
    print('sets', len(out), 'agree', sum(r['agrees'] for r in out), 'confirmed', sum(r['confirm'] for r in out))


if __name__ == '__main__':
    main()
