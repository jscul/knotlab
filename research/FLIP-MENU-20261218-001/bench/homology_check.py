"""Intuition check (not evidence): two available names have equal syndromes exactly when the symmetric difference of
their holder sets is a sum of spent names' holder sets over the two-element field (a boundary), and a name has syndrome 0
exactly when its own holder set is such a sum.  Checked on every state of a list (the 2,112 of E1) by direct span tests.
usage: KNOT_W=1,3,5,7 python -B homology_check.py STATES.jsonl
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flip as F
from grow_flip import Shape

ok = bad = states = 0
for l in open(sys.argv[1]):
    st = json.loads(l)
    if st.get('summary'):
        continue
    s = Shape(3)
    for x, y in st['pairs']:
        s.birth(x, y)
    R = s.births + 1
    code = F.Code(R, s.holders, s.live)
    cols = []
    for n, hs in s.holders.items():
        if n not in s.live:
            m = 0
            for v in hs:
                m ^= 1 << v
            cols.append(m)
    basis = F.reduce_basis(cols)

    def in_span(v):
        for p in sorted(basis, reverse=True):
            if v >> p & 1:
                v ^= basis[p]
        return v == 0
    hv = {}
    for x in s.live:
        m = 0
        for v in s.holders[x]:
            m ^= 1 << v
        hv[x] = m
    live = sorted(s.live)
    for i, x in enumerate(live):
        if (code.s[x] == 0) == in_span(hv[x]):
            ok += 1
        else:
            bad += 1
        for y in live[i + 1:]:
            if (code.s[x] == code.s[y]) == in_span(hv[x] ^ hv[y]):
                ok += 1
            else:
                bad += 1
    states += 1
print(json.dumps(dict(states=states, agreements=ok, disagreements=bad)))
