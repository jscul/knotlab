"""Steps 2 and 3 of the advisor's plan (UNAIDED-CONTROL-20261214-001).

For a recorded joint-control tape in its all-B history (every contribution grown the narrowing way):
  * its exact chance from the seed, and from the state after the seed's first birth, under uniform eligible first name
    then uniform legal partner (a pair in a part of m names among N eligible names: 2 / (N (m - 1))) and under uniform
    legal pairs (1 / the number of legal pairs), read off the menus at every birth;
  * the birth at which the probe's two names separate;
  * which earlier births are each necessary for the separation: withhold one birth whose issued six no later birth uses,
    replay the rest on the same names, and ask whether the probe's names meet at the end.
Tapes: THREE-INPUTS' two contributions inside one six (probe (13, 3)) and its three-contribution tree (probe (68, 135)).
"""
import json, math, os, sys
from ref_engine import RefWorld

ENGINE = os.environ.get("ENGINE", "ref")


def world():
    if ENGINE == "law3":
        from engine import World
        return World()
    return RefWorld()


def all_b_tape(prelude, contrib, tape):
    """The full birth list of the all-B history (prelude, the two inside births of each contribution in way B, then the
    common tape) with the issued six of every birth."""
    births = list(prelude)
    issued = [tuple(range(9 + 6 * i, 15 + 6 * i)) for i in range(len(prelude))]
    n = 9 + 6 * len(prelude)
    base = n
    for j, ci in enumerate(contrib):
        u = issued[ci]; v1 = base + 12 * j
        births.append((u[0], u[1])); issued.append(tuple(range(n, n + 6))); n += 6
        births.append((u[2], v1)); issued.append(tuple(range(n, n + 6))); n += 6
    for x, y in tape:
        births.append((x, y)); issued.append(tuple(range(n, n + 6))); n += 6
    return births, issued


def meets(w, a, b):
    return a in w.where and b in w.where and w.where[a] == w.where[b]


def chances(births, issued):
    w = world()
    logf = logp = 0.0
    log_local_f = log_local_p = 0.0
    rows = []
    for t, ((x, y), U) in enumerate(zip(births, issued)):
        sizes = [len(p.names) for p in w.parts.values()]
        N = sum(s for s in sizes if s >= 2)
        m = len(w.parts[w.where[x]].names)
        assert w.where[x] == w.where[y], (t, x, y)
        pf = 2.0 / (N * (m - 1))
        pairs = sum(s * (s - 1) // 2 for s in sizes)
        pp = 1.0 / pairs
        logf += math.log10(pf); logp += math.log10(pp)
        if t > 0:
            log_local_f += math.log10(pf); log_local_p += math.log10(pp)
        rows.append({"birth": t + 1, "pair": [x, y], "part": m, "eligible": N, "legal_pairs": pairs})
        w.pay(x, y, U)
    return {"log10_first_name": logf, "log10_uniform_pairs": logp, "log10_first_name_after_first_birth": log_local_f,
            "log10_uniform_pairs_after_first_birth": log_local_p, "menus": rows}


def replay(births, issued, skip=None, upto=None):
    w = world()
    for t, ((x, y), U) in enumerate(zip(births, issued)):
        if upto is not None and t >= upto:
            break
        if t == skip:
            continue
        if not meets(w, x, y):
            return None
        w.pay(x, y, U)
    return w


def necessary(births, issued, probe):
    a, b = probe
    sep = None
    w = world()
    for t, ((x, y), U) in enumerate(zip(births, issued)):
        before = meets(w, a, b)
        w.pay(x, y, U)
        if before and not meets(w, a, b):
            sep = t
    used = set(n for x, y in births for n in (x, y))
    result = {"separating_birth": None if sep is None else sep + 1, "necessary": [], "withholdable": 0,
              "illegal_when_withheld": 0}
    if sep is None:
        return result
    for t in range(sep):
        if any(n in used for n in issued[t]):
            continue  # its six is used later; withholding it would change the later births
        result["withholdable"] += 1
        w2 = replay(births, issued, skip=t, upto=sep + 1)
        if w2 is None:
            result["illegal_when_withheld"] += 1; continue
        if meets(w2, a, b):
            result["necessary"].append({"birth": t + 1, "pair": list(births[t])})
    return result


if __name__ == "__main__":
    out = {}
    w2 = json.load(open("../../THREE-INPUTS-20261214-001/results/witnesses2_ref.json"))["two_inside_one_six"]
    tree = next(r for r in json.load(open("../../THREE-INPUTS-20261214-001/results/tree_ref_B_3_4_5_6_7_8.json")) if r["k"] == 3)
    cases = {
        "two contributions inside one six, probe (13, 3)": ([tuple(p) for p in w2["prelude"]], w2["contrib"],
                                                             [tuple(p) for p in w2["tape"]], tuple(w2["probe"])),
        "three-contribution tree, probe (68, 135)": ([tuple(p) for p in tree["prelude"]],
                                                     [(s - 9) // 6 for s in tree["contrib_sixes"]],
                                                     [tuple(p) for p in tree["tape"]], tuple(tree["probe"])),
    }
    for name, (prelude, contrib, tape, probe) in cases.items():
        births, issued = all_b_tape(prelude, contrib, tape)
        c = chances(births, issued)
        nec = necessary(births, issued, probe)
        out[name] = {"births": len(births), **{k: round(v, 2) for k, v in c.items() if k.startswith("log10")},
                     **nec, "menus": c["menus"]}
        print(name, json.dumps({k: v for k, v in out[name].items() if k != "menus"}))
    json.dump(out, open(f"../results/price_{ENGINE}.json", "w"), indent=1)
