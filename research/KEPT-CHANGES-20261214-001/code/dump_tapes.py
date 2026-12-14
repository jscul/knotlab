"""Write the named births of the random histories, so they can be replayed by other code."""
import json, random, sys
from engine import run_random
for seed in list(range(101, 111)) + [201, 202]:
    w = "name" if seed < 200 else "pair"
    tape = run_random(1500, random.Random(seed), weighting=w)
    rows = [[t["x"], t["y"], *t["U"]] for t in tape]
    json.dump({"seed": seed, "weighting": w, "rows": rows,
               "losses": {t["k"]: t["lost"] for t in tape if t["lost"]}},
              open(f"../results/tapes/tape_{w}_{seed}.json", "w"))
    print(seed, len(rows), sum(1 for t in tape if t["lost"]))
