"""THREE-FLIP-20261218-001: positive controls for the measures (not the program's objects).

A cluster grown on the literature's drawn grid Z^D (D = 2 or 3), the literature's Eden growth: start with the site at
the origin; repeat: pick an occupied site uniformly and one of its 2D grid steps uniformly; if that site is empty, occupy
it.  The graph joins occupied sites one grid step apart.  At sizes of 100 * 2^j + 1 sites (the knot counts of the
tapes), the same graph measures as grow3.py, with the origin in the seed's place.
usage: python -B grid_control.py D SEED MAXBIRTHS OUT.json
"""
import sys, os, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from grow3 import graph_measures


def main():
    D, seed, maxb, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    rng = random.Random(seed)
    steps_ = []
    for i in range(D):
        for s in (1, -1):
            v = [0] * D
            v[i] = s
            steps_.append(tuple(v))
    pos = [tuple([0] * D)]
    idx = {pos[0]: 0}
    adj = [set()]
    sizes = [100 * 2 ** j for j in range(10) if 100 * 2 ** j <= maxb]
    meas = {}
    t0 = time.time()
    n = 0
    while n < maxb:
        p = pos[rng._randbelow(len(pos))]
        st = steps_[rng._randbelow(2 * D)]
        q = tuple(p[i] + st[i] for i in range(D))
        if q in idx:
            continue
        k = len(pos)
        idx[q] = k
        pos.append(q)
        adj.append(set())
        for st2 in steps_:
            r = tuple(q[i] + st2[i] for i in range(D))
            j = idx.get(r)
            if j is not None:
                adj[k].add(j)
                adj[j].add(k)
        n += 1
        if n in sizes:
            meas[str(n)] = graph_measures(adj)
            print(D, seed, n, meas[str(n)]['mean_apart'], meas[str(n)]['groups']['2']['large'],
                  meas[str(n)]['groups']['3']['large'], round(time.time() - t0, 1), flush=True)
    json.dump(dict(D=D, seed=seed, maxb=maxb, measures=meas, total_seconds=round(time.time() - t0, 1)), open(out, 'w'))


if __name__ == '__main__':
    main()
