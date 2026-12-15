"""Step 4 of the advisor's plan: one census of narrowings in free histories (UNAIDED-CONTROL-20261214-001).

A closure is a six with every name born from births whose two inputs both lie in it (births paying one of its names
with an outside name are allowed; they are its outward payments). A closure is narrow when its unpaid names allow one
parity only, which under the law is the same as all its unpaid names lying in parts that hold nothing else (L1 of
SELF-ORGANIZE). Narrowing therefore happens only at a birth that divides a part, and is detected there, counting only
closures that shared the divided part with an outside name before the birth (the seed, origin 0, is never counted).

Two draws: uniform eligible first name then uniform legal partner ("first"), and uniform legal pair ("pairs"). For each
history, every narrowing is recorded with the closure's inside births, outward payments, unpaid names and the size of
the part that divided. Windows end at 200, 400, 800 and 1,600 births. Also recorded: births at which two or more
closures with an inside birth and at least three unpaid names narrow together ("joint departures").
"""
import json, os, random, sys, time
from collections import Counter, defaultdict
from ref_engine import RefWorld

WINDOWS = [200, 400, 800, 1600]


def run(seed, draw, births):
    rng = random.Random(seed)
    w = RefWorld()
    anc = {n: {0} for n in range(1, 9)}  # the seed is origin 0
    members = defaultdict(set); members[0] = set(range(1, 9))
    inside = Counter(); outward = Counter(); narrow = {}
    events = []; joint = []; tape = []
    nxt = 9; origin = 0
    for t in range(1, births + 1):
        parts = list(w.parts.values())
        if draw == "first":
            elig = [n for p in parts if len(p.names) >= 2 for n in p.names]
            x = elig[rng.randrange(len(elig))]
            names = w.parts[w.where[x]].names
            y = x
            while y == x:
                y = names[rng.randrange(len(names))]
        else:
            sizes = [len(p.names) * (len(p.names) - 1) // 2 for p in parts]
            r = rng.randrange(sum(sizes))
            for p, s in zip(parts, sizes):
                if r < s:
                    a = rng.randrange(len(p.names)); b = rng.randrange(len(p.names) - 1)
                    b += b >= a
                    x, y = p.names[a], p.names[b]; break
                r -= s
        P0 = set(w.parts[w.where[x]].names)
        U = tuple(range(nxt, nxt + 6)); nxt += 6; origin += 1
        both = anc[x] & anc[y]
        for o in both:
            inside[o] += 1
        for o in anc[x] ^ anc[y]:
            outward[o] += 1
        for n in U:
            anc[n] = set(both) | {origin}
        for o in both | {origin}:
            members[o] |= set(U)
        for n in (x, y):
            for o in anc[n]:
                members[o].discard(n)
        w.pay(x, y, U); tape.append((x, y, U))
        # parts that now hold the old part's names and the new six
        after = {w.where[n] for n in (P0 - {x, y}) | set(U) if n in w.where}
        if len(after) <= 1:
            continue
        newly = []
        for pid in after:
            Q = w.parts[pid].names
            common = set.intersection(*(anc[n] for n in Q)) if Q else set()
            for o in common:
                if o == 0 or o in narrow or not members[o]:
                    continue
                # it must have shared the divided part with an outside name before this birth
                if all(o in anc[n] for n in P0 - {x, y}):
                    continue
                if all(set(w.parts[w.where[n]].names) <= members[o] for n in members[o]):
                    narrow[o] = t
                    ev = {"t": t, "origin": o, "inside": inside[o], "outward": outward[o], "unpaid": len(members[o]),
                          "divided_part": len(P0)}
                    events.append(ev); newly.append(ev)
        big = [e for e in newly if e["inside"] >= 1 and e["unpaid"] >= 3]
        if len(big) >= 2:
            os_ = [e["origin"] for e in big]
            jt = {"t": t, "closures": os_, "divided_part": len(P0)}
            jt.update(joint_test(tape, P0 - {x, y}, w, {o: set(members[o]) for o in os_}, anc))
            joint.append(jt)
    return {"seed": seed, "draw": draw, "births": births, "events": events, "joint_departures": joint}


def replay_until(tape, skip):
    w = RefWorld()
    for i, (x, y, U) in enumerate(tape):
        if i == skip:
            continue
        if w.where.get(x) is None or w.where.get(x) != w.where.get(y):
            return None
        w.pay(x, y, U)
    return w


def joint_test(tape, P0rest, w, closures, anc, max_pairs=4):
    """At a joint departure: losses = pairs of surviving names of the divided part, outside the departing closures, that
    no longer meet. For each, withhold one earlier birth inside a departing closure whose six no later birth uses, and
    ask whether the meeting comes back. Joint control = a loss with necessary births in two different closures."""
    inside_any = set().union(*closures.values())
    outside = [n for n in P0rest if n in w.where and n not in inside_any]
    losses = []
    for i in range(len(outside)):
        for j in range(i + 1, len(outside)):
            a, b = outside[i], outside[j]
            if w.where[a] != w.where[b]:
                losses.append((a, b))
                if len(losses) >= max_pairs:
                    break
        if len(losses) >= max_pairs:
            break
    used = set(n for x, y, U in tape for n in (x, y))
    found = []
    for a, b in losses:
        nec = {}
        for i, (x, y, U) in enumerate(tape[:-1]):
            owners = [o for o, mem in closures.items() if o in (anc.get(x, set()) & anc.get(y, set()))]
            if not owners or any(n in used for n in U):
                continue
            w2 = replay_until(tape, i)
            if w2 is not None and w2.where.get(a) is not None and w2.where.get(a) == w2.where.get(b):
                for o in owners:
                    nec.setdefault(o, []).append(i + 1)
        found.append({"pair": [a, b], "necessary_by_closure": {str(k): v for k, v in nec.items()},
                      "joint": len(nec) >= 2})
    return {"losses_tested": len(losses), "joint_control": any(f["joint"] for f in found), "tests": found}


def summarize(runs):
    out = {}
    for draw in ("first", "pairs"):
        rs = [r for r in runs if r["draw"] == draw]
        if not rs:
            continue
        rows = []
        lo = 0
        for hi in WINDOWS:
            ev = [e for r in rs for e in r["events"] if lo < e["t"] <= hi]
            with_inside = [e for e in ev if e["inside"] >= 1]
            exposure = len(rs) * (hi - lo)
            rate = 1000.0 * len(with_inside) / exposure
            se = 1000.0 * (len(with_inside) ** 0.5) / exposure
            rows.append({"window": [lo, hi], "histories": len(rs), "narrowings": len(ev),
                         "with_an_inside_birth": len(with_inside), "per_1000_births": round(rate, 3),
                         "binomial_se": round(se, 3),
                         "joint_departures": sum(1 for r in rs for j in r["joint_departures"] if lo < j["t"] <= hi),
                         "joint_control_events": sum(1 for r in rs for j in r["joint_departures"] if lo < j["t"] <= hi and j.get("joint_control")),
                         "inside_births_hist": dict(Counter(min(e["inside"], 5) for e in with_inside)),
                         "divided_part_median": sorted(e["divided_part"] for e in with_inside)[len(with_inside) // 2] if with_inside else None})
            lo = hi
        out[draw] = rows
    return out


if __name__ == "__main__":
    draw, s0, s1, births = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    runs = []
    t0 = time.time()
    for s in range(s0, s1):
        runs.append(run(s, draw, births))
        print(json.dumps({"seed": s, "events": len(runs[-1]["events"]), "joint": len(runs[-1]["joint_departures"]),
                          "seconds": round(time.time() - t0)}), flush=True)
    json.dump({"runs": runs, "summary": summarize(runs)}, open(f"../results/census_{draw}_{s0}_{s1}_{births}.json", "w"))
    print(json.dumps(summarize(runs)))
