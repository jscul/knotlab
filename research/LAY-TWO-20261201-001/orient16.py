"""orient16.py: every layout of the 16-law stage binds the top.  LAY-TWO-20261201-001; README.md.

All 2^18 assignments of the 18 held distinctions are enumerated (the nine distinctions of the three unheld blocks are
free, so their majorities take both values).  For each layout: the image of the six held block majorities, each crossing
triple's image, the top image, and for each law whether deleting it lets an equal top word occur."""
import sys, json, itertools
import numpy as np
import stages

N = 18
A = np.arange(1 << N, dtype=np.uint32)
BIT = [((A >> i) & 1).astype(np.uint8) for i in range(N)]
MAJ = [((BIT[a] + BIT[b] + BIT[c]) >= 2).astype(np.uint8) for a, b, c in stages.BLOCKS16]
WORD = sum(MAJ[i].astype(np.uint32) << i for i in range(6))           # the six held block majorities as a word


def ok(law):
    a, b, c = law
    return ~((BIT[a] == BIT[b]) & (BIT[b] == BIT[c]))


def images(laws):
    m = np.ones(1 << N, dtype=bool)
    for l in laws:
        m &= ok(l)
    mids = sorted(set(int(w) for w in np.unique(WORD[m])))
    bit = lambda w, i: (w >> i) & 1
    tops = set()
    for w in mids:
        for f in itertools.product((0, 1), repeat=3):
            tops.add(tuple(int(bit(w, g[0]) + bit(w, g[1]) + f[k] >= 2) for k, g in enumerate(stages.UPPER16)))
    return mids, tops


def upper_allowed():
    return sorted(w for w in range(64) if all(len({(w >> i) & 1 for i in t}) > 1 for t in stages.TRIPLES16))


if __name__ == '__main__':
    out = []
    unequal = sorted(w for w in itertools.product((0, 1), repeat=3) if len(set(w)) > 1)
    ua = upper_allowed()
    for o in itertools.product((0, 1), repeat=4):
        L = stages.l16(o)
        mids, tops = images(L)
        trip = {str(t): sorted({tuple((w >> i) & 1 for i in t) for w in mids}) for t in stages.TRIPLES16}
        need = []
        for i in range(len(L)):
            _, tp = images(L[:i] + L[i + 1:])
            need.append((0, 0, 0) in tp or (1, 1, 1) in tp)
        row = {'layout': ''.join(map(str, o)), 'middle words': len(mids), 'middle = upper laws allow': mids == ua,
               'top exactly unequal': sorted(tops) == unequal,
               'each crossing triple exactly unequal': all(v == unequal for v in trip.values()),
               'every law needed': all(need), 'laws': L}
        print({k: v for k, v in row.items() if k != 'laws'}, flush=True)
        out.append(row)
    json.dump(out, open('out/binding16.json', 'w'), indent=1)
    print('all layouts bind with every law needed:', all(r['top exactly unequal'] and r['every law needed'] and r['middle = upper laws allow'] for r in out))
