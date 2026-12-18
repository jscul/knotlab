"""Brute-force confirmation of the two general-system examples (not variant histories)."""
from brute import brute, brute_menu
from eng import System
# (1) c >= 2 with an incomplete menu (checks pass through poor knots)
K = [[1000,1001,1002,1003,1009,1010,1011,1012],[1008,1013,1014,1015,1016,1017,1018,1019],
     [1000,1004,1005,1006,1007,1020,1021,1022],[1001,1002,1003,1004,1005,1006,1007,1008]]
sp = set(range(1000, 1008))
s = System(K, sp)
avail, M = brute(K, sp)
bm = brute_menu(avail, M)
print('example 1: c =', s.checks_dim(), '| full knots', s.full_knots(), '| rich-check dim', s.checks_dim(s.rich()),
      '| missing', int(M.sum()), '| brute illegal pairs', sum(not v for v in bm.values()), 'of', len(bm))
# (2) two identical full knots: Lemma A needs the history structure
K = [list(range(1, 9)), list(range(1, 9)), [9] + list(range(20, 27)), list(range(20, 27)) + [10]]
sp = set(range(20, 27))
s = System(K, sp)
avail, M = brute(K, sp)
bm = brute_menu(avail, M)
print('example 2: full knots', s.full_knots(), '| missing', int(M.sum()), '| (1,9) legal by brute force:', bm[(1, 9)],
      '| illegal pairs', sum(not v for v in bm.values()), 'of', len(bm))
