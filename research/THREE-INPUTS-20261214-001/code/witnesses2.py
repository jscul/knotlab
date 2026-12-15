"""The advisor's two predicted witnesses (2026-12-14), run on both engines (THREE-INPUTS-20261214-001).
1. Two contributions grown inside the six of (1, 2), with untouched sixes left in the part; probe (13, 3).
   Predicted: refused only when both contributions took way B.
2. Four contributions, two inside the six of (1, 2) and two inside the six of (3, 4), the six of (5, 6) untouched; probe
   (13, 19). Predicted: legal in 9 of 16, "(either of the first two wide) and (either of the second two wide)"."""
import json, os
from general import run

SPECS = {
    "two_inside_one_six": dict(prelude=[(1, 2), (9, 10), (11, 12)], contrib=[1, 2], joins=[(19, 25), (20, 26)],
                               probe_pair=(13, 3)),
    "four_as_two_pairs": dict(prelude=[(1, 2), (3, 4), (5, 6), (9, 10), (11, 12), (15, 16), (17, 18)],
                              contrib=[3, 4, 5, 6], joins=[(31, 37), (32, 38), (43, 49), (44, 50)], probe_pair=(13, 19)),
}
out = {}
for name, sp in SPECS.items():
    r = run(sp["prelude"], sp["contrib"], sp["joins"], 0, (), sp["probe_pair"])
    out[name] = {x: r[x] for x in ("k", "prelude", "contrib", "joins", "tape", "probe", "pattern", "essential",
                                   "directions", "live")}
    out[name]["legal_in"] = sum(r["pattern"])
    print(name, r["pattern"], sum(r["pattern"]))
json.dump(out, open(f"../results/witnesses2_{os.environ.get('ENGINE', 'law3')}.json", "w"), indent=1)
