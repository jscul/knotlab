"""Post-run checks (written after the run, on the advisor's close): is any set the sample found held by a least stage inside
its history, and how many least stages are there up to renaming?

- For each set S the sample found, at its first read: every superset T of S with as many names as its class's least stage
  (10 for eq_same, 11 for eq_opp and neq) among the stage's names, and the stage induced on T (the knots inside T). A part of
  a faithful stage induced on some of its names is faithful (it allows at least the states of the whole, and a written
  knot still allows exactly its six words), and it misses at most the words the whole misses on S. So S is held by a least
  stage inside its history exactly when some induced T misses the same 8 words on S. Supersets whose induced knots number
  fewer than the class's fewest knots are skipped.
- The eq_same 10-name stages, and the fewest-knot ordered stages of each least cell, counted up to renaming (the outside
  names and the renamings of the five that keep the class).
Run from the repository root:
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/least_inside.py OUT.json
"""
from itertools import combinations, permutations
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kind_sat as KS   # noqa: E402

LEAST = {'eq_same': (10, 11), 'eq_opp': (11, 13), 'neq': (11, 13)}   # least names, fewest knots there


def missing_on(n_names, knots, S_idx):
    X = KS.solutions(n_names, knots)
    return 32 - len(KS.projection(X, S_idx))


def held_by_least(stage, S, cls):
    n_least, k_least = LEAST[cls]
    names = sorted({v for k in stage for v in k})
    others = [v for v in names if v not in S]
    tried = hits = 0
    for U in combinations(others, n_least - 5):
        T = list(S) + list(U)
        Ts = set(T)
        inside = [k for k in stage if set(k) <= Ts]
        if len(inside) < k_least:
            continue
        tried += 1
        ix = {v: i for i, v in enumerate(T)}
        if missing_on(n_least, [tuple(ix[v] for v in k) for k in inside], list(range(5))) == 8:
            hits += 1
            return {'supersets_read': tried, 'held_by_least': True, 'T': T}
    return {'supersets_read': tried, 'held_by_least': False}


def orbits(stages, n, cls):
    al = set(KS.allowed_words(cls))
    sperms = [p for p in permutations(range(5)) if {''.join(w[p.index(i)] for i in range(5)) for w in al} == al]
    outside = list(range(5, n))
    seen = []
    canon = set()
    for st in stages:
        best = None
        for sp in sperms:
            for op in permutations(outside):
                m = dict(zip(range(5), sp)); m.update(zip(outside, op))
                img = tuple(sorted(tuple(sorted(m[v] for v in k)) for k in st))
                if best is None or img < best:
                    best = img
        canon.add(best); seen.append(best)
    return len(canon)


def main():
    out = {'sets': [], 'orbits': {}}
    for f in sorted((HERE / 'out/sample').glob('*.json')):
        d = json.loads(f.read_text())
        for r in d['histories_with_kind']:
            first = min(int(k) for k, v in r['reads'].items() if v.get('sets'))
            v = r['reads'][str(first)]
            kn = [tuple(k) for k in r['knots']][:len(r['knots']) - (r['births'] - v['birth'])]
            for s in v['sets']:
                res = held_by_least(kn, s['set'], s['class'])
                out['sets'].append({'law': d['law'], 'seed': r['seed'], 'read': first, 'set': s['set'], 'class': s['class'], **res})
                print(out['sets'][-1], flush=True)
    c10 = json.loads((HERE / 'out/cells/eq_same_10.jsonl').read_text().splitlines()[0])
    out['orbits']['eq_same_10_all'] = orbits([[tuple(k) for k in s['knots']] for s in c10['stages']], 10, 'eq_same')
    for cell, n, cls in (('eq_same_10', 10, 'eq_same'), ('eq_opp_11', 11, 'eq_opp'), ('neq_11', 11, 'neq')):
        a = json.loads((HERE / f'out/attach/{cell}.json').read_text())
        parts = [r for p in sorted((HERE / 'out/checks').glob(f'{cell}_p*.json')) for r in json.loads(p.read_text())]
        by = {r['stage']: r['stage_knots'] for r in parts}
        sts = [[tuple(k) for k in by[s['stage']]] for s in a['stages']]
        if n == 10 or len(sts) <= 20:
            out['orbits'][f'{cell}_fewest_ordered'] = orbits(sts, n, cls)
    print(out['orbits'])
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
