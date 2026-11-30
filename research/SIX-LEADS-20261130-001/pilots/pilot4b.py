"""Lead 4 pilot, deeper: the literature's cone of radius r around one distinction at a cycle of k (every other
distinction within r - 1 steps of it closed at six), glued from k sectors of the endless six-regular weave. Exact
shortcuts at three and four steps (bonds of four and five); at five and six steps only bonds of at most five members
are read (a partial check: a bond of six would also be a shortcut at five steps and is not read)."""
import sys, json, time
from multiprocessing import Pool
sys.path.insert(0, "/home/jscul/p-vs-np-contact-first/research/KEPT-RULER-20261128-001")
import keptruler as kr

def cone(k, r):
    ids = {}
    def vid(m, i, j):
        if i == 0 and j == 0:
            key = ("c",)
        elif j == 0:
            key = ("ray", m % k, i)
        elif i == 0:
            key = ("ray", (m + 1) % k, j)
        else:
            key = ("in", m, i, j)
        return ids.setdefault(key, len(ids))
    T = set()
    for m in range(k):
        for i in range(r):
            for j in range(r - i):
                T.add(tuple(sorted((vid(m, i, j), vid(m, i + 1, j), vid(m, i, j + 1)))))
                if i + j <= r - 2:
                    T.add(tuple(sorted((vid(m, i + 1, j), vid(m, i, j + 1), vid(m, i + 1, j + 1)))))
    return sorted(T)

def task(a):
    k, r = a
    t0 = time.time()
    T = cone(k, r)
    rd = kr.Reader(T, seed=k * 10 + r)
    res = {"k": k, "r": r, "knots": len(T), "distinctions": len(rd.V), "faithful": kr.gc.faithful(kr._world(T), "NAE")}
    for d in (3, 4, 5, 6):
        pairs = rd.pairs_at(d)
        short = []
        for x, y in pairs:
            F = rd.bond4(x, y)
            if F is None and d >= 4:
                F = rd.bond5(x, y)
            if F is not None:
                short.append([rd.V[x], rd.V[y], rd.names(F)])
        res[f"{d} steps"] = {"pairs": len(pairs), "bonds of at most five": len(short), "first": short[:2]}
    res["seconds"] = round(time.time() - t0, 1)
    return res

if __name__ == "__main__":
    jobs = [(k, int(sys.argv[1])) for k in [int(x) for x in sys.argv[2].split(",")]]
    with Pool(int(sys.argv[3])) as p, open(sys.argv[4], "w") as fh:
        for res in p.imap_unordered(task, jobs):
            fh.write(json.dumps(res) + "\n"); fh.flush()
            print(json.dumps(res)[:600], flush=True)
