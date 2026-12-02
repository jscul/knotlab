"""rec17.py: the advisor's 17-law recursion candidate (its consultation of 2026-12-02), checked.  LEAN-THIRD-20261202-001.
T7 on blocks {0,1,2}, {3,4,5}, {6,7,8}; for each block b a new distinction n_b with the three knots (x_i, x_j, n_b), which
force n_b to the opposite of the block's majority; and the upper knot (n_0, n_1, n_2).  Predicted by the advisor: without
the upper knot the gate reports that triple as an extra bond; with it the stage is faithful; only the upper knot is
forced by the rest; an order passes exactly when the upper knot is not born last.
Referee R1: the order test below tested zero insertion orders (the breadth-first traversal reaches only seven laws, and
the insertion loop skips every candidate); the direct state count and the upper law's pair test settle the candidate.
The nine extra projections are in out/rec17.json."""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import tower, order2, knots_alone as ka

T7 = tower.T7
N = [9, 10, 11]
fix = [k for b in range(3) for k in [(3 * b, 3 * b + 1, N[b]), (3 * b, 3 * b + 2, N[b]), (3 * b + 1, 3 * b + 2, N[b])]]
upper = (9, 10, 11)
L16 = [tuple(sorted(l)) for l in T7 + fix]
L17 = L16 + [upper]


def gate(laws):
    names = {}
    for l in laws:
        for x in l:
            names.setdefault(x, len(names))
    T = sorted(tuple(sorted(names[x] for x in l)) for l in laws)
    return ka.read_law_sat(len(names), T, ka.LAWS['NAE'])


out = {'16 laws (no upper knot)': gate(L16), '17 laws': gate(L17)}
G = order2.Gate(L17)
allk = list(range(17))
out['laws forced by the rest (indices; 16 is the upper knot)'] = [t for t in allk if G.implied([i for i in allk if i != t], t)]
# orders: every pair-legal order of the 17 from each founder is too many; test: orders by breadth-first pair order with
# the upper knot placed at each possible position where it is pair-legal, checking every prefix with the registered gate
pairs_of = [set(itertools.combinations(l, 2)) for l in L17]
def legal_order(order):
    have = set(pairs_of[order[0]])
    for i in order[1:]:
        if not (pairs_of[i] & have):
            return False
        have |= pairs_of[i]
    return True
def faithful_order(order):
    return all(gate([L17[i] for i in order[:k]]).get('faithful') for k in range(1, len(order) + 1))
base, ok = tower.pair_order(L16)
res = []
for pos in range(1, 18):
    order = base[:pos] + [16] + base[pos:]
    if len(order) != 17:
        continue
    res.append({'upper knot born at': pos + 1, 'pair-legal': legal_order(order), 'every prefix faithful': faithful_order(order) if legal_order(order) else None})
out['orders with the upper knot at each position (a breadth-first order of the other 16)'] = res
print(json.dumps({k: v for k, v in out.items()}, indent=1))
json.dump(out, open(HERE / 'out/rec17.json', 'w'), indent=1)
