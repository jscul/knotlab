"""Referee R1: the literature's Eden growth on the drawn grid Z^D (controls only, not the program's objects), my code.

Rule as the study states it: start at the origin; repeat: pick an occupied site uniformly and one of its 2D grid steps
uniformly; occupy that site if empty.  The graph joins occupied sites one grid step apart.  protocol 'study' makes the
same random calls as the study (random.Random(seed)._randbelow) so its tapes can be compared site for site; 'mine' uses
numpy draws.  Measures at 100 * 2^j added sites: as r_grow.graph_measures.
usage: python -B r_eden.py D SEED MAXB OUT.json [--protocol study|mine]
"""
import sys, os, json, time, random, argparse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r_grow import graph_measures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('D', type=int); ap.add_argument('seed', type=int); ap.add_argument('maxb', type=int)
    ap.add_argument('out'); ap.add_argument('--protocol', default='study')
    a = ap.parse_args()
    D = a.D
    dirs = []
    for i in range(D):
        for s in (1, -1):
            v = [0] * D
            v[i] = s
            dirs.append(tuple(v))
    if a.protocol == 'study':
        rb = random.Random(a.seed)._randbelow
    else:
        g = np.random.default_rng(a.seed)
        buf = []

        def rb(n):
            return int(g.integers(n))
    sites = [tuple([0] * D)]
    where = {sites[0]: 0}
    adj = [[]]
    sizes = [100 * 2 ** j for j in range(12) if 100 * 2 ** j <= a.maxb]
    meas = {}
    t0 = time.time()
    while len(sites) - 1 < a.maxb:
        p = sites[rb(len(sites))]
        st = dirs[rb(2 * D)]
        q = tuple(p[i] + st[i] for i in range(D))
        if q in where:
            continue
        k = len(sites)
        where[q] = k
        sites.append(q)
        adj.append([])
        for st2 in dirs:
            nb = where.get(tuple(q[i] + st2[i] for i in range(D)))
            if nb is not None and nb != k:
                adj[k].append(nb)
                adj[nb].append(k)
        n = k
        if n in sizes:
            m = graph_measures(adj)
            m['seconds'] = round(time.time() - t0, 1)
            meas[str(n)] = m
            print(D, a.seed, n, round(m['mean_apart'], 4), m['max_apart'], m['seconds'], flush=True)
    json.dump(dict(D=D, seed=a.seed, protocol=a.protocol, measures=meas, seconds=round(time.time() - t0, 1)),
              open(a.out, 'w'))


if __name__ == '__main__':
    main()
