"""apart.py: the second reading of "stands apart", on allowed states alone.  TIED-COPIES-20261203-001.

Split a stage's knots into two nonempty parts S and T sharing the distinctions I.  T **does not reach** S when every
state S allows extends to a state of the whole stage (equivalently, the states T allows on I include those S allows).
- one-way reading: a part stands apart when the other part does not reach it (the invariant subspace problem's own
  notion, carried over: a part whose allowed states the rest never restricts);
- two-way reading: S and T stand apart from each other when neither reaches the other (S and T allow the same states on
  I).
Computed by one SAT call per state of I (|I| <= 14).  At height 1 every split of the first cover is read; at height 2,
named splits (one copy, one pair of copies sharing two blocks) of the plain stage and of tied samples.
Usage: apart.py"""
import sys, itertools, json
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls, height3


def proj(knots, I):
    """the states of I that the knots allow (other distinctions quantified away)"""
    cl = []
    for t in knots:
        a, b, c = (x + 1 for x in t); cl.append([a, b, c]); cl.append([-a, -b, -c])
    out = set()
    with Solver(name='g4', bootstrap_with=cl) as s:
        for w in itertools.product((0, 1), repeat=len(I)):
            if s.solve(assumptions=[(x + 1) if b else -(x + 1) for x, b in zip(I, w)]):
                out.add(w)
    return out


def split(knots, S_idx):
    S = [knots[i] for i in S_idx]; T = [k for i, k in enumerate(knots) if i not in set(S_idx)]
    I = sorted({x for k in S for x in k} & {x for k in T for x in k})
    if len(I) > 14:
        return {'shared': len(I), 'read': False}
    pS, pT = proj(S, I), proj(T, I)
    return {'shared': len(I), 'S states on I': len(pS), 'T states on I': len(pT),
            'T does not reach S': pS <= pT, 'S does not reach T': pT <= pS, 'two-way': pS == pT}


def height1(name):
    T = tied.PATTERNS[name]; n = len(T); rows = []
    for r in range(1, n):
        for S in itertools.combinations(range(n), r):
            if 0 not in S:                       # each split once
                continue
            row = {'S': [list(T[i]) for i in S]}; row.update(split(T, list(S))); rows.append(row)
    return rows


if __name__ == '__main__':
    out = {'height 1': {}, 'height 2': {}}
    for name in ('P6', 'S6', 'F5', 'C7'):
        rows = height1(name)
        out['height 1'][name] = {'splits': len(rows), 'one-way (some part not reached)': sum(r['T does not reach S'] or r['S does not reach T'] for r in rows),
                                 'two-way': [r['S'] for r in rows if r['two-way']], 'rows': rows}
        print(name, 'height 1:', len(rows), 'splits; one-way', out['height 1'][name]['one-way (some part not reached)'],
              '; two-way:', out['height 1'][name]['two-way'], flush=True)
    # height 2, P6 plain and tied samples: one copy vs the rest, one pair vs the rest
    T = tied.PATTERNS['P6']; laws, n = controls.stage(T, 2); nT = len(T)
    stages = {'plain': laws}
    d = json.load(open(HERE / 'out/pairtie_P6_0_3_1.json'))
    good = [r for r in d['rows'] if r['faithful'] and r['strict'] and any(any(p['tied']) for p in r['pairs'])][:5]
    for i, r in enumerate(good):
        stages[f'tied sample {i}'] = height3.stage2(T, r, [tuple(p) for p in d['pairs']])
    def blocks(t):
        return tuple(sorted(x // 3 for x in t))
    for nm, K in stages.items():
        copy_blocks = [blocks(laws[c * nT]) for c in range(nT)]
        res = {}
        for c in (0, 3, 1):
            S = [i for i, k in enumerate(K) if blocks(k) == copy_blocks[c]]
            res[f'copy {c}'] = split(K, S)
        for p, (a, b) in enumerate([(0, 3), (1, 4), (2, 5)]):
            S = [i for i, k in enumerate(K) if blocks(k) in (copy_blocks[a], copy_blocks[b])]
            res[f'pair {p}'] = split(K, S)
        out['height 2'][nm] = res
        print(nm, {k: (v.get('two-way'), v.get('T does not reach S'), v.get('S does not reach T'), v['shared']) for k, v in res.items()}, flush=True)
    json.dump(out, open(HERE / 'out/apart.json', 'w'), indent=1)
