"""Two by two: does the effect of one contribution on later legal births depend on the other's history?

Test 2 of ../instrument.md. Four matched histories AA, AB, BA, BB: a sample prefix, then six S1 grown
in way A or B, six S2 grown in way A or B, the join (u5, s5), then follow births drawn legal in AA and
paid in all four while legal in all four. Each pair of names touching a descendant of S1 or S2 gets a
four-bit legality pattern (AA, AB, BA, BB), classed as in the design.
"""
import json, random, sys
from collections import Counter
from engine import World
from law3 import origin, TooBig

import os
# Way A pays (u1, u2) then (u3, u4). The variation (env VARIANT) is B: (u1, u2) then (u3, v1), names matched
# by swapping u4 and v1; or C: (u1, u2) then (v1, v2), matched by swapping u3 with v1 and u4 with v2.
VARIANT = os.environ.get("VARIANT", "B")
FOLLOW = os.environ.get("FOLLOW", "uniform")
CLASSES = os.environ.get("CLASSES", "descent")  # or "closure": S1 = names born from S1's own names alone  # or "descended": half the births take a first name descended from S1 or S2
WAYS = {"A": lambda u, v: [(u[0], u[1]), (u[2], u[3])],
        "B": lambda u, v: [(u[0], u[1]), (u[2], v)] if VARIANT == "B" else [(u[0], u[1]), (v, v + 1)]}
ORDER = ["AA", "AB", "BA", "BB"]


def matching_map(u, v):
    sw = {u[3]: v, v: u[3]} if VARIANT == "B" else {u[2]: v, v: u[2], u[3]: v + 1, v + 1: u[3]}
    return lambda n: sw.get(n, n)


def pattern_class(bits):
    aa, ab, ba, bb = bits
    if aa == ab == ba == bb:
        return "unchanged"
    if aa == ab and ba == bb:
        return "S1 way alone"
    if aa == ba and ab == bb:
        return "S2 way alone"
    if aa == bb and ab == ba:
        return "matching"
    return "one-sided gate"


def ancestry(n, d1, d2):
    return {(False, False): "neither", (True, False): "S1", (False, True): "S2", (True, True): "both"}[(n in d1, n in d2)]


def survey(worlds, maps, d1, d2):
    """Pattern counts by ancestry pair, over pairs with at least one descended name (in AA's names)."""
    names = list(worlds["AA"].where)
    key = {}
    for n in names:
        key[n] = tuple(worlds[k].where.get(maps[k](n)) for k in ORDER)
    groups = Counter((key[n], ancestry(n, d1, d2)) for n in names)
    items = list(groups.items())
    out = Counter()
    for i, ((ka, ca), na) in enumerate(items):
        for (kb, cb), nb in items[i:]:
            count = na * (na - 1) // 2 if (ka, ca) == (kb, cb) else na * nb
            if not count:
                continue
            bits = tuple(int(ka[j] is not None and ka[j] == kb[j]) for j in range(4))
            pair = "-".join(sorted((ca, cb)))
            out[(pair, pattern_class(bits))] += count
    return out


def run(seed, trials, prefix, follow):
    rng = random.Random(seed)
    out = Counter(); at_join = Counter(); at_end = Counter(); matching_steps = []; examples = []
    for t in range(trials):
        w = World(); nxt = 9; rows = []
        live = list(range(1, 9))
        try:
            for k in range(prefix):
                x = live[rng.randrange(len(live))]
                part = w.parts[w.where[x]]
                y = x
                while y == x:
                    y = part.names[rng.randrange(len(part.names))]
                U = tuple(range(nxt, nxt + 6)); nxt += 6
                w.pay(x, y, U); rows.append([x, y, *U])
                live.remove(x); live.remove(y); live += U
        except TooBig:
            out["prefix censored"] += 1; continue
        S1 = tuple(rows[-1][2:])
        part = w.parts[w.where[S1[0]]]
        others = [o for o in {origin(n) for n in part.names} if o > 0 and o != origin(S1[0])
                  and all(m in live and m in part.names for m in range(9 + 6 * (o - 1), 9 + 6 * o))]
        if not others:
            out["no second untouched six"] += 1; continue
        o2 = rng.choice(others); S2 = tuple(range(9 + 6 * (o2 - 1), 9 + 6 * o2))
        v1, w1 = nxt, nxt + 12  # first names of the first inside births of S1 and of S2
        p1, p2 = matching_map(S1, v1), matching_map(S2, w1)
        maps = {"AA": lambda n: n, "AB": p2, "BA": p1, "BB": lambda n: p1(p2(n))}
        worlds = {}
        try:
            for k in ORDER:
                wv = World()
                for r in rows:
                    wv.pay(r[0], r[1], tuple(r[2:]))
                n2 = nxt
                for (a, b) in WAYS[k[0]](S1, v1) + WAYS[k[1]](S2, w1):
                    wv.pay(a, b, tuple(range(n2, n2 + 6))); n2 += 6
                wv.pay(S1[4], S2[4], tuple(range(n2, n2 + 6))); n2 += 6
                worlds[k] = wv
            nn = n2
        except (TooBig, AssertionError):
            out["setup failed"] += 1; continue
        d1 = set(S1) | set(range(nxt, nxt + 12)) | set(range(nxt + 24, nn))
        d2 = set(S2) | set(range(nxt + 12, nxt + 24)) | set(range(nxt + 24, nn))
        c1 = set(S1) | set(range(nxt, nxt + 12)); c1.discard(S1[4])
        c2 = set(S2) | set(range(nxt + 12, nxt + 24)); c2.discard(S2[4])
        if CLASSES == "closure":
            d1, d2 = c1, c2  # classes by closure: names born from a contribution's own names alone
        s0 = survey(worlds, maps, d1, d2)
        at_join.update(s0)
        if any(c == "matching" for (_, c) in s0):
            out["matching right after the join"] += 1
        first_matching = None
        try:
            for step in range(follow):
                A = worlds["AA"]
                live_a = list(A.where)
                pool = [n for n in live_a if n in d1 or n in d2] if FOLLOW == "descended" and rng.random() < 0.5 else []
                x = (pool or live_a)[rng.randrange(len(pool or live_a))]
                part = A.parts[A.where[x]]
                y = x
                while y == x:
                    y = part.names[rng.randrange(len(part.names))]
                ok = all(worlds[k].where.get(maps[k](x)) is not None and
                         worlds[k].where.get(maps[k](x)) == worlds[k].where.get(maps[k](y)) for k in ORDER)
                if not ok:
                    out["drawn pair not legal in all four"] += 1
                    continue
                V = tuple(range(nn, nn + 6)); nn += 6
                if CLASSES == "closure":
                    for c in (c1, c2):
                        if x in c and y in c:
                            c |= set(V)
                        c.discard(x); c.discard(y)
                else:
                    if x in d1 or y in d1:
                        d1 |= set(V)
                    if x in d2 or y in d2:
                        d2 |= set(V)
                for k in ORDER:
                    worlds[k].pay(maps[k](x), maps[k](y), V)
                s = survey(worlds, maps, d1, d2)
                if first_matching is None and any(c == "matching" for (_, c) in s):
                    first_matching = step + 1
                    if len(examples) < 10:
                        examples.append({"trial": t, "step": step + 1,
                                         "matching": {"|".join(q): v for q, v in s.items() if q[1] == "matching"}})
        except TooBig:
            out["follow censored"] += 1; continue
        at_end.update(s)
        A = worlds["AA"]
        big = max(A.parts, key=lambda q: len(A.parts[q].names))
        for n in A.where:
            out["names at end: " + ancestry(n, d1, d2) + (", in the largest part" if A.where[n] == big else ", in another part")] += 1
        out["completed"] += 1
        if first_matching is not None:
            out["matching appears after the join"] += 1; matching_steps.append(first_matching)
    j = lambda c: {"|".join(q): v for q, v in sorted(c.items())}
    return {"classes": CLASSES, "variant": VARIANT, "follow_weighting": FOLLOW, "seed": seed, "trials": trials, "prefix": prefix, "follow": follow, "outcomes": dict(out),
            "first_matching_steps": sorted(matching_steps), "pairs_at_join": j(at_join), "pairs_at_end": j(at_end),
            "examples": examples}


if __name__ == "__main__":
    seed, trials, prefix, follow = map(int, sys.argv[1:5])
    res = run(seed, trials, prefix, follow)
    json.dump(res, open(f"../results/twobytwo_{VARIANT}_{FOLLOW}_{CLASSES}_{seed}_{trials}_{prefix}.json", "w"))
    print(json.dumps(res)[:3000])
