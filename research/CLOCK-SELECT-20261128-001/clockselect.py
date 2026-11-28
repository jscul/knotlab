"""clockselect.py: the closing knot's pairs as the selection (CLOCK-SELECT-20261128-001; README.md, frozen G, P1-P2).

At a grown closure every distinction has the round of its first holder (its birth) and of its second (its completion).
A314 decides an unheld pair at its later distinction's birth, and it is eligible when one of the two was complete by
then. The selection read off that record, one fixed choice per closure:
  K  the eligible pairs that include a distinction completed in the closing round: the closing knot's pairs.
The decision-round reading (the eligible pairs decided in the last round in which a distinction was born) is kept as an
identity check only: it is the natural rule at round 1 and equals K at every later closure (item 1).
For K, at every census-start closure and at the sampled closures: does it commute, and with which closing sign?
    clockselect.py [--out DIR] [--probe]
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
sys.path.insert(0, str(ROOT / "research" / "EVEN-ORIENT-20261127-001"))
import evenorient as EO  # noqa: E402  (history, census_starts, forbid, SECOND_SEED: growth and starts only)

WHOLE_ROWS = ROOT / "research/NATIVE-CARRY-20261128-001/referee-R1/population_rows.jsonl.gz"


def record(stages):
    """per distinction: its holders, birth round (first holder) and completion round (second holder)"""
    holders, born, done = collections.defaultdict(list), {}, {}
    old = 0
    for t, stage in enumerate(stages):
        for k in range(old, len(stage)):
            for d in stage[k]:
                holders[d].append(k)
                if d in born:
                    done[d] = t
                else:
                    born[d] = t
        old = len(stage)
    assert all(len(h) == 2 for h in holders.values())
    return {d: tuple(h) for d, h in holders.items()}, born, done


def unheld(holders):
    return [(x, y) for x, y in itertools.combinations(sorted(holders), 2)
            if len(set(holders[x]) | set(holders[y])) == 4]


def eligible(holders, born, done):
    return [(x, y) for x, y in unheld(holders) if min(done[x], done[y]) <= max(born[x], born[y])]


def commutes_and_sign(holders, F, order):
    cover = collections.Counter()
    pos = {k: i for i, k in enumerate(order)}
    sign = 0
    for x, y in F:
        for u in holders[x]:
            for v in holders[y]:
                cover[frozenset((u, v))] += 1
        a1, a2 = sorted(pos[k] for k in holders[x])
        b1, b2 = sorted(pos[k] for k in holders[y])
        sign ^= int(a1 < b1 < a2 < b2 or b1 < a1 < b2 < a2)
    return all(c % 2 == 0 for c in cover.values()), sign, cover


def start_counts(holders, done, n0):
    meet = collections.Counter()
    for d, (a, b) in holders.items():
        if done[d] == 0:
            meet[frozenset((a, b))] += 1
    m = {u: sum(k for e, k in meet.items() if u in e) for u in range(n0)}
    return meet, m


def item3_formula(n0, h, P, meet, m):
    """item 3: at a round-1 closure, the number of K's pairs at each pair of knots"""
    mm = lambda u, w: meet[frozenset((u, w))]
    out = {}
    for u in range(n0):
        c = sum(m[u] - mm(u, p) for p in P if p != u)
        if c:
            out[frozenset((h, u))] = c
    for p in P:
        for u in range(n0):
            if u == p:
                continue
            c = m[u] - mm(u, p) + ((m[p] - mm(p, u)) if u in P else 0)
            if c:
                out[frozenset((p, u))] = c
    return out


def item4_sign(n0, meet, m):
    """item 4: with every start knot a parent and all m_u of one parity, K's sign"""
    E = sum(meet.values())
    if all(m[u] % 2 == 0 for u in range(n0)):
        return E % 2
    return (E + n0 * (n0 - 1) // 2) % 2


def read_closure(stages, rng):
    holders, born, done = record(stages)
    R = len(stages) - 1
    n, n0 = len(stages[-1]), len(stages[0])
    births = n - len(stages[-2])
    pairs = eligible(holders, born, done)
    K = [p for p in pairs if done[p[0]] == R or done[p[1]] == R]
    L = max(max(born[x], born[y]) for x, y in pairs) if pairs else None
    D = [p for p in pairs if max(born[p[0]], born[p[1]]) == L]
    row = {"rounds": R, "knots": n, "start knots": n0, "closing births": births, "eligible": len(pairs),
           "nothing born in the closing round": all(b < R for b in born.values())}
    if R >= 2:
        row["K equals the decision-round pairs"] = sorted(K) == sorted(D)
    else:
        start_whole = [p for p in pairs if done[p[0]] == 0 and done[p[1]] == 0]
        row["decision-round pairs are all unheld pairs, K plus the start knots' whole choice"] = (
            sorted(D) == sorted(unheld(holders)) and sorted(K + start_whole) == sorted(D)
            and not set(K) & set(start_whole))
        nat = commutes_and_sign(holders, D, list(range(n))) if D else (None, None, None)
        sw = commutes_and_sign(holders, start_whole, list(range(n))) if start_whole else (True, 0, None)
        row["natural rule"] = {"commutes": nat[0], "sign": nat[1] if nat[0] else None}
        row["start knots' whole choice"] = {"pairs": len(start_whole), "commutes": sw[0],
                                            "sign": sw[1] if sw[0] else None}
    if not K:
        row["K"] = {"pairs": 0}
        return row
    orders = [list(range(n))] + [rng.sample(range(n), n) for _ in range(2)]
    res = [commutes_and_sign(holders, K, o) for o in orders]
    ok = res[0][0]
    row["K"] = {"pairs": len(K), "commutes": ok, "sign": res[0][1] if ok else None,
                "order independent": (len({r[1] for r in res}) == 1) if ok else None,
                "pairs of knots at an odd count": sum(1 for c in res[0][2].values() if c % 2)}
    if R == 1 and births == 1:
        h = n0
        P = sorted(a for d, (a, b) in holders.items() if b == h)
        meet, m = start_counts(holders, done, n0)
        formula = item3_formula(n0, h, P, meet, m)
        direct = {k: v for k, v in res[0][2].items() if v}
        row["item 3 agrees"] = formula == direct
        row["newborn meets every start knot"] = P == list(range(n0))
        if P == list(range(n0)):
            one_parity = len({m[u] % 2 for u in range(n0)}) == 1 and (m[0] % 2 == 0 or n0 % 2 == 0)
            row["item 4 commuting condition agrees"] = one_parity == ok
            if ok:
                row["item 4 sign agrees"] = item4_sign(n0, meet, m) == res[0][1]
        if row["natural rule"]["commutes"] and row["start knots' whole choice"]["commutes"]:
            row["item 2 additivity agrees"] = ok and res[0][1] == (row["natural rule"]["sign"] +
                                                                  row["start knots' whole choice"]["sign"]) % 2
    return row


def ring_hub(n):
    """the hand-built closure: a ring of n start knots, one loose distinction each, closed by one knot meeting all n"""
    ring = [[i, (i + 1) % n] for i in range(n)]
    supports = [[] for _ in range(n)]
    for j, (a, b) in enumerate(ring):
        supports[a].append(j)
        supports[b].append(j)
    loose = [n + i for i in range(n)]
    for i in range(n):
        supports[i].append(loose[i])
    s0 = tuple(tuple(r) for r in supports)
    return [s0, s0 + (tuple(loose),)]


def census_categories():
    """from the whole-choice referee's recount: 'odd minimal', 'odd nonminimal only' or 'none', per census start"""
    cat = {}
    for line in gzip.open(WHOLE_ROWS, "rt"):
        r = json.loads(line)
        if r["population"] != "census starts":
            continue
        odd_any = bool(r["whole-choice sets by sign and size"]["odd"])
        mins = json.loads(r["minimal sets"]) if isinstance(r["minimal sets"], str) else r["minimal sets"]
        odd_min = any(x["sign"] == 1 for x in mins)
        cat[r["start index"]] = {"attains odd": r["birth choices attain odd"],
                                 "kind": "odd minimal" if odd_min else ("odd nonminimal only" if odd_any else "none")}
    return cat


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    rng = random.Random(20261128)
    t0 = time.time()
    cat = census_categories()
    pops = {"census starts": (EO.census_starts(), EO.CENSUS_ROUNDS, EO.CENSUS_CAP),
            "extension": (EO.forbid.extension(), EO.ROUNDS, EO.CAP),
            "second sample": ([s for n in EO.forbid.SAMPLE_SIZES for s in EO.forbid.sampled(n, 10000, EO.SECOND_SEED + n)],
                              EO.ROUNDS, EO.CAP)}
    rows = []
    for name, (starts, rounds, cap) in pops.items():
        t = time.time()
        for i, s in enumerate(starts):
            outcome, stages = EO.history(s, rounds, cap)
            if outcome != "grown closed":
                continue
            r = read_closure(stages, rng)
            r.update(population=name, index=i)
            if name == "census starts":
                r.update(cat[i])
            rows.append(r)
            if a.probe and i > 400:
                break
        print(f"{name}: {sum(r['population'] == name for r in rows)} closures, {time.time() - t:.1f}s", flush=True)
    fixtures = {f"ring of {n} closed by a knot meeting all": read_closure(ring_hub(n), rng) for n in (3, 4, 5, 6, 7)}
    secs = round(time.time() - t0, 1)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    if a.probe:
        print(f"probe done in {secs}s, peak {peak} MiB; nothing written", flush=True)
        return
    g, s = summarise(rows, cat, fixtures)
    s["seconds"], s["peak MiB"] = secs, peak
    (out / "gates.json").write_text(json.dumps(g, indent=1) + "\n")
    (out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    with gzip.open(out / "rows.jsonl.gz", "wt") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    print(f"done in {secs}s, peak {peak} MiB", flush=True)


def summarise(rows, cat, fixtures):
    g, s = {}, {}
    census = [r for r in rows if r["population"] == "census starts"]
    by = collections.Counter(c["kind"] for c in cat.values() if c["attains odd"])
    g["the referee's split: 152, 39 and 986 of 1,177"] = (by["odd minimal"], by["odd nonminimal only"], by["none"]) == (
        152, 39, 986)
    g["closures: 1,819 census (each categorized), 115 extension, 1,168 second sample"] = (
        len(census) == 1819 and all("kind" in r for r in census)
        and sum(r["population"] == "extension" for r in rows) == 115
        and sum(r["population"] == "second sample" for r in rows) == 1168)
    g["item 1: nothing born in the closing round, at every closure"] = all(r["nothing born in the closing round"]
                                                                           for r in rows)
    g["item 1: K equals the decision-round pairs at every later closure"] = all(
        r["K equals the decision-round pairs"] for r in rows if r["rounds"] >= 2)
    r1 = [r for r in census if r["rounds"] == 1]
    g["item 2: one birth at every round-1 census closure (1,713), and the split of the unheld pairs"] = (
        len(r1) == 1713 and all(r["closing births"] == 1 for r in r1) and all(
            r["decision-round pairs are all unheld pairs, K plus the start knots' whole choice"]
            for r in rows if r["rounds"] == 1))
    g["item 2: the natural rule commutes at 145 of 1,713 round-1 closures, odd at 53"] = (
        sum(bool(r["natural rule"]["commutes"]) for r in r1), sum(r["natural rule"]["sign"] == 1 for r in r1)) == (145, 53)
    g["item 2: where the natural rule and the start knots' whole choice both commute, K's sign is their sum"] = all(
        r["item 2 additivity agrees"] for r in rows if "item 2 additivity agrees" in r)
    g["item 3: the formula equals a direct count at every round-1 closure with a nonempty K"] = all(
        r["item 3 agrees"] for r in rows if "item 3 agrees" in r) and sum("item 3 agrees" in r for r in r1) >= 1
    g["item 4: the commuting condition and the sign where the newborn meets every start knot"] = all(
        r.get("item 4 commuting condition agrees", True) and r.get("item 4 sign agrees", True) for r in rows)
    fx = {k: {"commutes": v["K"].get("commutes"), "sign": v["K"].get("sign"), "pairs": v["K"]["pairs"]}
          for k, v in fixtures.items()}
    r17 = next(r for r in census if r["index"] == 17)
    r5088 = next(r for r in census if r["index"] == 5088)
    g["fixtures: census start 17 odd; 5088 not commuting at six pairs of knots; rings closed by a knot meeting all, "
      "odd exactly for odd rings"] = (
        r17["K"].get("commutes") and r17["K"].get("sign") == 1
        and r5088["K"].get("commutes") is False and r5088["K"]["pairs of knots at an odd count"] == 6
        and all(fx[f"ring of {n} closed by a knot meeting all"]["commutes"]
                and fx[f"ring of {n} closed by a knot meeting all"]["sign"] == n % 2 for n in (3, 4, 5, 6, 7)))
    g["every commuting K has the same sign in three orders"] = all(
        r["K"]["order independent"] for r in rows if r["K"].get("commutes"))
    g["all gates"] = all(g.values())
    s["fixtures"] = fx
    target = [r for r in census if r.get("attains odd") and r["kind"] == "none"]
    odd_k = [r for r in target if r["K"].get("commutes") and r["K"].get("sign") == 1]
    s["P1"] = {"holds": all(r["rounds"] == 1 and r.get("newborn meets every start knot") for r in odd_k),
               "closures of the 986 where K commutes and closes odd": [
                   dict(index=r["index"], rounds=r["rounds"], start_knots=r["start knots"],
                        newborn_meets_every_start_knot=r.get("newborn meets every start knot")) for r in odd_k]}
    r2408 = next((r for r in census if r["index"] == 2408), None)
    s["census start 2408 (a ring of five, one loose distinction each)"] = (
        {"closes": True, "rounds": r2408["rounds"], "kind": r2408["kind"], "K": r2408["K"],
         "newborn meets every start knot": r2408.get("newborn meets every start knot")} if r2408 else {"closes": False})
    table = {}
    for name in ("census starts", "extension", "second sample"):
        rs = [r for r in rows if r["population"] == name]
        groups = {"all": rs, "round 1": [r for r in rs if r["rounds"] == 1],
                  "later rounds": [r for r in rs if r["rounds"] > 1]}
        if name == "census starts":
            for k in ("odd minimal", "odd nonminimal only", "none"):
                for rnd, test in (("round 1", lambda r: r["rounds"] == 1), ("later", lambda r: r["rounds"] > 1)):
                    groups[f"attaining odd, {k}, {rnd}"] = [r for r in rs if r.get("attains odd") and r["kind"] == k
                                                            and test(r)]
            groups["not attaining odd"] = [r for r in rs if not r.get("attains odd")]
        entry = {}
        for gname, grp in groups.items():
            e = {"closures": len(grp), "K nonempty": sum(1 for r in grp if r["K"]["pairs"]),
                 "K commutes": sum(1 for r in grp if r["K"].get("commutes")),
                 "K commutes, odd": sum(1 for r in grp if r["K"].get("commutes") and r["K"].get("sign") == 1)}
            mo = [r for r in grp if r.get("newborn meets every start knot")]
            e["newborn meets every start knot"] = len(mo)
            e["of those, K commutes and closes odd"] = sum(1 for r in mo if r["K"].get("commutes")
                                                           and r["K"].get("sign") == 1)
            entry[gname] = e
        table[name] = entry
    s["P2"] = table
    return g, s


if __name__ == "__main__":
    main()
