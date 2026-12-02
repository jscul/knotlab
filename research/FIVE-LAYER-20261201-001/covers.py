"""covers.py: all 37,800 minimal direct covers of one crossing triple (= minimal bindings of the top), by brute force
over subsets of the 27 crossing laws up to size 8 with bitmasks, and each cover's holding vector on its three blocks.
FIVE-LAYER-20261201-001; README.md."""
import itertools, json
from collections import Counter
ITEMS = [(a, b, c) for a in range(3) for b in range(3) for c in range(3)]
WORDS = list(itertools.product(*[[None, 0, 1, 2]] * 3))
def hitmask(it):
    m = 0
    for wi, w in enumerate(WORDS):
        vals = [1 if w[g] == it[g] else 0 for g in range(3)]
        if len(set(vals)) == 1:
            m |= 1 << wi
    return m
HM = [hitmask(it) for it in ITEMS]
FULL = (1 << len(WORDS)) - 1
def minimal_covers(maxk=8):
    out = []
    for k in range(1, maxk + 1):
        for S in itertools.combinations(range(27), k):
            m = 0
            for i in S: m |= HM[i]
            if m != FULL: continue
            ok = True
            for i in S:
                r = 0
                for j in S:
                    if j != i: r |= HM[j]
                if r == FULL: ok = False; break
            if ok: out.append(S)
    return out
def vectors(S):
    """holdings of each block's three members"""
    return [tuple(sum(1 for i in S if ITEMS[i][g] == m) for m in range(3)) for g in range(3)]
if __name__ == '__main__':
    C = minimal_covers()
    print('by size', sorted(Counter(len(S) for S in C).items()))
    prof = Counter((len(S), tuple(sorted(tuple(sorted(v)) for v in vectors(S)))) for S in C)
    for k, v in sorted(prof.items()): print(k, v)
    json.dump({'sets': [sum(1 << i for i in S) for S in C]}, open('out/covers.json', 'w'))
