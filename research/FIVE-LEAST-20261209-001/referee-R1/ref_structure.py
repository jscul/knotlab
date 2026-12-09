"""Referee recomputation of the post-run structural counts and the forced spaces, with code written here.
- forced dimension of every stage of the three least cells (and eq_same 11): the dimension of the space of exclusive-ors
  constant on every state (GF(2) rank of the state differences), by brute-force states;
- on the 32 eq_same 10-name stages: the words on {2, 3, 4, 9} and whether (0, 1, 9) is a knot;
- (0, 1) held, and a pair knotted with both 0 and 1, on the eq_opp and neq 11-name stages.
Usage: ref_structure.py OUT.json"""
import json, sys
from itertools import combinations
from pathlib import Path
import numpy as np
from ref_common import solutions, words_on
HERE = Path(__file__).resolve().parent

def rank_gf2(rows):
    rows = [int(r) for r in rows]
    basis = []
    for r in rows:
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
    return len(basis)

def forced_dim(n, kn):
    X = solutions(n, kn).astype(np.int64)
    ints = np.unique((X ^ X[0]) @ (1 << np.arange(n, dtype=np.int64)))
    return n - rank_gf2(ints)

out = {}
for cell in ('eq_same_10', 'eq_opp_11', 'neq_11', 'eq_same_11'):
    c = json.loads((HERE.parent / f'out/cells/{cell}.jsonl').read_text().splitlines()[0])
    n = c['n']; st = [[tuple(k) for k in s['knots']] for s in c['stages']]
    fd = {}
    for kn in st:
        d = forced_dim(n, kn); fd[d] = fd.get(d, 0) + 1
    rec = {'stages': len(st), 'forced_dims': fd}
    if cell == 'eq_same_10':
        rec['words_2349'] = sorted({''.join(map(str, w)) for kn in st for w in [tuple(sorted(words_on(solutions(n, kn), [2, 3, 4, 9])))]})
        rec['knot_019_in'] = sum((0, 1, 9) in kn for kn in st)
        W = [words_on(solutions(n, kn), [2, 3, 4, 9]) for kn in st]
        miss = [sorted(set((a, b, cc, d) for a in (0, 1) for b in (0, 1) for cc in (0, 1) for d in (0, 1)) - w) for w in W]
        rec['missing_2349_all_equal'] = all(m == miss[0] for m in miss)
        rec['missing_2349'] = [''.join(map(str, x)) for x in miss[0]]
        rec['missing_is_2ne9_and_3ne4'] = miss[0] == sorted(w for w in [(a, b, cc, d) for a in (0, 1) for b in (0, 1) for cc in (0, 1) for d in (0, 1)] if w[0] != w[3] and w[1] != w[2])
    if cell in ('eq_opp_11', 'neq_11'):
        rec['pair_01_held'] = sum(any(0 in k and 1 in k for k in kn) for kn in st)
        rec['pair_knotted_with_both_0_1'] = sum(any(tuple(sorted((x, y, 0))) in set(kn) and tuple(sorted((x, y, 1))) in set(kn) for x, y in combinations(range(2, n), 2)) for kn in st)
    out[cell] = rec; print(cell, rec, flush=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
