"""Claim 7: price of the shortest departing history and the three-name double release."""
from fractions import Fraction as Q
from math import comb, prod
import mdd


def origin_price(path):
    mg = mdd.M()
    st = mdd.seed_state(mg, 8, {2, 4, 6}, 6)
    ps = []
    for x, y in path:
        L, deg, e = st.menu()
        A, B = st.where[x], st.where[y]
        cnt = comb(st.size(A), 2) if A == B else st.size(A) * st.size(B)
        ps.append(cnt * Q(1, e) * (Q(1, deg[A]) + Q(1, deg[B])) if L[A, B] else Q(0))
        st = st.pay(x, y)
    return ps, st

ps, st = origin_price([(1, 2), (3, 4), (5, 6)])
print('origin record (seed double) x3:', [str(p) for p in ps], 'product', prod(ps), '; law parts', sorted(len(p) for p in st.parts()))
ps, st = origin_price([(1, 2), (3, 4), (5, 9), (6, 21)])
print('seed control path:', [str(p) for p in ps], 'product', prod(ps), '; law parts', sorted(len(p) for p in st.parts()))
# three-name double: from the free-draw example (9,15),(5,10),(11,27),(12,13) after its prefix
path = [(1, 2), (3, 4), (9, 15), (5, 10), (11, 27), (12, 13)]
ps, st = origin_price(path)
print('example with a double of a three-name group, parts:', sorted(len(p) for p in st.parts()),
      ' new issue separate:', st.separate(st.where[st.nxt - 6]))
