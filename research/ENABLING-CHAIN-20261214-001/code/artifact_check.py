"""The advisor's artifact check (2026-12-14). A payment never adds a meeting between names present in both arms, so an
"enabled" pair may be enabled only because the step's six is issued into the gate's part rather than the rival's. For
each strictly enabled candidate (x issued by the step, y old), in each history where it is legal: were the rival's names
in y's part just before the payment? A candidate with the rival in y's part in some such history is not explained by
the part the six is issued into.
(1) ENABLING-CHAIN step 2 after gate (7, 13), for a sample of rivals.
(2) DEEPER-RULES seed 120: H = (34, 335), rival (339, 342), pair (334, 351)."""
import json, sys
import depth
from chain import base_tape, replay, candidates, rival_pool

out = {}
base = base_tape(); depth.SKIP.update(depth.closure_names(base))
W0, M0, _, _ = replay(base, [])
pool = rival_pool.__globals__["POOL"] = "any"
from chain import rival_pool as rp
rivals = rp(W0, M0, [33])
sample = rivals[::max(1, len(rivals) // 40)][:40]
rows = []
for r1 in sample:
    steps = [((7, 13), r1, "gate")]
    c2, W, M, iss = candidates(base, steps, 1)
    Wb, Mb, _, _ = replay(base, [])  # just before the payment
    same_part_any = 0
    for c in c2:
        x, y = c["pair"]
        hit = any(c["bits"][i] and Wb[i].where.get(Mb[i](r1[0])) == Wb[i].where.get(Mb[i](y)) for i in range(len(Wb)))
        same_part_any += hit
    rows.append({"rival": list(r1), "candidates": len(c2), "candidates_with_rival_in_y_part": same_part_any})
out["enabling_chain_step2"] = rows

# (2) DEEPER-RULES seed 120
sys.path.insert(0, "../../DEEPER-RULES-20261214-001/code")
runs = json.load(open("../../DEEPER-RULES-20261214-001/results/auto_ref_inside_live0_101_121_8.json"))
run = next(r for r in runs if r["seed"] == 120)
gates = run["gates"]
k = next(i for i, g in enumerate(gates) if g["probe"] == [34, 335])
steps = [(tuple(g["probe"]), tuple(g["rival"]), "gate") for g in gates[:k]]
Wb, Mb, iss, gb = replay(base, steps)  # just before H
H = (34, 335); R = tuple(gates[k]["rival"])
hbits = [int(depth.legal(Wb, Mb, i, *H)) for i in range(len(Wb))]
same = [i for i in range(len(Wb)) if hbits[i] and Wb[i].where.get(Mb[i](R[0])) == Wb[i].where.get(Mb[i](334))]
out["deeper_rules_seed120"] = {"H": list(H), "rival": list(R), "H_legal_in": sum(hbits),
                               "histories_where_rival_in_334_part": len(same)}
json.dump(out, open("../results/artifact_check.json", "w"), indent=1)
print(json.dumps(out["deeper_rules_seed120"]))
from collections import Counter
print(Counter((r["candidates"] > 0, r["candidates_with_rival_in_y_part"] > 0) for r in rows), len(rows))
