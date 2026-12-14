"""Tasks 3 and 4: random histories, kept sets and the two other tests on the same histories."""
import json, random, sys, time
from engine import run_random, links_from, switched_links, tape_stop
from kept import follow

seed, n = int(sys.argv[1]), int(sys.argv[2])
weighting = sys.argv[3] if len(sys.argv) > 3 else "name"
H = (60, 120, 240)
t0 = time.time()
tape = run_random(n, random.Random(seed), weighting=weighting)
L = [i for i, t in enumerate(tape) if t["lost"]]
srng = random.Random(seed + 7919)
rows = []
for hi in L:
    r = follow(tape, hi, horizons=H)
    r.pop("trace")
    w = {}
    lit = links_from(tape, hi, w)
    sw, swend = switched_links(tape, hi, srng)
    r["transfers"] = {str(g): v for g, v in r["transfers"].items()}
    r.update(lit={str(g): v for g, v in lit.items()}, lit_end=w[hi],
             sw={str(g): v for g, v in sw.items()}, sw_end=swend, hi=hi)
    rows.append(r)


def depth(edges):
    d = {}
    for hi in L:
        d[hi] = max(d.get(hi, 1), 1)
        for g in edges.get(hi, ()):
            d[int(g)] = max(d.get(int(g), 1), d[hi] + 1)
    return max(d.values(), default=0)


out = {"seed": seed, "births": len(tape), "stopped_at": tape_stop[0], "weighting": weighting,
       "losses": len(L), "time": round(time.time() - t0, 1),
       "depth_literal": depth({r["hi"]: r["lit"] for r in rows}),
       "depth_kept": depth({r["hi"]: r["transfers"] for r in rows}),
       "depth_switched": depth({r["hi"]: r["sw"] for r in rows}),
       "rows": rows}
json.dump(out, open(f"../results/task3_{weighting}_{seed}_{n}.json", "w"))
full = [r for r in rows if r["fam"] >= 240]
print(json.dumps({k: v for k, v in out.items() if k != "rows"} | {
    "full": len(full),
    "K60": sum(r["at"][60]["K"] > 0 for r in full) / max(1, len(full)),
    "kdir60": sum(r["at"][60]["kdir"] > 0 for r in full) / max(1, len(full)),
    "kdir240": sum(r["at"][240]["kdir"] > 0 for r in full) / max(1, len(full)),
}))
