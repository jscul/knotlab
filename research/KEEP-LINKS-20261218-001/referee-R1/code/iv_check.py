"""Claim 5 (iv): in states through four payments, knot rules that give a linked and an unlinked pair of knots (equal living
counts) different legality.  For each instance: does some renaming of knots that fixes the W0 table map one pair to the
other (then W reads what W0 forgets), and what separates the pairs (blocks, links)?"""
import sys, os, itertools, json
from collections import Counter, defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, all_histories, legal, wmask, is_knot, FULL, wset
from randgraph import blocks

W0 = wmask([0, 1, 3, 5, 7, 8])
KN = [w for w in range(1, FULL) if is_knot(w)]
hs = all_histories(4)
inst = Counter(); kinds = Counter(); unconf = []; rules = Counter(); states = defaultdict(set)
for key, st in hs.items():
    if st.R < 3:
        continue
    A = ~st.allowed_all()
    X0 = A[W0]
    auts = [p for p in itertools.permutations(range(st.R))
            if all(st.l[p[i]] == st.l[i] for i in range(st.R)) and np.array_equal(np.transpose(X0, p), X0)]
    # p maps axis i of the transposed array to old knot p[i]: knot p[i] plays the role of knot i
    linked = Counter(tuple(sorted(l)) for l in st.links)
    bl = blocks(st.R, [tuple(l) for l in st.links])
    blk = [set(v for e in comp for v in st.links[e]) for comp in bl]
    same_block = lambda a, b: any(a in B and b in B for B in blk)
    pairs = [(a, b) for a in range(st.R) for b in range(a + 1, st.R)]
    for w in KN:
        lg = legal(A[w], st.l)
        for (a, b), (c, d) in itertools.combinations(pairs, 2):
            if sorted((st.l[a], st.l[b])) != sorted((st.l[c], st.l[d])):
                continue
            if (linked[(a, b)] > 0) == (linked[(c, d)] > 0):
                continue
            if lg[a, b] == lg[c, d]:
                continue
            inst['instances'] += 1
            rules[str(wset(w))] += 1
            states[str(wset(w))].add(key)
            mapped = any({p[a], p[b]} == {c, d} for p in auts)
            if mapped:
                unconf.append((key, wset(w), (a, b), (c, d)))
            (la, lb), (lc, ld) = ((a, b), (c, d)) if linked[(a, b)] else ((c, d), (a, b))
            kinds[('unlinked pair in one block' if same_block(lc, ld) else 'unlinked pair in different blocks',
                   'linked by %d' % linked[(la, lb)])] += 1
print('instances', inst['instances'], '| rules', len(rules), '| states per rule',
      sorted(((r, len(s)) for r, s in states.items()), key=lambda x: -x[1])[:8])
print('instances where a W0-table renaming maps the linked pair to the unlinked one:', len(unconf), unconf[:3])
print('kinds', dict(kinds))
