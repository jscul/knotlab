"""Complete Pasch halves (all four triples of a half written) on every three-part draw."""
import json
from itertools import combinations
BASE = '/home/jscul/p-vs-np-contact-first/research/FAMILY-SHAPE-20261210-001/runs/files/'
tot = 0; draws = 0; withc = 0
for tag in ['21_4','21_5','21_6','21_7','21_8','27_4','27_5','27_6','27_7','27_8']:
    d = json.load(open(BASE + f'draw_{tag}.json')); sp = json.load(open(BASE + f'split_{tag}.json'))['splits']
    for j, K in enumerate(d['stages']):
        if sp[j]['missing_knots'] != 0: continue
        draws += 1; part = sp[j]['split']; Ks = {tuple(sorted(k)) for k in K}
        P = [[v for v in range(d['n']) if part[v] == c] for c in range(3)]
        c = 0
        for a, a2 in combinations(P[0], 2):
            for b, b2 in combinations(P[1], 2):
                for e, e2 in combinations(P[2], 2):
                    h1 = [(a,b,e),(a,b2,e2),(a2,b,e2),(a2,b2,e)]; h2 = [(a2,b2,e2),(a2,b,e),(a,b2,e),(a,b,e2)]
                    for h in (h1, h2):
                        if all(tuple(sorted(x)) in Ks for x in h): c += 1
        tot += c; withc += (c > 0)
print('three-part draws', draws, 'complete halves total', tot, 'draws with any', withc)
