"""Is the not-all-equal closure of a three-part set of knots its octahedron (K(2,2,2)) completion?
Semantic closure: all triples to which the knots' states show at most the six mixed words (one-colour words absent).
Octahedron completion: repeatedly add a crossing triple that completes 7 knots of some 2x2x2 sub-box to all 8."""
import random, sys
from itertools import combinations, product
from faith import states, words

def semantic(K, n):
    St = states(K, n)
    if len(St) == 0: return None
    out = set()
    for t in combinations(range(n), 3):
        w = words(St, t)
        if 0 not in w and 7 not in w: out.add(t)
    return out

def octa(K, parts):
    A, B, C = parts
    have = set(tuple(sorted(k)) for k in K)
    changed = True
    while changed:
        changed = False
        for a1, a2 in combinations(A, 2):
            for b1, b2 in combinations(B, 2):
                for c1, c2 in combinations(C, 2):
                    box = [tuple(sorted(t)) for t in product((a1, a2), (b1, b2), (c1, c2))]
                    miss = [t for t in box if t not in have]
                    if len(miss) == 1:
                        have.add(miss[0]); changed = True
    return have

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
p, q, r = 3, 3, 3
A = list(range(p)); B = list(range(p, p + q)); C = list(range(p + q, p + q + r)); n = p + q + r
cross = [tuple(sorted(t)) for t in product(A, B, C)]
agree = differ = nostate = 0; examples = []
for trial in range(400):
    m = rng.randint(4, 20)
    K = rng.sample(cross, m)
    sem = semantic(K, n)
    if sem is None: nostate += 1; continue
    boo = octa(K, (A, B, C))
    if sem == boo: agree += 1
    else:
        differ += 1
        if len(examples) < 3: examples.append((sorted(K), sorted(sem - boo)[:5], sorted(boo - sem)[:5]))
print('agree', agree, 'differ', differ, 'no state', nostate)
for e in examples: print(e)
