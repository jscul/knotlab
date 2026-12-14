"""Does a part ever read a closed set of names through more than one parity bit?

Closure of a six U (issued by one birth): U's names and every name issued by a birth whose two
inputs both lie in the closure. The closure is closed while no birth has paid one of its names
with a name outside it. For a closed set S inside a part, its interface classes are the distinct
nonempty fibers {o : (s, o) missing} over the words s of S (proof/interface.md bounds them by
four). Rank one: at most two classes, S read through one parity bit.

Classes are computed from law3's blocks: blocks wholly inside S or wholly outside are coupled to
the rest only by the total parity; a block holding variables of both sides is read explicitly.
"""
import json, random, sys
from collections import Counter
from engine import World
from law3 import origin, par, var_names, is_group, TooBig


def classes(part, S):
    """Number of distinct nonempty fibers of the part's missing words over S's words, by blocks."""
    inside_par = set([0])  # achievable parities of S-words from blocks wholly inside S
    outside_par = set([0])
    strad = []
    for b in part.blocks:
        inS = [i for i, v in enumerate(b.vars) if var_names(v)[0] in S]
        if len(inS) == len(b.vars):
            ps = b.parities()
            inside_par = {(a + p) & 1 for a in inside_par for p in ps}
        elif not inS:
            ps = b.parities()
            outside_par = {(a + p) & 1 for a in outside_par for p in ps}
        else:
            mS = sum(1 << i for i in inS)
            fib = {}
            for w in b.words:
                fib.setdefault(w & mS, set()).add(w & ~mS)
            # per S-part of this block: (frozen fiber, parity of S-part, parity set of the fiber)
            strad.append([(frozenset(f), par(s), frozenset(par(o) for o in f)) for s, f in fib.items()])
    keys = set()
    # combine straddling blocks (few, usually one)
    combos = [((), 0, frozenset([0]))]
    for opts in strad:
        new = []
        for (fs, ps, pset) in combos:
            for (f, p, fp) in opts:
                new.append((fs + (f,), ps ^ p, frozenset((a + c) & 1 for a in pset for c in fp)))
        combos = new
    for (fs, ps, pset) in combos:
        for pi in inside_par:
            tot = ps ^ pi  # parity of the S-word
            need = (part.parity - tot) & 1  # parity the outside must take
            reach = {(a + c) & 1 for a in pset for c in outside_par}
            if need in reach:
                keys.add((fs, tot))
    return len(keys)


def classes_brute(part, S):
    """Explicit expansion over compressed variables (small parts only)."""
    vars_ = [v for b in part.blocks for v in b.vars]
    n = len(vars_)
    if n > 16:
        return None
    pos = {}
    k = 0
    for bi, b in enumerate(part.blocks):
        for v in b.vars:
            pos[(bi, v)] = k; k += 1
    words = []
    def rec(bi, acc, p):
        if bi == len(part.blocks):
            if p == part.parity:
                words.append(acc)
            return
        b = part.blocks[bi]
        base = sum(len(part.blocks[j].vars) for j in range(bi))
        for w in b.words:
            rec(bi + 1, acc | (w << base), p ^ par(w))
    rec(0, 0, 0)
    smask = sum(1 << i for i, v in enumerate(vars_) if var_names(v)[0] in S)
    fib = {}
    for w in words:
        fib.setdefault(w & smask, set()).add(w & ~smask)
    return len({frozenset(f) for f in fib.values() if f})


class Sim:
    def __init__(self, rng, weighting, p_same=0.5):
        self.w = World(); self.rng = rng; self.weighting = weighting; self.p_same = p_same
        self.nxt = 9
        self.anc = {n: frozenset([0]) for n in range(1, 9)}   # closures (by issuing birth) holding each name
        self.crossed = set()
        self.inside_births = Counter()
        self.k = 0

    def draw(self):
        live = list(self.w.where)
        if self.weighting == "samesix" and self.rng.random() < self.p_same:
            by = {}
            for n in live:
                by.setdefault((origin(n), self.w.where[n]), []).append(n)
            cand = [v for v in by.values() if len(v) >= 2]
            if cand:
                g = cand[self.rng.randrange(len(cand))]
                return tuple(self.rng.sample(g, 2))
        x = live[self.rng.randrange(len(live))]
        part = self.w.parts[self.w.where[x]]
        y = x
        while y == x:
            y = part.names[self.rng.randrange(len(part.names))]
        return x, y

    def step(self, x=None, y=None):
        if x is None:
            x, y = self.draw()
        self.k += 1
        U = tuple(range(self.nxt, self.nxt + 6)); self.nxt += 6
        ax, ay = self.anc.pop(x), self.anc.pop(y)
        both = ax & ay
        self.crossed |= (ax ^ ay)
        for o in both:
            self.inside_births[o] += 1
        new = both | {origin(U[0])}
        for u in U:
            self.anc[u] = new
        self.w.pay(x, y, U)

    def closed_sets(self):
        """Non-trivial closed closures: not crossed, at least one birth inside, live names."""
        members = {}
        for n, a in self.anc.items():
            for o in a:
                if o not in self.crossed and self.inside_births[o] > 0:
                    members.setdefault(o, set()).add(n)
        return members

    def survey(self, brute=False):
        out = []
        for o, S in self.closed_sets().items():
            pids = {self.w.where[n] for n in S}
            for pid in pids:
                part = self.w.parts[pid]
                if len(part.names) == len(S & set(part.names)):
                    continue  # nothing outside S in this part
                c = classes(part, S)
                rec = {"six": o, "inside_births": self.inside_births[o], "S_in_part": len(S & set(part.names)),
                       "part": len(part.names), "classes": c}
                if brute:
                    rec["brute"] = classes_brute(part, S)
                out.append(rec)
        return out


def main():
    if sys.argv[1] == "crossroot":
        seed, samples, steps, q = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
        out = crossroot(seed, samples, steps, q)
        json.dump(out, open(f"../results/crossroot_{seed}_{samples}_{steps}_{q}.json", "w"))
        print(json.dumps({k: v for k, v in out.items() if k != "witnesses"} | {"first_witnesses": out["witnesses"][:3]}))
        return
    weighting, seed, n, every = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    brute = len(sys.argv) > 5 and sys.argv[5] == "brute"
    sim = Sim(random.Random(seed), weighting)
    hist = Counter(); witnesses = []; checks = Counter(); stopped = None
    for k in range(1, n + 1):
        try:
            sim.step()
        except TooBig:
            stopped = k; break
        if k % every == 0:
            for rec in sim.survey(brute):
                hist[rec["classes"]] += 1
                if brute and rec.get("brute") is not None:
                    checks["agree" if rec["brute"] == rec["classes"] else "disagree"] += 1
                if rec["classes"] >= 3:
                    witnesses.append({"birth": k, **rec})
    out = {"weighting": weighting, "seed": seed, "births": sim.k, "stopped_at": stopped,
           "class_hist": dict(hist), "witnesses": witnesses[:50], "n_witness_records": len(witnesses),
           "brute_checks": dict(checks)}
    json.dump(out, open(f"../results/second_{weighting}_{seed}_{n}.json", "w"))
    print(json.dumps({k: v for k, v in out.items() if k != "witnesses"} | {"first_witnesses": witnesses[:3]}))


def crossroot(seed, samples, steps, q_inside):
    """Targeted family: the closed set's root birth is a cross between two different sixes
    (the only case the rank-one theorem leaves open). From the seed pay (1, 2), then cross 3
    (seed six) with 9 (the first six): S is the closure of the six this issues. Then each birth
    pays, with chance q_inside, a uniform pair of S's names in one part, otherwise a uniform pair
    of names outside S in one part (S stays closed)."""
    rng = random.Random(seed)
    hist = Counter(); witnesses = []; censored = 0
    for t in range(samples):
        sim = Sim(rng, "plain")
        sim.step(1, 2); sim.step(3, 9)
        root = origin(sim.nxt - 6)
        try:
            for _ in range(steps):
                S = {n for n, a in sim.anc.items() if root in a}
                inside = rng.random() < q_inside
                pool = [n for n in sim.w.where if (n in S) == inside]
                by = {}
                for n in pool:
                    by.setdefault(sim.w.where[n], []).append(n)
                cand = [v for v in by.values() if len(v) >= 2]
                if not cand:
                    continue
                g = cand[rng.randrange(len(cand))]
                x, y = rng.sample(g, 2)
                sim.step(x, y)
                assert root not in sim.crossed
                S = {n for n, a in sim.anc.items() if root in a}
                for pid in {sim.w.where[n] for n in S}:
                    part = sim.w.parts[pid]
                    if set(part.names) <= S:
                        continue
                    c = classes(part, S)
                    hist[c] += 1
                    if c >= 3 and len(witnesses) < 20:
                        b = classes_brute(part, S)
                        witnesses.append({"sample": t, "birth": sim.k, "classes": c, "brute": b,
                                          "rows": None})
        except TooBig:
            censored += 1
    return {"mode": "crossroot", "seed": seed, "samples": samples, "steps": steps, "q_inside": q_inside,
            "class_hist": dict(hist), "witnesses": witnesses, "censored_samples": censored}


if __name__ == "__main__":
    main()
