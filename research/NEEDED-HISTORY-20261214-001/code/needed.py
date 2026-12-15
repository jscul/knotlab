"""The history a narrowing needs (NEEDED-HISTORY-20261214-001; the advisor's direction of 2026-12-14).

Free histories under uniform eligible first name then uniform legal partner. A closure is a six with every name born
from births whose two inputs both lie in it (its inside births). It narrows when all its unpaid names lie in parts
holding nothing else; narrowing is checked after every birth for every closure that lost a member at that birth or has a
name in a part the birth produced (the referee's corrected rule: no division is needed).

At each first narrowing of a closure with at least one inside birth, the *needed history* is the least set K of its
inside births up to that birth, closed under issuers (every kept inside birth's inputs issued inside the closure come
from kept births) and holding the narrowing birth when that birth is inside, such that replaying the history with the
other inside births withheld, together with every later birth that uses a name they issued, still leaves the closure
narrow at that birth. Searched by increasing size over such sets, at most MAX_TRIES replays per event (a censored event
is recorded with the size reached). The largest needed history per window is the advisor's measure; the stop is "at
most 8 in every window".
"""
import json, os, random, sys, time
from collections import Counter, defaultdict
from ref_engine import RefWorld

MAX_TRIES = int(os.environ.get("MAX_TRIES", "200"))
WINDOWS = [200, 400, 800, 1600]


class Tracker:
    def __init__(self):
        self.w = RefWorld()
        self.anc = {n: frozenset({0}) for n in range(1, 9)}
        self.members = defaultdict(set); self.members[0] = set(range(1, 9))
        self.inside = defaultdict(list); self.outward = Counter()
        self.narrow = set(); self.tape = []
        self.issued_by = {}  # name -> birth index

    def is_narrow(self, o):
        mem = self.members[o]
        return bool(mem) and all(set(self.w.parts[self.w.where[n]].names) <= mem for n in mem)

    def pay(self, x, y, U):
        t = len(self.tape); o_new = t + 1
        both = self.anc[x] & self.anc[y]
        for o in both:
            self.inside[o].append(t)
        for o in self.anc[x] ^ self.anc[y]:
            self.outward[o] += 1
        losers = set(self.anc[x]) | set(self.anc[y])
        for n in U:
            self.anc[n] = both | {o_new}; self.issued_by[n] = t
        for o in both | {o_new}:
            self.members[o] |= set(U)
        for n in (x, y):
            for o in self.anc[n]:
                self.members[o].discard(n)
        P0 = set(self.w.parts[self.w.where[x]].names)
        self.w.pay(x, y, U); self.tape.append((x, y, U))
        after = {self.w.where[n] for n in (P0 - {x, y}) | set(U) if n in self.w.where}
        touched = set(losers)
        for pid in after:
            for n in self.w.parts[pid].names:
                touched |= self.anc[n]
        new = []
        for o in touched:
            if o == 0 or o in self.narrow or not self.members[o]:
                continue
            if self.is_narrow(o):
                self.narrow.add(o); new.append(o)
        return new


def issuers_within(tr, o, i):
    """Inside births of closure o that issued an input of birth i."""
    x, y, _ = tr.tape[i]
    out = set()
    for n in (x, y):
        j = tr.issued_by.get(n)
        if j is not None and j in tr.inside[o]:
            out.add(j)
    return out


def still_narrow(tr, o, t, keep, members_at_root):
    """Replay births up to t with o's inside births outside `keep` withheld (and their users); is o narrow at t?"""
    drop = set(i for i in tr.inside[o] if i <= t and i not in keep)
    w = RefWorld(); dead = set(); mem = set(members_at_root)
    for i, (x, y, U) in enumerate(tr.tape[:t + 1]):
        if i in drop or x in dead or y in dead:
            dead |= set(U); continue
        if w.where.get(x) is None or w.where.get(x) != w.where.get(y):
            return None
        w.pay(x, y, U)
    # the closure's unpaid names in the replay: names issued by o's root or by kept inside births, unpaid
    live = [n for n in mem if n in w.where]
    for i in keep:
        live += [n for n in tr.tape[i][2] if n in w.where]
    live = set(live)
    return bool(live) and all(set(w.parts[w.where[n]].names) <= live for n in live)


def needed_for(tr, o, t):
    ins = [i for i in tr.inside[o] if i <= t]
    root_six = tr.tape[o - 1][2] if o >= 1 else ()
    must = set()
    if t in ins:
        stack = [t]
        while stack:
            i = stack.pop()
            if i in must:
                continue
            must.add(i); stack += list(issuers_within(tr, o, i))
    frontier = [frozenset(must)]; seen = set(frontier); tries = 0
    size = len(must)
    while frontier:
        for K in sorted(frontier, key=len):
            tries += 1
            r = still_narrow(tr, o, t, K, root_six)
            if r:
                return {"needed": len(K), "inside": len(ins), "tries": tries, "kept": sorted(i + 1 for i in K)}
            if tries >= MAX_TRIES:
                return {"needed": None, "censored_at_size": len(K), "inside": len(ins), "tries": tries}
        nxt = set()
        for K in frontier:
            for i in ins:
                if i not in K and issuers_within(tr, o, i) <= K:
                    K2 = frozenset(K | {i})
                    if K2 not in seen:
                        seen.add(K2); nxt.add(K2)
        frontier = list(nxt)
    return {"needed": None, "never": True, "inside": len(ins), "tries": tries}


def run(seed, births):
    rng = random.Random(seed); tr = Tracker(); nxt = 9; events = []
    for t in range(births):
        parts = list(tr.w.parts.values())
        elig = [n for p in parts if len(p.names) >= 2 for n in p.names]
        x = elig[rng.randrange(len(elig))]
        nm = tr.w.parts[tr.w.where[x]].names; y = x
        while y == x:
            y = nm[rng.randrange(len(nm))]
        U = tuple(range(nxt, nxt + 6)); nxt += 6
        for o in tr.pay(x, y, U):
            ins = [i for i in tr.inside[o] if i <= t]
            if not ins:
                continue
            spent = (len(ins) == 1 and tr.outward[o] == 6 and len(tr.members[o]) == 4)
            ev = {"seed": seed, "t": t + 1, "closure": o, "inside": len(ins), "outward": tr.outward[o],
                  "unpaid": len(tr.members[o]), "spent_parent": spent}
            if not spent:
                ev.update(needed_for(tr, o, t))
            events.append(ev)
    return events


def run_tape(tape, label):
    tr = Tracker(); events = []
    for t, (x, y, U) in enumerate(tape):
        for o in tr.pay(x, y, U):
            ins = [i for i in tr.inside[o] if i <= t]
            if not ins:
                continue
            spent = (len(ins) == 1 and tr.outward[o] == 6 and len(tr.members[o]) == 4)
            ev = {"label": label, "t": t + 1, "closure": o, "inside": len(ins), "outward": tr.outward[o],
                  "unpaid": len(tr.members[o]), "spent_parent": spent}
            if not spent:
                ev.update(needed_for(tr, o, t))
            events.append(ev)
    return events


if __name__ == "__main__" and sys.argv[1] == "control":
    os.environ.setdefault("LOSSES", "3"); os.environ.setdefault("WINDOW", "40")
    from event_check import regrow
    out = {}
    for seed, upto in ((80, 838), (81, 1299)):
        h = regrow(seed, "first", upto)
        ev = run_tape(h.tape, "census seed %d" % seed)
        out[seed] = ev
        for e in ev:
            if e["closure"] in (148, 188, 189) or e.get("needed", 0) and e["needed"] >= 5:
                print(json.dumps(e))
    json.dump(out, open("../results/needed_control.json", "w"), indent=1)
    sys.exit()

if __name__ == "__main__":
    s0, s1, births = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    allev = []; t0 = time.time()
    for s in range(s0, s1):
        ev = run(s, births)
        allev += ev
        nn = [e["needed"] for e in ev if e.get("needed") is not None]
        print(json.dumps({"seed": s, "events": len(ev), "max_needed": max(nn, default=None),
                          "censored": sum(1 for e in ev if "censored_at_size" in e), "seconds": round(time.time() - t0)}), flush=True)
    json.dump(allev, open(f"../results/needed_{s0}_{s1}_{births}.json", "w"))
