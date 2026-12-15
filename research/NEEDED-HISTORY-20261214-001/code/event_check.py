"""Replay the two-keeper losses of the keeper census on the second engine (law3.py), from the recorded seeds.
For each event: regrow the free history (same seed and draw, the census's own draw code), take the tape up to the loss,
and on both engines check that the pair does not meet after the full tape and meets when each keeper's inside growth
(with the births using names it issued) is withheld."""
import json, os, random, sys
import keeper
from engine import World
from law3 import TooBig


def regrow(seed, draw, upto):
    rng = random.Random(seed); h = keeper.History(); nxt = 9
    for t in range(upto + 1):
        parts = list(h.w.parts.values())
        if draw == "first":
            elig = [n for p in parts if len(p.names) >= 2 for n in p.names]
            x = elig[rng.randrange(len(elig))]
            nm = h.w.parts[h.w.where[x]].names; y = x
            while y == x:
                y = nm[rng.randrange(len(nm))]
        else:
            sizes = [len(p.names) * (len(p.names) - 1) // 2 for p in parts]
            r = rng.randrange(sum(sizes))
            for p, s in zip(parts, sizes):
                if r < s:
                    i = rng.randrange(len(p.names)); j = rng.randrange(len(p.names) - 1); j += j >= i
                    x, y = p.names[i], p.names[j]; break
                r -= s
        U = tuple(range(nxt, nxt + 6)); nxt += 6
        P0, after, departing = h.pay(x, y, U)
        if len(after) > 1:
            keeper.examine(h, t, P0, after, departing, rng)  # keep the rng stream identical to the census
    return h


def replay(world_cls, tape, drop):
    w = world_cls(); dead = set()
    for i, (x, y, U) in enumerate(tape):
        if i in drop or x in dead or y in dead:
            dead |= set(U); continue
        if w.where.get(x) is None or w.where.get(x) != w.where.get(y):
            return None
        w.pay(x, y, U)
    return w


def meets(w, a, b):
    return w is not None and w.where.get(a) is not None and w.where.get(a) == w.where.get(b)


if __name__ == "__main__":
    out = []
    for draw in ("first", "pairs"):
        recs = []
        for f in (f"../results/keeper_{draw}_1_51_1600_L3_W40.json", f"../results/keeper_{draw}_51_101_1600_L3_W40.json"):
            recs += [r for r in json.load(open(f)) if r["k"] >= 2]
        seen = set()
        for r in recs:
            key = (r["seed"], r["t"])
            if key in seen:
                continue
            seen.add(key)
            t = r["t"] - 1
            h = regrow(r["seed"], draw, t)
            tape = h.tape[:t + 1]
            a, b = r["pair"]
            row = {"draw": draw, "seed": r["seed"], "t": r["t"], "pair": [a, b]}
            for name, cls in (("ref", keeper.RefWorld), ("law3", World)):
                try:
                    full = replay(cls, tape, set())
                    res = {"full_meets": meets(full, a, b)}
                    for kp in r["keepers"]:
                        if kp["outcome"] != "keeper":
                            continue
                        o = kp["closure"]
                        drop = set(i for i in h.inside[o] if i <= t)
                        res["without %d" % o] = meets(replay(cls, tape, drop), a, b)
                except TooBig:
                    res = {"censored": True}
                row[name] = res
            out.append(row)
            print(json.dumps(row), flush=True)
    json.dump(out, open("../results/keeper_events_check.json", "w"), indent=1)
