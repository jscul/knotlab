"""Lead 2 pilot: a growth with local proposals (the third distinction drawn among those sharing a knot with the pair),
so that closings come often and the selvage stays short. Faithfulness only (depth 0) and the three-step check (depth 3)."""
import sys, json, random, collections, time
from multiprocessing import Pool
sys.path.insert(0, "/home/jscul/p-vs-np-contact-first/research/SIX-WEIGHT-20261129-001")
import sixweight as sw
kr, gc, eb = sw.kr, sw.gc, sw.eb

def grow_local(bias, seed, depth):
    rng = random.Random(7_000_000 + 1000 * depth + 100 * int(bias * 10) + seed)
    w = gc.World()
    tries, refusals = 0, collections.Counter()
    closed_ok = collections.Counter()
    t0 = time.time()
    while len(w.knots) < gc.N_KNOTS and tries < gc.MAX_TRIES:
        tries += 1
        offered = w.pairs(1)
        if not offered:
            break
        x, y = rng.choice(sorted(offered))
        near = sorted({u for t in w.knots if x in t or y in t for u in t} - {x, y})
        z = rng.choice(near) if (rng.random() < bias and near) else w.V
        t = tuple(sorted((x, y, z)))
        v_before = w.V
        if not gc.legal(w, t, "disc"):
            refusals["disc rule"] += 1
            continue
        closing = sw.closing_at(w, t)
        w.add(t)
        if not gc.faithful(w, "NAE"):
            w.remove(t); refusals["faithfulness"] += 1
            continue
        if depth >= 3:
            F, d, calls = sw.first_short(sorted(w.knots), seed=len(w.knots) * 7919 + seed, near=t, depth=depth)
            if F is not None:
                w.remove(t); w.V = v_before; refusals[f"{d} steps"] += 1
                continue
        tries = 0
        closed_ok.update(k for v, k in closing)
    T = sorted(w.knots)
    h = kr.holds(T)
    sh = eb.shape(T)
    off, on = sh["counts off the selvage"], sh["counts on the selvage"]
    return {"bias": bias, "seed": seed, "depth": depth, "knots": len(T), "refusals": dict(refusals),
            "closed": h["closed distinctions by count of knots"], "distinctions": h["distinctions"],
            "closed share": round(len(off) / h["distinctions"], 3), "euler": sh["euler count"],
            "sum off (6-k)": sum(6 - k for k in off), "sum on (3-k)": sum(3 - k for k in on),
            "seconds": round(time.time() - t0, 1), "T": [list(t) for t in T]}

def task(a):
    return grow_local(*a)

if __name__ == "__main__":
    lo, hi, biases, depths, workers, out = int(sys.argv[1]), int(sys.argv[2]), [float(b) for b in sys.argv[3].split(",")], [int(d) for d in sys.argv[4].split(",")], int(sys.argv[5]), sys.argv[6]
    jobs = [(b, s, d) for d in depths for b in biases for s in range(lo, hi + 1)]
    jobs.sort(key=lambda j: -j[2])
    with Pool(workers) as p, open(out, "w") as fh:
        for r in p.imap_unordered(task, jobs):
            fh.write(json.dumps(r) + "\n"); fh.flush()
            print(r["bias"], r["seed"], r["depth"], r["knots"], r["closed"], r["closed share"], r["refusals"], r["seconds"], flush=True)
