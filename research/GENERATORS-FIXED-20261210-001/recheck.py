"""Two post hoc checks after the advisor's close (not frozen):
(1) the frozen census recounted keeping only templates whose every block name lies in a knot (census_tr.py drew the
    same templates but never applied that filter; the pilot chain3.py did);
(2) near-complete Pasch halves on the draws against random crossing sets of the same size that hold no complete half
    (knots removed from complete halves at random, then random crossing triples added back that complete no half,
    until the size is matched)."""
import json, random, sys
from itertools import combinations, product
import numpy as np
from census_tr import template_read
from pasch import near_halves, ordered

def recount(seed=101, trials=20000, bs=(3, 4), maxx=6):
    rng = random.Random(seed); seen = set(); t = {'distinct': 0, 'all_names': 0, 'extends': 0, 'faithful': 0, 'carrying': 0}
    for tr in range(trials):
        b = rng.choice(list(bs))
        inner = sorted(rng.sample(list(combinations(range(b), 3)), rng.randint(0, min(2, len(list(combinations(range(b), 3)))))))
        cross = sorted(rng.sample([x for x in combinations(range(2 * b), 3) if min(x) < b <= max(x)], rng.randint(1, maxx)))
        key = (b, tuple(inner), tuple(cross))
        if key in seen: continue
        seen.add(key); t['distinct'] += 1
        names = {v for k in inner for v in k} | {v % b for k in cross for v in k}
        if len(names) < b: continue
        t['all_names'] += 1
        r = template_read(b, inner, cross)
        if not r or not r.get('extends'): continue
        t['extends'] += 1
        if not r.get('faithful'): continue
        t['faithful'] += 1
        if r['carriers']: t['carrying'] += 1
    return t

def complete_halves(have, plists):
    A, B, C = plists; out = []
    for a1, a2 in combinations(A, 2):
        for b1, b2 in combinations(B, 2):
            for c1, c2 in combinations(C, 2):
                box = [(x, y, z) for x in (a1, a2) for y in (b1, b2) for z in (c1, c2)]
                ev = [u for u in box if ((u[0] == a2) + (u[1] == b2) + (u[2] == c2)) % 2 == 0]
                od = [u for u in box if u not in ev]
                for h in (ev, od):
                    if all(u in have for u in h): out.append(h)
    return out

def pasch_free_random(cross, m, plists, rng):
    have = set(rng.sample(cross, m))
    while True:
        ch = complete_halves(have, plists)
        if not ch: break
        have.discard(rng.choice(rng.choice(ch)))
    rest = [u for u in cross if u not in have]; rng.shuffle(rest)
    for u in rest:
        if len(have) >= m: break
        have.add(u)
        if complete_halves_through(have, u, plists): have.discard(u)
    return have

def complete_halves_through(have, u, plists):
    a, b, c = u; A, B, C = plists
    for a2 in A:
        if a2 == a: continue
        for b2 in B:
            if b2 == b: continue
            for c2 in C:
                if c2 == c: continue
                if all(x in have for x in ((a, b2, c2), (a2, b, c2), (a2, b2, c))): return True
    return False

def pasch_check(files, nper=5):
    out = []
    for f in files:
        d = json.load(open(f)); sp = json.load(open(f.replace('draw_', 'split_')))['splits']; n = d['n']
        for j, K in enumerate(d['stages']):
            if sp[j]['missing_knots'] != 0: continue
            part = sp[j]['split']; plists = [[v for v in range(n) if part[v] == c] for c in range(3)]
            cross = list(product(*plists))
            draw = float(np.mean(near_halves([tuple(k) for k in K], part, plists)))
            rng = random.Random(7000 + j)
            rnd = [float(np.mean(near_halves(sorted(pasch_free_random(cross, len(K), plists, rng)), part, plists))) for _ in range(nper)]
            out.append({'n': n, 'member': j, 'file': f.split('/')[-1], 'draw': draw, 'pasch_free_random_mean': float(np.mean(rnd)), 'sd': float(np.std(rnd))})
            print(json.dumps(out[-1]), flush=True)
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'recount':
        print(json.dumps(recount()))
    else:
        files = sys.argv[2:]
        json.dump(pasch_check(files), open('runs/pasch_free_check.json', 'w'))
