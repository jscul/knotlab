"""Referee check of the sample's found sets and their deletion-minimal causes (brief item 6), with code written here.

For every record of post_checks.json 'sample_causes':
- the read stage (start + accepted births up to the first read with the set) from the stored knots of out/sample/*.json;
- its words on the set (Glucose 4, one call per word up to the flip) and their class (all labellings);
- for each of the two causes: a subset of the read stage? same words on the set? deletion-minimal (each knot's removal
  changes the words)? its names and knots; faithful by the archived growth.faithful.
- the least number of names of any induced sub-stage (all read-stage knots inside a name set N containing the set) that
  keeps exactly the words: every N of size 5 .. MAXN tried (a missed word survives on N iff some state of N with that word
  on the set satisfies every knot inside N).
Usage: ref_causes.py OUT.json [--maxn 11]
"""
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import sys
import time

import numpy as np
from pysat.solvers import Glucose4

from ref_common import classify, TEMPLATE

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402


def words(knots, S):
    g = Glucose4()
    for k in knots:
        g.add_clause([v + 1 for v in k]); g.add_clause([-(v + 1) for v in k])
    out = set()
    for w in product((0, 1), repeat=len(S)):
        if w[0] == 1:
            continue
        if g.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)]):
            out.add(w); out.add(tuple(1 - x for x in w))
    g.delete()
    return frozenset(out)


def least_induced(knots, S, target, maxn):
    """Least |N| (S within N) whose induced sub-stage has exactly the target words on S, searched up to maxn; and the
    number of name sets tried."""
    miss = [w for w in product((0, 1), repeat=5) if w not in target]
    names = sorted({v for k in knots for v in k} - set(S))
    tried = 0
    for m in range(5, maxn + 1):
        t = m - 5
        # rows: S part over the missed words, T part over all 2^t values
        Tvals = ((np.arange(1 << t)[:, None] >> np.arange(t)) & 1).astype(np.uint8)
        rows = np.vstack([np.hstack([np.tile(np.array(w, dtype=np.uint8), (1 << t, 1)), Tvals]) for w in miss])
        for T in combinations(names, t):
            tried += 1
            loc = {v: i for i, v in enumerate(S)}
            loc.update({v: 5 + i for i, v in enumerate(T)})
            ok = np.ones(len(rows), dtype=bool)
            for k in knots:
                if k[0] in loc and k[1] in loc and k[2] in loc:
                    a, b, c = loc[k[0]], loc[k[1]], loc[k[2]]
                    ok &= ~((rows[:, a] == rows[:, b]) & (rows[:, a] == rows[:, c]))
                    if not ok.any():
                        break
            if not ok.any():
                return m, list(T), tried
    return None, None, tried


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--maxn', type=int, default=11)
    ap.add_argument('--only', type=int, default=None)
    a = ap.parse_args()
    pc = json.loads((HERE.parent / 'post_checks.json').read_text())
    stored = {}
    for f in sorted((HERE.parent / 'out/sample').glob('*.json')):
        d = json.loads(f.read_text())
        for h in d['histories_with_kind']:
            stored[h['seed']] = h
    out = []
    t0 = time.time()
    for i, r in enumerate(pc['sample_causes']):
        if a.only is not None and i != a.only:
            continue
        h = stored[r['seed']]
        kn = [tuple(sorted(k)) for k in h['knots']]
        birth = h['reads'][str(r['read'])]['birth']
        stage = kn[:1 + birth]
        S = r['set']
        W = words(stage, S)
        cl = classify(W, S)
        rec = {'seed': r['seed'], 'set': S, 'read': r['read'], 'stage_knots': len(stage),
               'stage_names': len({v for k in stage for v in k}), 'names_reported': r['names'],
               'words': len(W), 'classes': [list(c) for c in cl], 'class_reported': r['class'], 'causes': {}}
        sset = set(stage)
        for o, c in r['causes'].items():
            ck = [tuple(sorted(k)) for k in c['cause']]
            same = words(ck, S) == W
            minimal = all(words(ck[:j] + ck[j + 1:], S) != W for j in range(len(ck)))
            rec['causes'][o] = {'subset': set(ck) <= sset, 'same_words': same, 'deletion_minimal': minimal,
                                'knots': len(ck), 'names': len({v for k in ck for v in k}),
                                'faithful_archived': bool(growth.faithful(sorted(ck))),
                                'reported': [c['knots'], c['names'], c['faithful']]}
        m, T, tried = least_induced(stage, S, W, a.maxn)
        rec['least_induced_names'] = m; rec['least_induced_extra'] = T; rec['name_sets_tried'] = tried
        out.append(rec)
        print(i, r['seed'], S, cl, {o: (v['same_words'], v['deletion_minimal'], v['names'], v['knots'], v['faithful_archived'])
                                     for o, v in rec['causes'].items()}, 'least induced', m, tried, round(time.time() - t0, 1), flush=True)
    Path(a.out).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
