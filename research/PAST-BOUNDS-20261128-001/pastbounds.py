"""pastbounds.py: past the census bounds (PAST-BOUNDS-20261128-001; README.md, frozen predictions G, P1-P3).

Every five-knot start with exactly D distinctions under the census's other rules (shared distinctions one or two to a
pair of knots on a connected set of pairs, zero to two loose distinctions at a knot, at least three places at every
knot), one vote per start up to relabelling, for D = 12 (the census's own five-knot starts, a gate), 13 and 14. Each is
grown by ordinary parity growth (four rounds, forty knots, as the census). At every closure:
  - whether some birth choice closes odd (A314; an exact span test);
  - whether some set of knots has an odd whole choice, and whether an odd one is minimal (the whole-choice study);
  - the closing knot's pairs K (the clock study): whether they commute, and their sign;
  - the eligible-partner reading found by the clock study's referee (measured, no predictive status).
    pastbounds.py [--out DIR] [--probe]
"""
import argparse
import collections
import gzip
import itertools
import json
import random
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for sub in ("EVEN-ORIENT-20261127-001", "NATIVE-CARRY-20261128-001", "CLOCK-SELECT-20261128-001"):
    sys.path.insert(0, str(ROOT / "research" / sub))
import evenorient as EO  # noqa: E402  (history, census_starts, forbid)
import nativecarry as NC  # noqa: E402  (pattern, is_carrier, cells_of, sign, closure_values)
import clockselect as CS  # noqa: E402  (record, eligible, read_closure)

forbid = EO.forbid
WITNESS = (5, ((0, 1, 1), (0, 2, 1), (0, 3, 2), (0, 4, 2), (1, 3, 1), (2, 4, 1), (3, 4, 1)), (1, 1, 1, 1, 1))
# the reviewer's two 13-distinction starts with four parents (w = 0, a = 1, b = 2, c = 3, d = 4)
ALPHA = (5, ((0, 1, 2), (0, 2, 2), (1, 2, 2), (1, 3, 1), (1, 4, 1), (3, 4, 1)), (0, 1, 1, 1, 1))
BETA = (5, ((0, 1, 2), (0, 2, 2), (1, 2, 1), (1, 3, 1), (1, 4, 1), (3, 4, 2)), (0, 1, 1, 1, 1))


def starts_with(n, D):
    """every start of n knots and exactly D distinctions under the census's rules, once up to relabelling"""
    pairs = list(itertools.combinations(range(n), 2))
    seen, out = set(), []
    for mult in itertools.product((0, 1, 2), repeat=len(pairs)):
        S = sum(mult)
        if S > D:
            continue
        edges = [p for p, k in zip(pairs, mult) if k]
        if len(edges) < n - 1 or not forbid.connected(n, edges):
            continue
        shared = [sum(k for (a, b), k in zip(pairs, mult) if i in (a, b)) for i in range(n)]
        need = D - S
        if need > 2 * n:
            continue
        for loose in itertools.product((0, 1, 2), repeat=n):
            if sum(loose) != need or any(s + l < 3 for s, l in zip(shared, loose)):
                continue
            key = forbid.canonical(n, {p: k for p, k in zip(pairs, mult) if k}, loose)
            if key in seen:
                continue
            seen.add(key)
            out.append((n, key[0], key[1]))
    return out


def attains_odd(holders, pairs, n):
    """some birth choice closes odd: the vector with only the sign bit lies in the span of the pairs' columns"""
    index = {frozenset(e): i for i, e in enumerate(itertools.combinations(range(n), 2))}
    piv = {}
    target = 1
    for x, y in pairs:
        col = 0
        a1, a2 = sorted(holders[x])
        b1, b2 = sorted(holders[y])
        col ^= int(a1 < b1 < a2 < b2 or b1 < a1 < b2 < a2)
        for u in holders[x]:
            for v in holders[y]:
                col ^= 1 << (1 + index[frozenset((u, v))])
        while col:
            h = col.bit_length() - 1
            if h in piv:
                col ^= piv[h]
            else:
                piv[h] = col
                break
    while target:
        h = target.bit_length() - 1
        if h not in piv:
            return False
        target ^= piv[h]
    return True


def whole_choice_category(n, values):
    """'odd minimal', 'odd nonminimal only' or 'none', over every subset of the closure's knots: a subset transform over
    GF(2) gives, for every set of knots, the parities of its whole choice at each pair of knots, its sign in index order,
    and whether it has a cell (a separate bit per group of four holders)"""
    pid = {e: i for i, e in enumerate(itertools.combinations(range(n), 2))}
    SIGN = len(pid)
    PAIRS = (1 << SIGN) - 1
    sub = [0] * (1 << n)
    group = {}
    for i, j in itertools.combinations(range(len(values)), 2):
        x, y = values[i], values[j]
        if len({*x, *y}) < 4:
            continue
        mask = (1 << x[0]) | (1 << x[1]) | (1 << y[0]) | (1 << y[1])
        sig = 0
        for u in x:
            for v in y:
                sig ^= 1 << pid[(min(u, v), max(u, v))]
        a1, a2 = sorted(x)
        b1, b2 = sorted(y)
        sig ^= int(a1 < b1 < a2 < b2 or b1 < a1 < b2 < a2) << SIGN
        if mask not in group:
            group[mask] = 1 << (SIGN + 1 + len(group))
            sub[mask] ^= group[mask]
        sub[mask] ^= sig
    for k in range(n):
        bit = 1 << k
        for S in range(1 << n):
            if S & bit:
                sub[S] ^= sub[S ^ bit]
    W = [(v & PAIRS) == 0 and (v >> (SIGN + 1)) != 0 for v in sub]
    odd = [W[S] and (sub[S] >> SIGN) & 1 for S in range(1 << n)]
    Z = [int(w) for w in W]
    for k in range(n):
        bit = 1 << k
        for S in range(1 << n):
            if S & bit and Z[S ^ bit]:
                Z[S] = 1
    nsets = sum(W)
    odd_min = any(odd[S] and all(not Z[S ^ (1 << k)] for k in range(n) if S >> k & 1) for S in range(1 << n) if W[S])
    if odd_min:
        return "odd minimal", nsets
    return ("odd nonminimal only" if any(odd) else "none"), nsets


def eligible_partner_reading(holders, born, done):
    """the clock study's referee's rule: in each decision round, a pair fails when its two distinctions have different
    numbers of eligible partners decided in that round"""
    pairs = CS.eligible(holders, born, done)
    by_round = collections.defaultdict(list)
    for x, y in pairs:
        by_round[max(born[x], born[y])].append((x, y))
    out = []
    for t, ps in by_round.items():
        deg = collections.Counter(v for p in ps for v in p)
        out += [(x, y) for x, y in ps if deg[x] != deg[y]]
    return out


def read(start, rng):
    outcome, stages = EO.history(start, EO.CENSUS_ROUNDS, EO.CENSUS_CAP)
    row = {"outcome": outcome, "rounds": len(stages) - 1}
    if outcome != "grown closed":
        return row
    holders, born, done = CS.record(stages)
    pairs = CS.eligible(holders, born, done)
    n = len(stages[-1])
    values = NC.closure_values(stages[-1])
    row["knots"] = n
    row["attains odd"] = attains_odd(holders, pairs, n)
    row["whole-choice category"], row["whole-choice sets"] = whole_choice_category(n, values)
    k = CS.read_closure(stages, rng)
    row["K"] = k["K"]
    for key in ("item 3 agrees", "item 4 commuting condition agrees", "item 4 sign agrees", "newborn meets every start knot",
                "closing births"):
        if key in k:
            row[key] = k[key]
    ep = eligible_partner_reading(holders, born, done)
    if ep:
        ok, sg, _ = CS.commutes_and_sign(holders, ep, list(range(n)))
        row["eligible-partner reading"] = {"pairs": len(ep), "commutes": ok, "sign": sg if ok else None}
    else:
        row["eligible-partner reading"] = {"pairs": 0}
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    rng = random.Random(20261128)
    t0 = time.time()
    census = EO.census_starts()
    census_index = {(n, m, l): i for i, (n, m, l) in enumerate(census)}
    rows = []
    counts = {}
    for D in (12, 13, 14):
        t = time.time()
        starts = starts_with(5, D)
        counts[D] = len(starts)
        for j, s in enumerate(starts):
            r = read(s, rng)
            r.update(D=D, start=[s[0], [list(e) for e in s[1]], list(s[2])], census=census_index.get(s))
            rows.append(r)
            if a.probe and j > 300:
                break
        print(f"D={D}: {len(starts)} starts, {time.time() - t:.1f}s", flush=True)
    wkey = (5,) + forbid.canonical(5, {(x, y): k for x, y, k in WITNESS[1]}, WITNESS[2])
    witness = read(WITNESS, rng)
    fixtures = {"alpha": read(ALPHA, rng), "beta": read(BETA, rng)}
    secs = round(time.time() - t0, 1)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    if a.probe:
        print(f"probe done in {secs}s, peak {peak} MiB; nothing written", flush=True)
        return
    g, s = summarise(rows, counts, wkey, witness, fixtures)
    s["seconds"], s["peak MiB"] = secs, peak
    (out / "gates.json").write_text(json.dumps(g, indent=1) + "\n")
    (out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    with gzip.open(out / "rows.jsonl.gz", "wt") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    print(f"done in {secs}s, peak {peak} MiB", flush=True)


def summarise(rows, counts, wkey, witness, fixtures):
    g, s = {}, {}
    census = json.loads((ROOT / "research/FORBID-EDITS-20261126-001/starts.json").read_text())
    c12 = sum(1 for n, m, l in census if n == 5 and sum(k for _, _, k in m) + sum(l) == 12)
    rows12 = [r for r in rows if r["D"] == 12]
    g["(i) the enumeration is the census's five-knot starts with 12 distinctions, start for start"] = (
        counts[12] == c12 and all(r["census"] is not None for r in rows12))
    clock = {r["index"]: r for r in map(json.loads, gzip.open(ROOT / "research/CLOCK-SELECT-20261128-001/rows.jsonl.gz", "rt"))
             if r["population"] == "census starts"}
    closed12 = [r for r in rows12 if r["outcome"] == "grown closed"]
    want = {i for i, (n, m, l) in enumerate(census) if n == 5 and sum(k for _, _, k in m) + sum(l) == 12 and i in clock}
    kinds = {"odd minimal": "odd minimal", "odd nonminimal only": "odd nonminimal only", "none": "none"}
    g["(ii) at 12 distinctions the closures and their verdicts equal the archived census rows (872)"] = (
        {r["census"] for r in closed12} == want and len(want) == 872 and all(
            clock[r["census"]]["K"] == r["K"] and clock[r["census"]].get("attains odd") == r["attains odd"]
            and clock[r["census"]]["kind"] == kinds[r["whole-choice category"]] for r in closed12))
    keys = {(r["start"][0], tuple(tuple(e) for e in r["start"][1]), tuple(r["start"][2])) for r in rows if r["D"] == 14}
    g["(iii) the witness: enumerated, round 1, one birth meeting all five, attains odd, no odd whole-choice set, K odd"] = (
        wkey in keys and witness.get("rounds") == 1 and witness.get("closing births") == 1
        and witness.get("newborn meets every start knot") and witness.get("attains odd")
        and witness.get("whole-choice category") == "none" and witness["K"].get("commutes") and witness["K"].get("sign") == 1)
    g["(iv) the clock study's items 3 and 4 hold where defined (one-birth round-1 closures with K nonempty)"] = all(
        r.get("item 3 agrees", True) and r.get("item 4 commuting condition agrees", True) and r.get("item 4 sign agrees", True)
        for r in rows if r["outcome"] == "grown closed")
    target = lambda r: (r["outcome"] == "grown closed" and r["attains odd"] and r["whole-choice category"] == "none")
    k_odd = lambda r: r["K"].get("commutes") and r["K"].get("sign") == 1
    ep = lambda r: r["eligible-partner reading"]
    t12 = [r for r in rows12 if target(r)]
    g["(v) at 12 distinctions the eligible-partner reading closes odd exactly at census starts 6797 and 7055, commuting at 22"] = (
        sorted(r["census"] for r in t12 if ep(r).get("commutes") and ep(r).get("sign") == 1) == [6797, 7055]
        and sum(1 for r in t12 if ep(r).get("commutes")) == 22)
    r1 = [r for r in rows if r["D"] in (13, 14) and r["outcome"] == "grown closed" and r["rounds"] == 1]
    g["(vi) item 3: at every round-1 closure of 13 or 14 distinctions where K closes odd, an odd whole-choice set exists, "
      "or one birth meets all five start knots and D is even"] = all(
        r["whole-choice category"] != "none" or (r.get("newborn meets every start knot") and r["D"] % 2 == 0)
        for r in r1 if k_odd(r))
    g["(vi) the reviewer's two 13-distinction starts: K odd and an odd whole-choice set"] = all(
        f.get("outcome") == "grown closed" and k_odd(f) and f.get("whole-choice category") != "none"
        for f in fixtures.values())
    g["one birth at every round-1 closure"] = all(r.get("closing births", 1) == 1 for r in rows
                                                  if r["outcome"] == "grown closed" and r["rounds"] == 1)
    g["all gates"] = all(g.values())
    later_hits = [r for r in rows if r["D"] in (13, 14) and target(r) and k_odd(r) and r["rounds"] > 1]
    all_hits = [r for r in rows if r["D"] in (13, 14) and target(r) and k_odd(r)]
    s["P1"] = {"holds": not later_hits,
               "later closures where K closes odd with no odd whole-choice set": [dict(D=r["D"], start=r["start"], rounds=r["rounds"]) for r in later_hits]}
    s["P2 (a consequence of P1 and item 3)"] = {"holds": not any(r["D"] == 13 for r in all_hits),
                                                "at 13": sum(r["D"] == 13 for r in all_hits)}
    s["targets where K closes odd"] = [dict(D=r["D"], start=r["start"], rounds=r["rounds"],
                                            newborn_meets_every_start_knot=r.get("newborn meets every start knot"))
                                       for r in all_hits]
    table = {}
    for D in (12, 13, 14):
        rs = [r for r in rows if r["D"] == D]
        cl = [r for r in rs if r["outcome"] == "grown closed"]
        tg = [r for r in cl if target(r)]
        e = {"starts": len(rs), "outcomes": dict(collections.Counter(r["outcome"] for r in rs)),
             "closures": len(cl), "closures by round": dict(collections.Counter(r["rounds"] for r in cl)),
             "attaining odd": sum(1 for r in cl if r["attains odd"]),
             "attaining odd, by whole-choice category": dict(collections.Counter(
                 r["whole-choice category"] for r in cl if r["attains odd"])),
             "K commutes": sum(1 for r in cl if r["K"].get("commutes")),
             "K commutes, odd": sum(1 for r in cl if k_odd(r)),
             "with no odd whole-choice set (attaining odd)": len(tg),
             "of those, K commutes": sum(1 for r in tg if r["K"].get("commutes")),
             "of those, K commutes and closes odd": sum(1 for r in tg if k_odd(r)),
             "of those, the eligible-partner reading commutes and closes odd": sum(
                 1 for r in tg if r["eligible-partner reading"].get("commutes") and r["eligible-partner reading"].get("sign") == 1),
             "round-1 closures with more than one birth": sum(1 for r in cl if r["rounds"] == 1
                                                              and r.get("closing births", 1) > 1)}
        for gname, grp in (("round 1, newborn meets every start knot",
                            [r for r in tg if r["rounds"] == 1 and r.get("newborn meets every start knot")]),
                           ("round 1, newborn misses a start knot",
                            [r for r in tg if r["rounds"] == 1 and not r.get("newborn meets every start knot")]),
                           ("later rounds", [r for r in tg if r["rounds"] > 1])):
            e["targets: " + gname] = {"closures": len(grp),
                                      "K commutes": sum(1 for r in grp if r["K"].get("commutes")),
                                      "K commutes, odd": sum(1 for r in grp if k_odd(r))}
        table[str(D)] = e
    s["P3"] = table
    s["witness"] = {k: witness.get(k) for k in ("rounds", "attains odd", "whole-choice category", "K", "newborn meets every start knot")}
    return g, s


if __name__ == "__main__":
    main()
