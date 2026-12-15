"""How many mixed groups can one part hold in free growth? (ONE-PART-GUARD-20261214-001)

A mixed group here is a six all of whose names are unpaid and lie in one part (an untouched six). The review's
spectator fan-out needs a part holding many such groups under one parity guard; this counts, every 20 births and at the
window ends, the largest number of untouched sixes in one part, in free histories under uniform first name then partner
("first") and uniform legal pair ("pairs"). Windows end at 200, 400, 800, 1,600 births.
"""
import json, random, sys
from collections import Counter, defaultdict
from ref_engine import RefWorld

WINDOWS = [200, 400, 800, 1600]


def largest_groups(w, sixes):
    count = Counter()
    for six in sixes:
        pids = {w.where.get(n) for n in six}
        if None not in pids and len(pids) == 1:
            count[pids.pop()] += 1
    return max(count.values(), default=0)


def run(seed, draw, births):
    rng = random.Random(seed); w = RefWorld(); nxt = 9; sixes = []
    best = {hi: 0 for hi in WINDOWS}; largest_part = {hi: 0 for hi in WINDOWS}
    for t in range(1, births + 1):
        parts = list(w.parts.values())
        if draw == "first":
            elig = [n for p in parts if len(p.names) >= 2 for n in p.names]
            x = elig[rng.randrange(len(elig))]
            nm = w.parts[w.where[x]].names; y = x
            while y == x:
                y = nm[rng.randrange(len(nm))]
        else:
            sizes = [len(p.names) * (len(p.names) - 1) // 2 for p in parts]
            r = rng.randrange(sum(sizes))
            for p, s in zip(parts, sizes):
                if r < s:
                    i = rng.randrange(len(p.names)); j = rng.randrange(len(p.names) - 1); j += j >= i
                    x, y = p.names[i], p.names[j]; break
                r -= s
        U = tuple(range(nxt, nxt + 6)); nxt += 6
        w.pay(x, y, U); sixes.append(U)
        if t % 20 == 0:
            hi = next(h for h in WINDOWS if t <= h)
            best[hi] = max(best[hi], largest_groups(w, sixes))
            largest_part[hi] = max(largest_part[hi], max(len(p.names) for p in w.parts.values()))
    return {"seed": seed, "draw": draw, "largest_groups": best, "largest_part": largest_part}


if __name__ == "__main__":
    draw, s0, s1, births = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    rows = [run(s, draw, births) for s in range(s0, s1)]
    summ = {}
    for hi in WINDOWS:
        g = [r["largest_groups"][hi] for r in rows]; p = [r["largest_part"][hi] for r in rows]
        summ[hi] = {"max_groups": max(g), "median_groups": sorted(g)[len(g) // 2], "max_part": max(p),
                    "median_part": sorted(p)[len(p) // 2], "histories_with_50_or_more": sum(1 for v in g if v >= 50)}
    json.dump({"rows": rows, "summary": summ}, open(f"../results/groups_{draw}_{s0}_{s1}_{births}.json", "w"), indent=1)
    print(draw, json.dumps(summ))
