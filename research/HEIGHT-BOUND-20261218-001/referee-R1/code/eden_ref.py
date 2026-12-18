"""Referee R1: Eden growth on the literature's drawn grid Z^D, charged to the site each new site was reached from;
C_n = (n+1) max_p e(p)/E (e(p) empty neighbours); R at theta 2.  Own code.  usage: eden_ref.py OUT.json"""
import sys, json, random, math
def run(D, seed, maxn):
    rng = random.Random(1000 * D + seed)
    dirs = [tuple((s if i == j else 0) for j in range(D)) for i in range(D) for s in (1, -1)]
    occ = {tuple([0] * D): 0}; sites = [tuple([0] * D)]; emp = [2 * D]; dep = [0]; E = 2 * D
    pts = {400, 1600, 6400, 25600}; out = {}
    while len(sites) - 1 < maxn:
        i = rng.randrange(len(sites)); p = sites[i]; dv = dirs[rng.randrange(2 * D)]
        q = tuple(a + b for a, b in zip(p, dv))
        if q in occ: continue
        k = len(sites); occ[q] = k; sites.append(q); dep.append(dep[i] + 1)
        e = 0
        for dv2 in dirs:
            r = tuple(a + b for a, b in zip(q, dv2)); j = occ.get(r)
            if j is None: e += 1
            else: emp[j] -= 1; E -= 1
        emp.append(e); E += e
        n = k
        if n in pts:
            hm = max(dep); w = [2.0 ** (h - hm) for h in dep]
            R = (n + 1) * sum(a * b for a, b in zip(emp, w)) / (E * sum(w))
            out[n] = dict(C=(n + 1) * max(emp) / E, R=R, h=hm)
    return out
res = {}
for D in (2, 4, 5, 8):
    for s in range(4):
        r = run(D, s, 25600); res[f'{D}_{s}'] = r
        sl = lambda q: math.log(r[25600][q] / r[400][q]) / math.log(64)
        print(D, s, {n: {k: round(v, 3) for k, v in r[n].items()} for n in (400, 25600)}, 'expC', round(sl('C'), 3), 'expR', round(sl('R'), 3), 'exph', round(sl('h'), 3), flush=True)
json.dump(res, open(sys.argv[1], 'w'))
