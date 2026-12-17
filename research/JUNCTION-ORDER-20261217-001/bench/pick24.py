"""Pick the 24-name states (four payments, one per choice of issuing rules) whose reduced tree has a parity table with
four or more branches: a block of four or five rules.  Prints one representative per (block multigraph up to relabelling,
living names per rule) and the count of histories it stands for."""
import sys, os, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))
from fflib import state, Tree
from histories import histories

def canon(R, links, sizes):
    best = None
    for perm in itertools.permutations(range(R)):
        e = tuple(sorted(tuple(sorted((perm[a], perm[b]))) for a, b, _ in links))
        s = tuple(sizes[perm.index(i)] for i in range(R))
        key = (e, s)
        if best is None or key < best:
            best = key
    return best

seen = {}
for hst in histories(4):
    if len(hst) != 4 or hst[-1] == 'refused':
        continue
    T = Tree(hst, state(hst))
    big = [len(B['rules']) for B in T.blocks if len(B['rules']) >= 4]
    if not big:
        continue
    key = canon(T.R, T.links, [len(T.exposed[r]) for r in range(T.R)])
    seen.setdefault(key, []).append(hst)
for key, hs in seen.items():
    T = Tree(hs[0], state(hs[0]))
    print(json.dumps(dict(rep=hs[0], histories=len(hs), blocks=sorted((len(B['rules']) for B in T.blocks), reverse=True))))
