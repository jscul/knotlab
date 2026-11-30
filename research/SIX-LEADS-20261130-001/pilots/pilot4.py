"""Lead 4 pilot: the literature's cone of radius two around one distinction at a cycle of k (every distinction of the
first ring closed at six), read for shortcuts at three and four steps by the kept-ruler reader (exact)."""
import sys, json, time
sys.path.insert(0, "/home/jscul/p-vs-np-contact-first/research/KEPT-RULER-20261128-001")
import keptruler as kr

def cone(k):
    c = 0
    a = [1 + i for i in range(k)]
    s = [1 + k + i for i in range(k)]                 # side distinctions between a_i and a_{i+1}
    b = [1 + 2 * k + i for i in range(k)]             # corner distinctions beside a_i
    T = []
    for i in range(k):
        j = (i + 1) % k
        T.append((c, a[i], a[j]))
        T.append((a[i], a[j], s[i]))
        T.append((a[i], s[i - 1], b[i]))
        T.append((a[i], b[i], s[i]))
    return [tuple(sorted(t)) for t in T]

if __name__ == "__main__":
    out = {}
    for k in [int(x) for x in sys.argv[1].split(",")]:
        t0 = time.time()
        T = cone(k)
        w = kr._world(T)
        faithful = kr.gc.faithful(w, "NAE")
        r = kr.Reader(T, seed=k)
        res = {"knots": len(T), "distinctions": len(r.V), "faithful": faithful}
        for d in (3, 4):
            pairs = r.pairs_at(d)
            short = []
            for x, y in pairs:
                F = r.shortcut(x, y, d)
                if F is not None:
                    short.append([r.V[x], r.V[y], r.names(F)])
            res[f"{d} steps"] = {"pairs": len(pairs), "shortcuts": len(short), "first": short[:3]}
        res["seconds"] = round(time.time() - t0, 1)
        out[k] = res
        print(k, json.dumps(res), flush=True)
    json.dump(out, open(sys.argv[2], "w"))
