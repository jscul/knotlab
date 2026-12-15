"""Gates paid where legal, level after level, on a gadget base (DEEPER-RULES-20261214-001).

Base: gadgets.py's base with g gadgets (2g contributions, 4^g histories). A step (probe, rival) makes every history pay
the probe where it is legal and the rival where it is not; both issue the same six names. Each paid probe is a gate
whose value in a history is whether it was legal there. After the steps every pair of live names outside the
contributions is read (a) as a rule in the contributions' wide values and (b) as a function of the gates: the least set
of gates it is a function of, if any. A pair that is a function of a level-two gate and another gate, depending on both,
is a level-three birth.
"""
import json, os, sys
from itertools import combinations
import depth
from gadgets import build_base


def function_of(bits, gate_bits, subset):
    table = {}
    for i in range(len(bits)):
        key = tuple(gate_bits[g][i] for g in subset)
        if table.setdefault(key, bits[i]) != bits[i]:
            return None
    return table


def least_gates(bits, gate_bits):
    G = len(gate_bits)
    for size in range(G + 1):
        for subset in combinations(range(G), size):
            t = function_of(bits, gate_bits, subset)
            if t is not None:
                # every gate in the subset must matter
                if all(function_of(bits, gate_bits, tuple(x for x in subset if x != g)) is None for g in subset):
                    return subset, t
    return None, None


def run(g, steps):
    base, W, M, nn = build_base(g)
    depth.SKIP.update(depth.closure_names(base))
    k = len(base["contrib"]); n = len(W)
    gates = []
    for probe, rival in steps:
        bits = [int(depth.legal(W, M, i, *probe)) for i in range(n)]
        bad = [i for i in range(n) if not bits[i] and not depth.legal(W, M, i, *rival)]
        if bad:
            raise ValueError("rival %s not legal where %s is refused" % (rival, probe))
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(n):
            x, y = probe if bits[i] else rival
            W[i].pay(M[i](x), M[i](y), V)
        gb = [b for b in (gg["bits"] for gg in gates)]
        sub, tab = least_gates(bits, gb) if gates else (None, None)
        gates.append({"probe": list(probe), "rival": list(rival), "bits": bits, "issued": V[0], "legal_in": sum(bits),
                      "rule": depth.analyse(bits, k), "as_earlier_gates": [list(sub), sorted(tab.items())] if sub is not None else None})
    gate_bits = [gg["bits"] for gg in gates]
    found = {}
    for r in depth.survey(W, M, k):
        sub, tab = least_gates(r["bits"], gate_bits)
        key = (tuple(sub) if sub is not None else None, tuple(sorted(tab.items())) if tab else None, r["monotone"], tuple(r["clauses"]))
        found.setdefault(key, []).append(r["pair"])
    return base, gates, found, W, M, nn


if __name__ == "__main__":
    g = int(sys.argv[1]); steps = [(tuple(p), tuple(r)) for p, r in json.loads(sys.argv[2])]
    base, gates, found, W, M, nn = run(g, steps)
    for i, gg in enumerate(gates):
        print("gate %d" % i, gg["probe"], "legal in %d/%d" % (gg["legal_in"], len(W)), "rule", gg["rule"],
              "| as earlier gates:", gg["as_earlier_gates"], "| issued", gg["issued"])
    for (sub, tab, mono, cl), pairs in sorted(found.items(), key=lambda t: (len(t[0][0] or ()), -len(t[1]))):
        print("gates", sub, tab, "| monotone" if mono else "| NOT monotone", cl, "|", len(pairs), pairs[:4])
    out = {"g": g, "steps": [[list(p), list(r)] for p, r in steps], "gates": gates,
           "rules": [{"gates": list(k[0]) if k[0] is not None else None, "table": [list(map(list, k[1]))] if k[1] else None,
                      "monotone": k[2], "clauses": [list(c) for c in k[3]], "pairs": v[:10], "count": len(v)}
                     for k, v in found.items()]}
    tag = os.environ.get("TAG", "run")
    json.dump(out, open(f"../results/levels_{os.environ.get('ENGINE', 'ref')}_g{g}_{tag}.json", "w"))
