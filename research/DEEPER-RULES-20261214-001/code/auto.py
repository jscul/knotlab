"""The same recipe at every level, chosen by a fixed rule (DEEPER-RULES-20261214-001).

Base: gadgets.py with g = 3 (six contributions, 64 histories); level one pays the three gadget gates (7, 13), (19, 33),
(25, 31) where legal, each with a seeded random rival that is legal wherever its gate is refused. Then, at each further
level: read every pair of live names outside the contributions; the candidates are the pairs that are a function of the
newest gate and exactly one other gate, both mattering, and legal somewhere and refused somewhere; pick one at random
(seeded), pay it where legal and a seeded random rival elsewhere (a pair legal in every history, avoiding the level-one probe names
and the gadgets' kept names), and repeat. A level fails if there is no candidate or
no rival. Nothing is chosen by hand after level one.
"""
import json, os, random, sys
import depth
from gadgets import build_base
from levels import least_gates


RESERVED = {7, 13, 19, 33, 25, 31, 14, 20, 32}  # level-one probe names and the gadgets' kept names


RIVALS = os.environ.get("RIVALS", "inside")  # "inside": two names of one six issued by a gate (or the untouched six)
SOURCES = [33]  # first names of sixes whose names rivals may pay; gate payments append theirs


def legal_rivals(W, M, bits, names, rng, tries=4000):
    """A seeded random pair legal in every history (so the rival itself reads no gate), avoiding reserved names.
    With RIVALS=inside the pair is two unpaid names of one six issued by an earlier gate payment, or of the untouched
    six 33-38."""
    n = len(W)
    names = [x for x in names if x not in RESERVED]
    if RIVALS == "inside":
        pool = []
        for s0 in SOURCES:
            six = [x for x in range(s0, s0 + 6) if x in W[0].where and x not in RESERVED]
            pool += [(a, b) for i, a in enumerate(six) for b in six[i + 1:]]
        rng.shuffle(pool)
        for x, y in pool:
            if all(depth.legal(W, M, i, x, y) for i in range(n)):
                return (x, y)
        return None
    for _ in range(tries):
        x, y = rng.sample(names, 2)
        if all(depth.legal(W, M, i, x, y) for i in range(n)):
            return (x, y)
    return None


def run(seed, levels):
    rng = random.Random(seed)
    del SOURCES[1:]
    base, W, M, nn = build_base(3)
    depth.SKIP.update(depth.closure_names(base))
    k = len(base["contrib"]); n = len(W)
    gates = []

    def pay_gate(probe):
        nonlocal nn
        bits = [int(depth.legal(W, M, i, *probe)) for i in range(n)]
        names = [x for x in W[0].where if x not in depth.SKIP and x not in probe]
        rival = legal_rivals(W, M, bits, names, rng)
        if rival is None:
            return False
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(n):
            x, y = probe if bits[i] else rival
            W[i].pay(M[i](x), M[i](y), V)
        gates.append({"probe": list(probe), "rival": list(rival), "bits": bits, "issued": V[0]})
        SOURCES.append(V[0])
        return True

    for probe in [(7, 13), (19, 33), (25, 31)]:
        if not pay_gate(probe):
            return {"seed": seed, "failed": "level one rival", "gates": gates}
    record = []
    for lev in range(levels):
        newest = len(gates) - 1
        gb = [g["bits"] for g in gates]
        cands = []
        for r in depth.survey(W, M, k):
            sub, tab = least_gates(r["bits"], gb)
            if sub is not None and len(sub) == 2 and newest in sub and len(set(r["bits"])) == 2:
                cands.append((tuple(r["pair"]), sub, tab))
        if not cands:
            record.append({"level": lev + 2, "candidates": 0}); break
        pair, sub, tab = cands[rng.randrange(len(cands))]
        if not pay_gate(pair):
            record.append({"level": lev + 2, "candidates": len(cands), "failed": "no rival"}); break
        record.append({"level": lev + 2, "candidates": len(cands), "gate": list(pair), "reads_gates": list(sub),
                       "table": sorted([list(k2), v] for k2, v in tab.items()), "legal_in": sum(gates[-1]["bits"])})
    return {"seed": seed, "levels_built": len(record) - (1 if record and "gate" not in record[-1] else 0),
            "record": record, "gates": [{x: g[x] for x in ("probe", "rival", "issued")} for g in gates]}


if __name__ == "__main__":
    seeds = range(int(sys.argv[1]), int(sys.argv[2])); levels = int(sys.argv[3])
    out = []
    for s in seeds:
        r = run(s, levels)
        out.append(r)
        print(json.dumps({"seed": s, "levels_built": r.get("levels_built"), "per_level": [
            (x["level"], x.get("candidates"), x.get("reads_gates"), x.get("legal_in")) for x in r.get("record", [])]}), flush=True)
    json.dump(out, open(f"../results/auto_{os.environ.get('ENGINE', 'ref')}_{RIVALS}_live{int(depth.LIVE_EVERYWHERE)}_{sys.argv[1]}_{sys.argv[2]}_{levels}.json", "w"))
