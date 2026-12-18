"""Cross-check: the tree-DP solver against the count-vector engine (KEEP-LINKS bench/scan.py), on law states and on
hypothetical payments, including illegal ones."""
import sys, os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'KEEP-LINKS-20261218-001', 'bench'))
from menu_tree import local_nonempty, network, law
from scan import State, W0
from histories import histories
bad = n = empties = 0
for hst in histories(3):
    if hst and hst[-1] == 'refused':
        continue
    for x, y in itertools.combinations(range(1, 9 + 6 * len(hst)), 2):
        if any(law.issue(z) > len(hst) for z in (x, y)):
            continue
        p = list(hst) + [(x, y)]
        living, links = network(p)
        if min(living) < 0:
            continue
        spent = {z for q in hst for z in q}
        if x in spent or y in spent:
            continue
        st = State(living, [(a, b) for a, b, _ in links])
        a = local_nonempty(living, links); b = bool(st.missing(W0).any())
        n += 1; bad += (a != b); empties += (not b)
print('tree solver vs count-vector engine:', n, 'states after a payment,', empties, 'with an empty table,', bad, 'disagreements')
