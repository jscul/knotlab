"""On a few three-part draws: does some order-only crossing addition imply two knots that share no name?"""
import json
import numpy as np
from g3lib import read_stage
BASE = '/home/jscul/p-vs-np-contact-first/research/FAMILY-SHAPE-20261210-001/runs/files/'
rng = np.random.default_rng(1)
for tag in ['21_4', '27_4']:
    d = json.load(open(BASE + f'draw_{tag}.json')); sp = json.load(open(BASE + f'split_{tag}.json'))['splits']
    done = 0
    for j, K in enumerate(d['stages']):
        if sp[j]['missing_knots'] != 0 or done >= 3: continue
        done += 1
        R = read_stage(K, d['n'], rng); T = R['T']; mono = R['mono']; isk = R['isk']
        unw = [i for i in R['unw'] if not R['structural'][i]]
        Mu = mono[:, unw]; found = 0; best = 0
        for jj, i in enumerate(unw):
            inside = ~((Mu & ~Mu[:, [jj]]).any(axis=0)); inside[jj] = False
            imp = [set(T[unw[k]]) for k in np.flatnonzero(inside)]
            disj = any(not (a & b) for x, a in enumerate(imp) for b in imp[x+1:])
            found += disj; best = max(best, len(imp))
        print(tag, j, 'order-only additions', len(unw), 'with two name-disjoint implied knots', found)

from carriers_check import groups
print('groups of the implied set (knots joined when sharing a name), with and without the added knot t')
for tag in ['21_4', '27_4']:
    d = json.load(open(BASE + f'draw_{tag}.json')); sp = json.load(open(BASE + f'split_{tag}.json'))['splits']
    done = 0
    for j, K in enumerate(d['stages']):
        if sp[j]['missing_knots'] != 0 or done >= 3: continue
        done += 1
        R = read_stage(K, d['n'], rng); T = R['T']; mono = R['mono']
        unw = [i for i in R['unw'] if not R['structural'][i]]
        Mu = mono[:, unw]; multi = 0; multi_with_t = 0; nonempty = 0
        for jj, i in enumerate(unw):
            inside = ~((Mu & ~Mu[:, [jj]]).any(axis=0)); inside[jj] = False
            imp = [T[unw[k]] for k in np.flatnonzero(inside)]
            if not imp: continue
            nonempty += 1
            multi += len(groups(imp)) > 1
            multi_with_t += len(groups(imp + [T[i]])) > 1
        print(tag, j, 'additions implying something', nonempty, 'implied set in >1 group', multi, 'with t included >1 group', multi_with_t)
