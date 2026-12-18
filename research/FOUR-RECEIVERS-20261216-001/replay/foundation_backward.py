"""Cross-check of the two independent representations of the law (ticket F,
entry B543): forward literal tables against the backward evaluator, on
random legal histories from random seeds of the class (seed 20261216).
All words are compared up to 14 names, 3000 sampled words beyond.
Usage: foundation_backward.py <out.json>
"""
import sys, json, random
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_subspaces import all_subspaces, from_mask

rng = random.Random(20261216)
rows = []
for m in (6, 8):
    subs = all_subspaces(m)
    for trial in range(8):
        Ls = set(from_mask(rng.choice(subs)))
        f = lambda x, Ls=Ls: bin(x).count('1') % 2 == 0 and x not in Ls
        st = seed_state(m, f)
        for r in range(rng.choice([1, 2, 3])):
            lp = legal_pairs(st)
            i, j = rng.choice(lp)
            st = pay(st, st.names[i], st.names[j], rng.choice([4, 6]))
            if st.N > 16:
                break
        N = st.N
        xs = range(1 << N) if N <= 14 else rng.sample(range(1 << N), 3000)
        bad = 0
        n = 0
        for x in xs:
            w = {nm: (x >> k) & 1 for k, nm in enumerate(st.names)}
            n += 1
            if missing_backward(f, list(range(1, m + 1)), st.history, w) != bool(st.T[x]):
                bad += 1
        rows.append(dict(m=m, N=N, history=[list(p) for p, _ in st.history], words=n, mismatches=bad))
        print(rows[-1], flush=True)
json.dump(rows, open(sys.argv[1], 'w'), indent=1)
