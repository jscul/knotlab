"""Control: withhold a birth that is NOT a loss (no division) together with its users, on the
same histories, and count transfers and literal links exactly as for losses."""
import json, random, sys
from engine import run_random, links_from
from kept import follow
seed, n = int(sys.argv[1]), int(sys.argv[2])
tape = run_random(n, random.Random(seed))
non = [i for i, t in enumerate(tape) if not t["lost"]]
pick = non[::4]
rows = []
for hi in pick:
    r = follow(tape, hi)
    r.pop("trace")
    w = {}
    lit = links_from(tape, hi, w)
    rows.append({"hi": hi, "k": tape[hi]["k"], "size": tape[hi]["size"], "fam": r["fam"],
                 "undetermined_from": r["undetermined_from"], "transfers": len(r["transfers"]),
                 "lit": len(lit), "lit_end": w[hi]})
json.dump(rows, open(f"../results/control_{seed}_{n}.json", "w"))
full = [r for r in rows if r["fam"] >= 240 and r["undetermined_from"] is None]
print(json.dumps({"seed": seed, "nonloss_sampled": len(rows), "full": len(full),
                  "transfers_per_birth": sum(r["transfers"] for r in full) / max(1, len(full)),
                  "share_any": sum(1 for r in full if r["transfers"]) / max(1, len(full)),
                  "literal_per_birth": sum(r["lit"] for r in rows if 0 <= r["lit_end"] < len(tape)) /
                  max(1, sum(1 for r in rows if 0 <= r["lit_end"] < len(tape)))}))
