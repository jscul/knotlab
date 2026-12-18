"""Lemma A needs the history structure: two identical full knots (all eight names shared, two holders each, available
under cap 3) plus a component that can always complete y; then x (in both full knots) and y cannot meet."""
from eng import System
a = list(range(1, 9))           # x = 1, held by K0 and K1 (two holders: available under cap 3)
K0 = a; K1 = list(a)
s_ = list(range(20, 27))         # seven spent names held by K2 and K3
K2 = [9] + s_                    # y = 9
K3 = s_ + [10]
s = System([K0, K1, K2, K3], set(s_))
menu, ill, tot = s.menu()
cl = s.classes()
cls_of = {n: A for A, ns in cl.items() for n in ns}
A_, B_ = sorted([cls_of[1], cls_of[9]])
print('full knots', s.full_knots(), 'pair (1,9) legal:', menu[(A_, B_)], '| illegal pairs', ill, 'of', tot, '| table size', s.n_missing())
