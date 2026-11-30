"""Lead 4 pilot, two odd counts together: a patch of the six-regular weave of depth r with one interior pair flipped
(two knots {a,b,c}, {a,b,d} replaced by {a,c,d}, {b,c,d}), which turns four counts of six into 5, 5, 7, 7 (the
literature's two 5-7 pairs). Read as pilot4b: exact at three and four steps, bonds of at most five at five and six."""
import sys, json, time, collections
sys.path.insert(0, "/tmp/claude-1000/-home-jscul-p-vs-np-contact-first/797faf7a-cbe6-562f-a06b-98045856510f/scratchpad/pilots")
sys.path.insert(0, "/home/jscul/p-vs-np-contact-first/research/KEPT-RULER-20261128-001")
import pilot4b
import keptruler as kr

def flipped(r):
    T = [tuple(t) for t in pilot4b.cone(6, r)]
    cnt = collections.Counter(v for t in T for v in t)
    # the distinction 0 is the middle one (cone construction); flip the pair (0, a) for its first co-knotted a
    a = min(v for t in T if 0 in t for v in t if v != 0)
    two = [t for t in T if 0 in t and a in t]
    assert len(two) == 2
    c = [v for v in two[0] if v not in (0, a)][0]
    d = [v for v in two[1] if v not in (0, a)][0]
    U = [t for t in T if t not in two] + [tuple(sorted((0, c, d))), tuple(sorted((a, c, d)))]
    return sorted(U), (0, a, c, d)

if __name__ == "__main__":
    out = {}
    for r in [int(x) for x in sys.argv[1].split(",")]:
        t0 = time.time()
        U, four = flipped(r)
        cnt = collections.Counter(v for t in U for v in t)
        rd = kr.Reader(U, seed=r)
        res = {"r": r, "knots": len(U), "distinctions": len(rd.V), "flipped": four,
               "counts of the four": [cnt[v] for v in four], "faithful": kr.gc.faithful(kr._world(U), "NAE")}
        for d in (3, 4, 5, 6):
            pairs = rd.pairs_at(d)
            short = []
            for x, y in pairs:
                F = rd.bond4(x, y)
                if F is None and d >= 4:
                    F = rd.bond5(x, y)
                if F is not None:
                    short.append([rd.V[x], rd.V[y], rd.names(F)])
            res[f"{d} steps"] = {"pairs": len(pairs), "bonds of at most five": len(short), "first": short[:3]}
        res["seconds"] = round(time.time() - t0, 1)
        out[r] = res
        print(json.dumps(res)[:900], flush=True)
    json.dump(out, open(sys.argv[2], "w"))
