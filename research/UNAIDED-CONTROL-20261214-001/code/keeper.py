"""The keeper count (the advisor's next step; UNAIDED-CONTROL-20261214-001).

A closure (origin o) is a six with every name born from births whose two inputs both lie in it; its inside growth is
those births. It is narrow when all its unpaid names lie in parts holding nothing else; its status is tracked after
every birth that divides a part, for every closure with a name there (the census's blind cases fixed).

At a birth that divides a part, a *loss* is a pair of surviving names of the old part that no longer meet, not both in
one closure that narrows at this birth. Up to L losses are sampled uniformly (seeded). The candidate keepers of a loss
are the closures with an inside birth that narrowed in the last W births (this one included), keeping only the minimal
ones (a candidate containing another candidate is dropped). A candidate is a *keeper* if replaying the history up to
this birth with its whole inside growth withheld, together with every later birth that uses a name that growth issued,
makes the pair meet again. k is the number of keepers. A loss with k >= 2 has keepers in two closures neither of which
contains the other: joint control arising in that history.

Positive control: on THREE-INPUTS' two- and three-contribution all-B tapes the probe's loss must come out with k >= 2.
"""
import json, os, random, sys, time
from collections import Counter, defaultdict
from ref_engine import RefWorld

L_LOSSES = int(os.environ.get("LOSSES", "6"))
W_WINDOW = int(os.environ.get("WINDOW", "40"))


class History:
    def __init__(self):
        self.w = RefWorld()
        self.anc = {n: frozenset({0}) for n in range(1, 9)}
        self.members = defaultdict(set); self.members[0] = set(range(1, 9))
        self.parent = {0: None}
        self.inside = defaultdict(list)
        self.narrow_at = {}
        self.tape = []
        self.issuer = {}  # name -> birth index that issued it

    def contains(self, o, p):
        """Does closure o contain closure p (p nested in o)?"""
        while p is not None:
            if p == o:
                return True
            p = self.parent[p]
        return False

    def is_narrow(self, o):
        mem = self.members[o]
        if not mem:
            return False
        return all(set(self.w.parts[self.w.where[n]].names) <= mem for n in mem)

    def pay(self, x, y, U):
        t = len(self.tape)  # this birth's index; its six is origin t + 1
        o_new = t + 1
        both = self.anc[x] & self.anc[y]
        for o in both:
            self.inside[o].append(t)
        self.parent[o_new] = max(both)
        P0 = set(self.w.parts[self.w.where[x]].names)
        for n in U:
            self.anc[n] = both | {o_new}; self.issuer[n] = t
        for o in both | {o_new}:
            self.members[o] |= set(U)
        for n in (x, y):
            for o in self.anc[n]:
                self.members[o].discard(n)
        self.w.pay(x, y, U); self.tape.append((x, y, U))
        after = {self.w.where[n] for n in (P0 - {x, y}) | set(U) if n in self.w.where}
        departing = []
        if len(after) > 1:
            touched = set().union(*(self.anc[n] for pid in after for n in self.w.parts[pid].names))
            for o in touched:
                if o == 0 or o in self.narrow_at or not self.members[o]:
                    continue
                if self.is_narrow(o):
                    self.narrow_at[o] = t; departing.append(o)
        return P0, after, departing


def replay_without(tape, upto, drop_births):
    """Replay births 0..upto, skipping drop_births and every birth using a name they (or other skipped births) issued.
    Returns the world, or None if a kept birth becomes illegal; also the number of extra births dropped."""
    w = RefWorld(); dead = set(); extra = 0
    for i, (x, y, U) in enumerate(tape[:upto + 1]):
        if i in drop_births or x in dead or y in dead:
            dead |= set(U)
            if i not in drop_births:
                extra += 1
            continue
        if w.where.get(x) is None or w.where.get(x) != w.where.get(y):
            return None, extra
        w.pay(x, y, U)
    return w, extra


def keepers_of(h, t, a, b, rng):
    cands = [o for o, tn in h.narrow_at.items() if t - W_WINDOW <= tn <= t and h.inside[o]]
    cands = [o for o in cands if not any(p != o and h.contains(o, p) for p in cands)]
    res = []
    for o in cands:
        drop = set(i for i in h.inside[o] if i <= t)
        w2, extra = replay_without(h.tape, t, drop)
        if w2 is None:
            res.append({"closure": o, "outcome": "replay illegal", "dropped_users": extra}); continue
        meets = w2.where.get(a) is not None and w2.where.get(a) == w2.where.get(b)
        res.append({"closure": o, "outcome": "keeper" if meets else "not a keeper", "dropped_users": extra,
                    "inside_births": len(drop)})
    return res


def examine(h, t, P0, after, departing, rng, forced=None):
    x, y, U = h.tape[t]
    names = [n for n in P0 - {x, y} if n in h.w.where]
    if forced is not None:
        losses = [forced]
    else:
        losses = []
        inside_dep = {o: h.members[o] for o in departing}
        for _ in range(200):
            if len(losses) >= L_LOSSES or len(names) < 2:
                break
            a, b = rng.sample(names, 2)
            if h.w.where[a] == h.w.where[b] or (a, b) in losses:
                continue
            if any(a in m and b in m for m in inside_dep.values()):
                continue
            losses.append((a, b))
    out = []
    for a, b in losses:
        ks = keepers_of(h, t, a, b, rng)
        k = sum(1 for r in ks if r["outcome"] == "keeper")
        out.append({"t": t + 1, "pair": [a, b], "k": k, "candidates": len(ks), "keepers": ks})
    return out


def run_random(seed, draw, births):
    rng = random.Random(seed); h = History(); nxt = 9; records = []
    for t in range(births):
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
            records += examine(h, t, P0, after, departing, rng)
    return records


def control():
    sys.path.insert(0, os.path.dirname(__file__))
    from price import all_b_tape
    w2 = json.load(open("../../THREE-INPUTS-20261214-001/results/witnesses2_ref.json"))["two_inside_one_six"]
    tree = next(r for r in json.load(open("../../THREE-INPUTS-20261214-001/results/tree_ref_B_3_4_5_6_7_8.json")) if r["k"] == 3)
    cases = {"two contributions": ([tuple(p) for p in w2["prelude"]], w2["contrib"], [tuple(p) for p in w2["tape"]], tuple(w2["probe"])),
             "three contributions": ([tuple(p) for p in tree["prelude"]], [(s - 9) // 6 for s in tree["contrib_sixes"]],
                                     [tuple(p) for p in tree["tape"]], tuple(tree["probe"]))}
    out = {}
    for name, (prelude, contrib, tape, probe) in cases.items():
        births, issued = all_b_tape(prelude, contrib, tape)
        h = History(); rec = None
        for t, ((x, y), U) in enumerate(zip(births, issued)):
            P0, after, departing = h.pay(x, y, U)
            a, b = probe
            if a in h.w.where and b in h.w.where and h.w.where[a] != h.w.where[b] and a in P0 and b in P0:
                rec = examine(h, t, P0, after, departing, random.Random(0), forced=probe)
                break
        out[name] = rec
        print(name, json.dumps(rec)[:900])
    return out


if __name__ == "__main__":
    if sys.argv[1] == "control":
        json.dump(control(), open("../results/keeper_control.json", "w"), indent=1)
        sys.exit()
    draw, s0, s1, births = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    allrec = []; t0 = time.time()
    for s in range(s0, s1):
        rec = run_random(s, draw, births)
        for r in rec:
            r["seed"] = s
        allrec += rec
        print(json.dumps({"seed": s, "losses": len(rec), "max_k": max([r["k"] for r in rec], default=0),
                          "seconds": round(time.time() - t0)}), flush=True)
    json.dump(allrec, open(f"../results/keeper_{draw}_{s0}_{s1}_{births}_L{L_LOSSES}_W{W_WINDOW}.json", "w"))
