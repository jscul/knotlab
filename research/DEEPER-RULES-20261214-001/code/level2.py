"""Pay level-one gates where they are legal (a fixed rival elsewhere) and read the rules they make (DEEPER-RULES).

Base: the four-contribution tape of THREE-INPUTS (results/witnesses2_ref.json, "four_as_two_pairs"), where (7, 13) is
legal exactly when a1 or a2 is wide (G1) and (19, 21) exactly when b1 or b2 is wide (G2). Steps: for each (probe,
rival), every history pays the probe where it is legal and the rival where it is not; both issue the same six names.
After the steps, every pair of live names outside the contributions gets its rule; each rule is also read as a function
of the gates' values (G1, G2), when it is one.
"""
import json, os, sys
from collections import defaultdict
import depth


def gate_values(bits_list):
    return [tuple(b[i] for b in bits_list) for i in range(len(bits_list[0]))]


def run(base, steps, extra=()):
    W, M, nn = depth.build(base["prelude"], base["contrib"], base["tape"])
    k = len(base["contrib"]); n = len(W)
    gates = []
    for probe, rival in steps:
        bits = [int(depth.legal(W, M, i, *probe)) for i in range(n)]
        if not all(depth.legal(W, M, i, *rival) for i in range(n) if not bits[i]):
            raise ValueError("rival not legal where the probe is refused: %s" % (rival,))
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(n):
            x, y = probe if bits[i] else rival
            W[i].pay(M[i](x), M[i](y), V)
        gates.append({"probe": probe, "rival": rival, "bits": bits, "issued": V,
                      "rule": depth.analyse(bits, k)})
    for x, y in extra:  # common births after the gates, legal in every history
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(n):
            W[i].pay(M[i](x), M[i](y), V)
    GV = gate_values([g["bits"] for g in gates])
    rules = defaultdict(list)
    for r in depth.survey(W, M, k):
        table = {}
        func = True
        for i in range(n):
            if table.setdefault(GV[i], r["bits"][i]) != r["bits"][i]:
                func = False; break
        gate_fn = tuple(sorted(table.items())) if func else None
        rules[(tuple(r["bits"]), r["monotone"], tuple(r["clauses"]), gate_fn)].append(tuple(r["pair"]))
    return gates, rules, W, M, nn


if __name__ == "__main__":
    d = json.load(open("../results/witnesses2_ref.json"))["four_as_two_pairs"]
    base = {"prelude": [tuple(p) for p in d["prelude"]], "contrib": d["contrib"], "tape": [tuple(p) for p in d["tape"]],
            "probe": d["probe"]}
    depth.SKIP.update(depth.closure_names(base))
    steps = json.loads(sys.argv[1])
    gates, rules, W, M, nn = run(base, [(tuple(p), tuple(r)) for p, r in steps])
    for g in gates:
        print("gate", g["probe"], "legal in", sum(g["bits"]), "rule", g["rule"], "issued", g["issued"][0])
    for (bits, mono, cl, gf), pairs in sorted(rules.items(), key=lambda t: -len(t[1])):
        print(("monotone" if mono else "NOT monotone"), cl, "| as gates:", gf, "|", len(pairs), pairs[:4])
