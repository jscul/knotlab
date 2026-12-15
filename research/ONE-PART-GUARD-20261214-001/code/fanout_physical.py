"""Spectator fan-out on a physical one-odd part (ONE-PART-GUARD-20261214-001).

The record's physical one-odd construction (OFFERED-RETURNS-20261214-001/positive/sections.py, built on CARRY-CAUSES and
DELAYED-VISITS' replay machinery): from birth 35's opening, the redeemed source six is expanded by the seven-payment step
`prepare` (three doubles, then on the first output a private double, two doubles and a cross forcing it odd), which turns
one six into four outputs with exactly one odd when its input is odd and none when even. Expanding outputs repeatedly
gives n terminal mixed sixes with exactly one odd in one part. X_n then crosses the first names of two terminal sixes;
the review's mechanism says the other n - 2 separate as mixed even sixes and a spectator's first released pair can need
X_n.

Fan-out: after X_n, births are drawn by uniform name then uniform partner among the names of the parts holding X_n's
old part (the family), for F births. A loss is a family birth after which two of its part's surviving names no longer
meet. It is a direct link of X_n if, with X_n alone withheld (all other births kept, the window closing when a name X_n
issued is first used), that meeting is not lost. Engine: the KEPT-CHANGES referee engine (code/ref_engine.py).
The hand-built start is a sample in the sense of A347 (the record proves it is reachable from birth 35); the expansion
order (which output is expanded next) is a scaffold.
"""
import json, os, random, sys, time
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from ref_engine import RefWorld

ROOT = Path(__file__).resolve().parents[3]
SPEC = spec_from_file_location("sections", ROOT / "research/OFFERED-RETURNS-20261214-001/positive/sections.py")
SEC = module_from_spec(SPEC); SPEC.loader.exec_module(SEC)
ORDER = os.environ.get("ORDER", "breadth")  # which terminal is expanded next: "breadth" (oldest) or "depth" (newest)


def build(n_target):
    """The record's recipe (OFFERED-RETURNS positive/proof.md, "Physical opening and return"): double the three pairs
    of the redeemed six D to B, C, F (one odd at the actual entrance); to add one six, take a current six, double its
    three pairs to B, S2, S3, force B odd by doubling (B1, B2) and (B3, B4) to I, J, crossing (I1, J1) to N and crossing
    B5 with a letter of N; S2 and S3 replace the six (seven payments, one more six)."""
    rows, pay, entering = SEC.opening()
    first, _, second, third = SEC.prepare(pay, entering, "opening", False)
    terminals = [first, second, third]; k = 0
    while len(terminals) < n_target:
        six = terminals.pop(0) if ORDER == "breadth" else terminals.pop()
        b = pay("e%d B" % k, six[0:2]); s2 = pay("e%d S2" % k, six[2:4]); s3 = pay("e%d S3" % k, six[4:6])
        i = pay("e%d I" % k, b[0:2]); j = pay("e%d J" % k, b[2:4])
        nn = pay("e%d N" % k, (i[0], j[0])); pay("e%d enforce" % k, (b[4], nn[1]))
        terminals += [s2, s3]; k += 1
    if os.environ.get("PREP") in ("1", "2"):
        # the advisor's "prepare before the cross": double the three pairs of every terminal except the two X_n will
        # pay, so each spectator becomes three sixes (one odd once it is released even); no forcing payments
        prepared = terminals[:2]
        for q, six in enumerate(terminals[2:]):
            level = [pay("prep%d a" % q, six[0:2]), pay("prep%d b" % q, six[2:4]), pay("prep%d c" % q, six[4:6])]
            if os.environ.get("PREP") == "2":  # one level deeper: double the pairs of each of the three
                deeper = []
                for r, sub in enumerate(level):
                    deeper += [pay("prep%d.%d %s" % (q, r, z), sub[2 * i:2 * i + 2]) for i, z in enumerate("abc")]
                level = deeper
            prepared += level
        terminals = prepared
    tape = [(tuple(r.pair), tuple(r.output)) for r in rows]
    return tape, terminals


def world_from(tape, skip=None):
    w = RefWorld()
    for i, (pair, U) in enumerate(tape):
        if i == skip:
            continue
        w.pay(pair[0], pair[1], U)
    return w


def successors(tape, s, losses_after):
    """Later family births whose loss survives with birth s alone withheld (all pairs of each loss tried, up to 30),
    the window closing at the first use of a name s issued, or when a kept birth becomes impossible."""
    sU = set(tape[s][1]); found = []
    w = RefWorld()
    for i, (pair, U) in enumerate(tape):
        if i == s:
            continue
        if i > s and (pair[0] in sU or pair[1] in sU):
            break
        if w.where.get(pair[0]) is None or w.where.get(pair[0]) != w.where.get(pair[1]):
            break
        w.pay(pair[0], pair[1], U)
        if i > s and i in losses_after:
            for p, q in losses_after[i][:30]:
                if w.where.get(p) is not None and w.where.get(p) == w.where.get(q):
                    found.append(i); break
    return found


def run_one(base, terminals, X, rng, F):
    w = world_from(base)
    nxt = max(max(U) for _, U in base) + 1
    P0 = set(w.parts[w.where[X[0]]].names)
    w.pay(X[0], X[1], tuple(range(nxt, nxt + 6))); XU = set(range(nxt, nxt + 6)); nxt += 6
    tape = list(base) + [((X[0], X[1]), tuple(XU))]
    xi = len(tape) - 1
    family = (P0 - set(X)) | XU
    after = sorted(len(w.parts[pid].names) for pid in {w.where[n] for n in family})
    births = []
    for _ in range(F):
        live = [n for n in family if n in w.where and len(w.parts[w.where[n]].names) >= 2]
        if not live:
            break
        a = rng.choice(live); nm = w.parts[w.where[a]].names; b = a
        while b == a:
            b = nm[rng.randrange(len(nm))]
        before_part = set(w.parts[w.where[a]].names)
        V = tuple(range(nxt, nxt + 6)); nxt += 6
        w.pay(a, b, V); tape.append(((a, b), V)); family |= set(V)
        rest = [m for m in before_part - {a, b} if m in w.where]
        groups = {}
        for m in rest:
            groups.setdefault(w.where[m], []).append(m)
        gl = list(groups.values())
        lost = [] if len(gl) < 2 else [(p, q) for i, g1 in enumerate(gl) for g2 in gl[i + 1:] for p in g1[:3] for q in g2[:3]]
        births.append((len(tape) - 1, a, b, lost))
    # single omission of X_n, window until X's six is first used
    direct = []; spectators = {m for t in terminals for m in t} - set(X)
    wo = world_from(base)
    for gi, a, b, lost in births:
        if a in XU or b in XU:
            break
        if wo.where.get(a) is None or wo.where.get(a) != wo.where.get(b):
            break
        before = set(wo.parts[wo.where[a]].names)
        wo.pay(a, b, tape[gi][1])
        for p, q in lost:
            if wo.where.get(p) is not None and wo.where.get(p) == wo.where.get(q):
                direct.append({"birth": gi, "pair": [p, q], "spectator": bool({p, q} & spectators)})
                break
    res = {"after_X": after, "births": len(births), "losses": sum(1 for x in births if x[3]), "direct": direct}
    if os.environ.get("GENERATIONS") == "1":
        losses_after = {gi: lost for gi, a, b, lost in births if lost}
        gens = [[xi]]
        for _ in range(3):
            nxt_gen = set()
            for src in gens[-1]:
                nxt_gen |= set(successors(tape, src, losses_after))
            gens.append(sorted(nxt_gen))
        res["generations"] = [len(g) for g in gens[1:]]
    return res


if __name__ == "__main__":
    seed, samples, F = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    ns = [int(v) for v in sys.argv[4].split(",")]
    rng = random.Random(seed); out = {}
    for n in ns:
        t0 = time.time()
        base, terminals = build(n)
        X = (terminals[0][0], terminals[1][0])
        Fn = F if F > 0 else 10 * n  # F <= 0: ten family births per terminal six
        rs = [run_one(base, terminals, X, rng, Fn) for _ in range(samples)]
        out[n] = {"terminals": len(terminals), "base_births": len(base),
                  "after_X": sorted({tuple(r["after_X"]) for r in rs})[:2],
                  "mean_direct": sum(len(r["direct"]) for r in rs) / samples,
                  "direct_from_spectators": sum(sum(d["spectator"] for d in r["direct"]) for r in rs) / samples,
                  "mean_losses": sum(r["losses"] for r in rs) / samples, "family_births": Fn,
                  "mean_generations": [sum(r["generations"][g] for r in rs) / samples for g in range(3)] if rs and "generations" in rs[0] else None,
                  "direct_hist": {str(k): v for k, v in sorted(__import__("collections").Counter(len(r["direct"]) for r in rs).items())},
                  "seconds": round(time.time() - t0)}
        print(n, json.dumps(out[n]), flush=True)
    json.dump(out, open(f"../results/fanout_{ORDER}_prep{os.environ.get('PREP', '0')}_gen{os.environ.get('GENERATIONS', '0')}_{seed}_{samples}_{F}.json", "w"), indent=1)
