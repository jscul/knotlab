"""Search for a chain of enabling births, each step bringing in a new contribution (ENABLING-CHAIN-20261214-001).

Base: gadgets.py with three gadgets (six contributions, 64 histories); gadget j's two contributions are 2j and 2j + 1.
Step 1 pays the gate (7, 13), which reads gadget 1, where legal and a rival elsewhere. A pair qualifies as the next
gate after step k when
  * one of its names was issued by step k's payment, and both names are unpaid in every history;
  * it is legal in some history, and in every history where it is legal step k paid its gate there, and the same history
    with step k's rival paid instead refuses it (the referee's enabling test, made strict);
  * its legality depends on a contribution of gadget k + 1, which no earlier gate read.
The qualifying pair is paid where legal (a rival elsewhere) and the search goes on to gadget k + 2. Rivals are pairs of
two unpaid names of one six, either the untouched six 33-38 or a six issued by an earlier gate payment, legal in every
history and avoiding the gadgets' kept names. The search covers every rival in the pool at each step and every
qualifying pair.
"""
import json, os, sys, time
import depth
from gadgets import base_for
from construct import narrow4

KEPT = {13, 14, 19, 20, 31, 32}


def base_tape():
    """The three-gadget base: prelude, contributions and common tape (as gadgets.build_base makes it)."""
    from gadgets import build_base
    base, W, M, nn = build_base(3)
    return base


def replay(base, steps):
    """steps: list of (probe, rival, mode); mode 'gate' pays the probe where legal, 'rival' pays the rival everywhere.
    Returns W, M, the issued six of each step, and each step's gate bits."""
    W, M, nn = depth.build(base["prelude"], base["contrib"], base["tape"])
    n = len(W); issued = []; gbits = []
    for probe, rival, mode in steps:
        bits = [int(depth.legal(W, M, i, *probe)) for i in range(n)]
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(n):
            x, y = probe if (mode == "gate" and bits[i]) else rival
            W[i].pay(M[i](x), M[i](y), V)
        issued.append(V); gbits.append(bits)
    return W, M, issued, gbits


def live_everywhere(W, M, names):
    return [x for x in names if all(M[i](x) in W[i].where for i in range(len(W)))]


def essential_in(bits, contribs):
    n = len(bits)
    return any(bits[i] != bits[i ^ (1 << j)] for j in contribs for i in range(n))


POOL = os.environ.get("POOL", "inside")  # "inside": two names of one listed six; "any": any pair legal in every history


def rival_pool(W, M, sixes):
    pool = []
    if POOL == "any":
        names = live_everywhere(W, M, [x for x in W[0].where if x not in KEPT and x not in depth.SKIP and x not in (7, 13)])
        for a in range(len(names)):
            for b in range(a + 1, len(names)):
                x, y = names[a], names[b]
                if all(depth.legal(W, M, i, x, y) for i in range(len(W))):
                    pool.append((x, y))
        return pool
    for s0 in sixes:
        six = live_everywhere(W, M, [x for x in range(s0, s0 + 6) if x not in KEPT])
        for a in range(len(six)):
            for b in range(a + 1, len(six)):
                x, y = six[a], six[b]
                if all(depth.legal(W, M, i, x, y) for i in range(len(W))):
                    pool.append((x, y))
    return pool


def candidates(base, steps, gadget):
    """Qualifying next gates after the last step, reading gadget `gadget` (its contributions 2g, 2g+1)."""
    W, M, issued, gbits = replay(base, steps)
    probe, rival, _ = steps[-1]
    Wr, Mr, _, _ = replay(base, steps[:-1] + [(probe, rival, "rival")])
    n = len(W); S = issued[-1]; paid = gbits[-1]
    names = [x for x in W[0].where if x not in depth.SKIP]
    names = [x for x in live_everywhere(W, M, names) if all(Mr[i](x) in Wr[i].where for i in range(n))]
    fresh = [x for x in S if x in names]
    out = []
    diag = {"pairs with a fresh name": 0, "legal somewhere": 0, "enabled somewhere": 0, "strictly enabled": 0,
            "reads the new gadget": 0, "enabled somewhere and reads the new gadget": 0}
    for x in fresh:
        for y in names:
            if y == x or (y in fresh and y < x):
                continue
            diag["pairs with a fresh name"] += 1
            L = [int(depth.legal(W, M, i, x, y)) for i in range(n)]
            if not any(L):
                continue
            diag["legal somewhere"] += 1
            Lr = [int(depth.legal(Wr, Mr, i, x, y)) for i in range(n)]
            some = any(L[i] and paid[i] and not Lr[i] for i in range(n))
            strict = all((not L[i]) or (paid[i] and not Lr[i]) for i in range(n))
            reads = essential_in(L, (2 * gadget, 2 * gadget + 1))
            diag["enabled somewhere"] += some; diag["strictly enabled"] += strict; diag["reads the new gadget"] += reads
            diag["enabled somewhere and reads the new gadget"] += some and reads
            if strict and reads:
                out.append({"pair": [x, y], "legal_in": sum(L), "bits": L})
    candidates.diag = diag
    return out, W, M, issued


def search(rival1_limit, rival2_limit, deadline):
    base = base_tape()
    depth.SKIP.update(depth.closure_names(base))
    W0, M0, _, _ = replay(base, [])
    pool1 = rival_pool(W0, M0, [33])
    report = {"pool1": len(pool1), "step2": [], "chains2": [], "chains3": []}
    t0 = time.time()
    for r1 in pool1[:rival1_limit]:
        if time.time() - t0 > deadline:
            report["stopped"] = "deadline"; break
        steps1 = [((7, 13), r1, "gate")]
        c2, W1, M1, iss1 = candidates(base, steps1, 1)
        report["step2"].append({"rival1": list(r1), "candidates": len(c2), "diag": dict(candidates.diag)})
        for cand in c2:
            p2 = tuple(cand["pair"])
            pool2 = rival_pool(W1, M1, [33, iss1[-1][0]])
            for r2 in pool2[:rival2_limit]:
                if set(r2) & set(p2):
                    continue
                steps2 = steps1 + [(p2, r2, "gate")]
                try:
                    c3, W2, M2, iss2 = candidates(base, steps2, 2)
                except AssertionError:
                    continue
                rec = {"rival1": list(r1), "gate2": list(p2), "gate2_legal_in": cand["legal_in"], "rival2": list(r2),
                       "step3_candidates": len(c3)}
                report["chains2"].append(rec)
                if c3:
                    rec["gate3"] = c3[0]["pair"]; rec["gate3_legal_in"] = c3[0]["legal_in"]
                    report["chains3"].append(rec)
    report["seconds"] = round(time.time() - t0)
    return report


if __name__ == "__main__":
    r1, r2, dl = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    rep = search(r1, r2, dl)
    tag = os.environ.get("TAG", "run")
    json.dump(rep, open(f"../results/chain_{os.environ.get('ENGINE', 'ref')}_{POOL}_{tag}.json", "w"))
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in rep.items()}))
    print(json.dumps(rep["step2"][:10]))
    for c in rep["chains3"][:5]:
        print(json.dumps(c))
