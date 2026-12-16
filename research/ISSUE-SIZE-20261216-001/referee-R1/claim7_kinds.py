"""Claim 7: kinds of payment at which the linked ordinary rule first departs from the law
under seeded free draws from the original eight (same draws as claim7.py free())."""
import random
from collections import Counter
import mdd
from ordinary import Ordinary
from claim7 import law_parts

rng = random.Random(11)
kinds = Counter()
examples = {}
for r in range(100):
    mg = mdd.M()
    st = mdd.seed_state(mg, 8, {2, 4, 6}, 6)
    o = Ordinary({0: range(1, 9)}, {0: False}, [range(1, 9)], 6, links=True)
    hist = []
    for k in range(40):
        L, deg, e = st.menu()
        gs = sorted(st.groups)
        cands, wts = [], []
        for i, A in enumerate(gs):
            for B in gs[i:]:
                if L[A, B]:
                    nA, nB = st.size(A), st.size(B)
                    cands.append((A, B)); wts.append((nA * (nA - 1) // 2 if A == B else nA * nB) * (1 / deg[A] + 1 / deg[B]))
        A, B = rng.choices(cands, wts)[0]
        x = st.groups[A][0]; y = st.groups[B][0] if A != B else st.groups[A][1]
        kind = ('double' if A == B else 'single', st.size(A), st.size(B), 'seed' if 0 in (A, B) else 'issued')
        gid, new = st.gid, tuple(range(st.nxt, st.nxt + 6))
        st = mdd.compact(st.pay(x, y)); hist.append((x, y))
        if not o.legal(x, y):
            kinds['ordinary refuses a legal pair'] += 1; break
        o = o.pay(x, y, gid, new)
        lp = law_parts(st)
        if o.partition() != lp:
            op = sorted(len(p) for p in o.partition()); lw = sorted(len(p) for p in lp)
            key = (kind, 'ordinary splits more' if len(op) > len(lw) else ('law splits more' if len(lw) > len(op) else 'different split'))
            kinds[key] += 1
            examples.setdefault(key, (k + 1, hist[-4:], op, lw))
            break
for k, v in kinds.most_common():
    print(v, k, ' example (payment, last payments, ordinary sizes, law sizes):', examples.get(k))
