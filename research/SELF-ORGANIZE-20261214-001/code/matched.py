"""Does changing one joined contribution change which later births are legal?

Test 1 of ../instrument.md. Matched pair of histories (a scaffold): a random prefix under uniform name
then partner; then the untouched six S1 issued by the prefix's last birth is grown in two ways with
the same number of births: A pays (u1, u2) then (u3, u4); B pays (u1, u2) then (u3, v1), v1 the first
name of the first inside birth's six. Names are matched by swapping u4 and v1. (Two pairings of S1's
own names at equal counts, such as (u1, u3) then (u2, u4), are a renaming of A and show nothing; B
changes how many unpaid names each knot keeps: 2, 6, 6 against 3, 5, 6.) Both then join S1 to another
untouched six S2 of the same part by the same named birth (u5, s). Then 40 further births: each is a
uniformly chosen pair that is legal in A; it is paid in both histories while legal in both, and
skipped otherwise. Legality is part membership (every pair inside a part can meet). Recorded: at each
step whether the two partitions of the matched names differ, and whether they still differ once the
names descended from S1 are removed.
"""
import json, random, sys
from collections import Counter
from engine import World
from law3 import origin, TooBig


def partition(w, phi=lambda n: n):
    return frozenset(frozenset(phi(n) for n in p.names) for p in w.parts.values())


def run(seed, trials, prefix, follow):
    rng = random.Random(seed)
    out = Counter(); first_diff = []; examples = []; growth = []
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
        S1 = rows[-1][2:]
        part = w.parts[w.where[S1[0]]]
        others = [o for o in {origin(n) for n in part.names} if o != origin(S1[0])
                  and all(m in part.names for m in range(9 + 6 * (o - 1), 9 + 6 * o)) and o > 0]
        others = [o for o in others if all(m in live for m in range(9 + 6 * (o - 1), 9 + 6 * o))]
        if not others:
            out["no second untouched six"] += 1; continue
        o2 = rng.choice(others); s2 = 9 + 6 * (o2 - 1)
        u1, u2, u3, u4, u5, u6 = S1
        v1 = nxt  # first name of the six issued by the first inside birth
        tapes = {"A": [(u1, u2), (u3, u4)], "B": [(u1, u2), (u3, v1)]}
        phi = lambda n: v1 if n == u4 else (u4 if n == v1 else n)  # A's name -> B's matched name
        worlds = {}
        try:
            for name, pairs in tapes.items():
                wv = World(); n2 = 9
                for r in rows:
                    wv.pay(r[0], r[1], tuple(r[2:]))
                n2 = nxt
                for (a, b) in pairs:
                    wv.pay(a, b, tuple(range(n2, n2 + 6))); n2 += 6
                wv.pay(u5, s2, tuple(range(n2, n2 + 6))); n2 += 6
                worlds[name] = wv
            nn = n2
        except (TooBig, AssertionError):
            out["setup failed"] += 1; continue
        A, B = worlds["A"], worlds["B"]
        def sig(wv):
            q = wv.parts[wv.where[u6]]
            return sorted((len(b.vars), len(b.words)) for b in q.blocks), len(q.names)
        out["S1 relation differs after the join" if sig(A) != sig(B) else "S1 relation same after the join"] += 1
        diff_at = None
        desc = set(S1) | set(range(nxt, nn))  # S1 and the sixes of its inside births and of the join
        kinds = Counter()  # per step with differing partitions: does it reach names not descended from S1?
        first_kind = None
        try:
            for step in range(follow):
                PA, PB = partition(A, phi), partition(B)
                if PA != PB:
                    ra = frozenset(q - desc for q in PA if q - desc)
                    rb = frozenset(q - desc for q in PB if q - desc)
                    kind = "only S1-descended names placed differently" if ra == rb else \
                        "names not descended from S1 placed differently"
                    kinds[kind] += 1
                    if diff_at is None:
                        diff_at, first_kind = step, kind
                live_a = list(A.where)
                x = live_a[rng.randrange(len(live_a))]
                part = A.parts[A.where[x]]
                y = x
                while y == x:
                    y = part.names[rng.randrange(len(part.names))]
                bx, by = phi(x), phi(y)
                if B.where.get(bx) is None or B.where.get(bx) != B.where.get(by):
                    kinds["drawn pair legal in A only"] += 1
                    continue  # draw again next step
                V = tuple(range(nn, nn + 6)); nn += 6
                if x in desc or y in desc:
                    desc |= set(V)
                A.pay(x, y, V); B.pay(bx, by, V)
        except TooBig:
            out["follow censored"] += 1; continue
        for kk, vv in kinds.items():
            out["steps: " + kk] += vv
        if diff_at is None:
            out["same legal pairs throughout"] += 1
        else:
            out["legal pairs differ"] += 1
            out["first difference: " + first_kind] += 1
            first_diff.append(diff_at)
            if len(examples) < 10:
                PA, PB = partition(A, phi), partition(B)
                only_a = [sorted(p) for p in PA - PB]; only_b = [sorted(p) for p in PB - PA]
                examples.append({"trial": t, "step": diff_at, "parts_only_in_A": [len(p) for p in only_a],
                                 "parts_only_in_B": [len(p) for p in only_b]})
    return {"seed": seed, "trials": trials, "prefix": prefix, "follow": follow, "outcomes": dict(out),
            "first_difference_steps": sorted(first_diff), "examples": examples}


if __name__ == "__main__":
    seed, trials, prefix, follow = map(int, sys.argv[1:5])
    res = run(seed, trials, prefix, follow)
    json.dump(res, open(f"../results/matched_{seed}_{trials}.json", "w"))
    print(json.dumps(res)[:1500])
