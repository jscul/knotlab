"""Pilot check: how many of a set's distinct fixing-pattern sets are maximal (in no other), and the union bound over them.
Run from the repository root:
  .venv/bin/python -B research/FIX-PATTERNS-20261210-001/maximal.py HISTORY.json.gz N
"""
from collections import defaultdict
from math import log2
from pathlib import Path
import gzip, json, sys, time
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'research/EMERGENT-RATE-20261210-001'))
import patterns as PT, windows as WN

h = json.loads(gzip.open(sys.argv[1]).read()); N = int(sys.argv[2])
kn = WN.prefix([tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']], N)[0]
t0 = time.time()
pats, two, three, cut = PT.patterns(kn)
sets = {}
for b in pats:
    m, f = PT.pattern_set(b, two, three)
    if m is not None:
        sets.setdefault(tuple(np.flatnonzero(m).tolist()), f)
S_ = list(sets)
by_word = defaultdict(set)
for i, ws in enumerate(S_):
    for w in ws:
        by_word[w].add(i)
maxi = []
for i, ws in enumerate(S_):
    cand = set.intersection(*(by_word[w] for w in ws)) - {i}
    if not any(len(S_[c]) > len(ws) for c in cand):
        maxi.append(i)
R = PT.words(kn)
tot = sum(len(S_[i]) for i in maxi)
cover = set().union(*(S_[i] for i in maxi))
print(json.dumps({'N': N, 'patterns': len(pats), 'distinct_sets': len(S_), 'maximal': len(maxi), 'words': len(R),
                  'maximal_cover_R': len(cover) == len(R), 'S_bits': 16 - log2(len(R)),
                  'union_bound_bits_maximal': 16 - log2(tot), 'overlap_bits_maximal': log2(tot) - log2(len(R)),
                  'maximal_size_median': float(np.median([len(S_[i]) for i in maxi])),
                  'maximal_fixed_median': float(np.median([sets[S_[i]] for i in maxi])), 'seconds': round(time.time() - t0, 1)}))
