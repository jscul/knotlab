"""sign_needed.py: is the cheap sign necessary for a two-layer candidate?  On one grouping of nine readings into three
upper blocks, a set of crossing triples that binds the top (readings otherwise free) must contain two triples sharing
exactly one reading.  Checked two ways: (1) the largest set of crossing triples in which no two share exactly one
reading; (2) every binding set of four to seven triples.  Sharing one reading of a grouping means sharing exactly one
block with the other four blocks pairwise disjoint, which is the sign logged per stage.  OUTSIDE-TAKE-20261201-001."""
import json
from itertools import product, combinations
import networkx as nx
cross = list(product(range(3), repeat=3))
G = nx.Graph(); G.add_nodes_from(cross)
G.add_edges_from((a, b) for a, b in combinations(cross, 2) if sum(x == y for x, y in zip(a, b)) in (0, 2))
largest = max(nx.find_cliques(G), key=len)
states = list(product((0, 1), repeat=9))
top = lambda s: tuple(int(sum(s[3 * b:3 * b + 3]) >= 2) for b in range(3))
NAE = {w for w in product((0, 1), repeat=3) if 0 < sum(w) < 3}
masks = {L: {n for n, s in enumerate(states) if 0 < s[L[0]] + s[3 + L[1]] + s[6 + L[2]] < 3} for L in cross}
words = lambda U: {top(states[n]) for n in set.intersection(*(masks[L] for L in U))}
rows = {}
for k in range(4, 8):
    binding = without = 0
    for U in combinations(cross, k):
        if words(U) == NAE:
            binding += 1
            without += not any(sum(a == b for a, b in zip(x, y)) == 1 for x, y in combinations(U, 2))
    rows[k] = {'binding sets': binding, 'binding sets without a pair sharing one reading': without}
    print(k, rows[k], flush=True)
res = {'largest set with no pair sharing exactly one reading': [len(largest), largest], 'by size': rows}
json.dump(res, open('out/sign_needed.json', 'w'), indent=1)
print(res['largest set with no pair sharing exactly one reading'])
