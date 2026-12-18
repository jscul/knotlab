"""Referee R1: the depth-weighted constant R_n of Lemma H at several theta, frozen rule, pair draws; and the heavy
knot's class: the birth indices of the knots that first held its names.
usage: python -B rtheta.py TAPE.json.gz ARM OUT.json
"""
import sys, os, gzip, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reng import Eng
from replay import ARMS, partners

def main():
    tape, arm, out = sys.argv[1:4]
    menu, cap, pair = ARMS[arm]
    d = json.load(gzip.open(tape, 'rt'))
    rx, ry = d['rec']['x'], d['rec']['y']
    e = Eng(cap); h = [0]; res = []
    for k in range(1, 25601):
        x, y = rx[k-1], ry[k-1]
        h.append(h[e.origin[x]] + 1)
        e.birth(x, y)
        if k in (1600, 6400, 25600):
            keys, sizes, has, deg, pairs, z, used = partners(e, menu, True)
            K = e.K; D = np.zeros(K)
            for i, kk in enumerate(keys):
                for nm in e.cls[kk]:
                    D[e.origin[nm]] += deg[i]
            p = D / D.sum(); hh = np.array(h[:K], float)
            R = {}
            for th in (1.5, 2.0, math.e, 4.0, 8.0):
                w = np.exp((hh - hh.max()) * math.log(th))
                R[str(round(th, 3))] = (k + 1) * float((p * w).sum() / w.sum())
            v = int(np.argmax(D))
            cl = {e.key[nm] for nm in e.live if e.origin[nm] == v}
            org = sorted({e.origin[nm] for kk in cl for nm in e.cls[kk]})
            res.append(dict(n=k, R=R, C=(k+1)*float(p.max()), heavy=v, heavy_h=int(h[v]), hstar=int(hh.max()),
                            class_sizes=[len(e.cls[kk]) for kk in cl], class_origins=len(org),
                            class_origin_birth_fracs=[round(o / k, 3) for o in org][-12:],
                            class_origin_depths=[int(h[o]) for o in org][-12:]))
            print(arm, os.path.basename(tape), res[-1], flush=True)
    json.dump(res, open(out, 'w'))
main()
