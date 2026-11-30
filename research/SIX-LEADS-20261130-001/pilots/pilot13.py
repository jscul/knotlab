"""Leads 1 and 3 pilot, exact on every patch up to N knots (the even-count study's enumerator, each patch once up to
relabelling). Lead 1: the law's count of allowed states as a weighting: for every patch Q and every closing move on it
(a knot closing a selvage distinction at count k), the ratio states(Q + t) / states(Q). Lead 3: the uniform weighting
over admissible patches (faithful, no shortcut at three or four steps; or none at any count of steps)."""
import sys, json, collections, time
from multiprocessing import Pool
sys.path.insert(0, "/home/jscul/p-vs-np-contact-first/research/EVEN-BOUND-20261129-001")
import evenbound as eb

def read(T):
    tb = eb.Table(T)
    sh = eb.shape(T)
    out = {"n": len(T), "states": tb.states, "closed": sh["counts off the selvage"], "V": len(tb.V)}
    f = tb.faithful()
    out["faithful"] = f
    if f:
        sc = tb.shortcuts()
        out["short steps"] = sorted({q["steps"] for q in sc})
    return out

def closing_ratios(T):
    """every closing move on T with its count and state ratio; and the new-distinction moves' ratios"""
    base = eb.Table(T).states
    out = []
    for t in eb.moves(T, eb.any_ok):
        U = T + [t]
        k = None
        if max(t) <= max(v for u in T for v in u):           # no new distinction: a closing
            sh = eb.shape(U)
            ks = [sum(1 for u in U if v in u) for v in t if sum(1 for u in U if v in u) >= 3 and
                  all(sum(1 for u in U if {v, w} <= set(u)) == 2 for w in {w for u in U if v in u for w in u} - {v})]
            k = max(ks) if ks else None
        out.append({"k": k, "ratio": eb.Table(U).states / base})
    return out

if __name__ == "__main__":
    N, workers, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    t0 = time.time()
    pats = eb.enumerate_patches(N, eb.any_ok)
    allp = [T for n in sorted(pats) for T in pats[n]]
    print("patches", {n: len(v) for n, v in pats.items()}, round(time.time() - t0, 1), flush=True)
    with Pool(workers) as p:
        reads = p.map(read, allp, chunksize=20)
        print("read", round(time.time() - t0, 1), flush=True)
        small = [T for T in allp if len(T) <= N - 1]
        ratios = p.map(closing_ratios, small, chunksize=20)
    json.dump({"reads": reads, "ratios": ratios, "sizes": [len(T) for T in small]}, open(outp, "w"))
    print("done", round(time.time() - t0, 1), flush=True)
