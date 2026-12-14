"""Brute-force checks of three statements on random histories (see ../proof/joins.md).

L1 (product form): for a closed set S in a part, the part's missing words are I(s), O(o) and one
   parity condition between them: H = {(s, o): s in I, o in O, p(s) + p(o) = c}.
L2 (joins add only a parity): after a birth paying one name from each of two disjoint closed
   sets S1, S2 (closed until then), the part's missing words are a parity-coupled product of the
   words on what is left of S1 and the words on everything else, and likewise for S2. (The
   four-way split S1 rest, S2 rest, new six, rest is also recorded; it can fail when S2 was already
   jointly bound with outside names before the join, which the join does not create.)
L3 (sealing): a birth paying two names of a closed set S never divides the names outside S
   among different parts unless afterwards no part holds both names of S and names outside S.
Expansions are over compressed variables (an untouched six is one parity bit), exact for law3.
"""
import json, random, sys
from collections import Counter
from second import Sim
from law3 import par, var_names, TooBig


def expand(part, limit=16):
    vars_ = [v for b in part.blocks for v in b.vars]
    if len(vars_) > limit:
        return None, None
    words = []
    def rec(bi, acc, p, off):
        if bi == len(part.blocks):
            if p == part.parity:
                words.append(acc)
            return
        b = part.blocks[bi]
        for w in b.words:
            rec(bi + 1, acc | (w << off), p ^ par(w), off + len(b.vars))
    rec(0, 0, 0, 0)
    return vars_, words


def groups_mask(vars_, groups):
    """groups: list of name sets; returns a bit mask per group over the compressed variables."""
    masks = []
    for g in groups:
        masks.append(sum(1 << i for i, v in enumerate(vars_) if var_names(v)[0] in g))
    return masks


def is_parity_product(words, masks):
    """Is the word set exactly the product of its projections on the masks, restricted to its parity?"""
    ws = set(words)
    if not ws:
        return True
    c = par(next(iter(ws)))
    projs = [{w & m for w in ws} for m in masks]
    # count words of the product with total parity c
    cnt = {0: 1, 1: 0}
    for pr in projs:
        e = sum(1 for x in pr if not par(x)); o = len(pr) - e
        cnt = {0: cnt[0] * e + cnt[1] * o, 1: cnt[0] * o + cnt[1] * e}
    return cnt[c] == len(ws)


def run(weighting, seed, n, every):
    sim = Sim(random.Random(seed), weighting)
    stats = Counter()
    fails = []
    for k in range(1, n + 1):
        x, y = sim.draw()
        ax, ay = sim.anc[x], sim.anc[y]
        closed = lambda o: o not in sim.crossed and o != 0
        # L2 setup: x and y in two disjoint closed sets (largest closures not containing the other)
        join = None
        cx = [o for o in ax - ay if closed(o)]
        cy = [o for o in ay - ax if closed(o)]
        if cx and cy:
            ox = min(cx, key=lambda o: sum(1 for a in sim.anc.values() if o in a))
            oy = min(cy, key=lambda o: sum(1 for a in sim.anc.values() if o in a))
            join = (ox, oy)
        inside = [o for o in ax & ay if closed(o)]
        S_in = None
        if inside:
            o = inside[0]
            S_in = {m for m, a in sim.anc.items() if o in a}
            pid = sim.w.where[x]
            outside_before = [m for m in sim.w.parts[pid].names if m not in S_in]
        try:
            sim.step(x, y)
        except TooBig:
            stats["stopped"] += 1
            break
        if join:
            S1 = {m for m, a in sim.anc.items() if join[0] in a and join[1] not in a}
            S2 = {m for m, a in sim.anc.items() if join[1] in a and join[0] not in a}
            U = set(range(sim.nxt - 6, sim.nxt))
            pid = sim.w.where[min(U)]
            part = sim.w.parts[pid]
            rest = set(part.names) - S1 - S2 - U
            vars_, words = expand(part)
            if vars_ is not None:
                names = set(part.names)
                ok = True
                for Si in (S1 & names, S2 & names):
                    if Si and names - Si:
                        ok = ok and is_parity_product(words, groups_mask(vars_, [Si, names - Si]))
                stats["L2 " + ("ok" if ok else "FAIL")] += 1
                if not ok and len(fails) < 10:
                    fails.append({"lemma": "L2", "birth": k, "pair": [x, y]})
                gs = [g for g in (S1 & names, S2 & names, U, rest) if g]
                stats["four-way " + ("product" if is_parity_product(words, groups_mask(vars_, gs)) else "not a product")] += 1
        if S_in is not None and outside_before:
            pids = {sim.w.where[m] for m in outside_before}
            divided = len(pids) > 1
            sealed = all(not (set(sim.w.parts[p].names) & S_in) or set(sim.w.parts[p].names) <= S_in
                         for p in sim.w.parts if set(sim.w.parts[p].names) & set(outside_before) or set(sim.w.parts[p].names) & S_in)
            if divided:
                stats["L3 divided, " + ("sealed" if sealed else "NOT sealed")] += 1
                if not sealed and len(fails) < 10:
                    fails.append({"lemma": "L3", "birth": k, "pair": [x, y]})
            else:
                stats["L3 outside kept together"] += 1
        if k % every == 0:
            for o, S in sim.closed_sets().items():
                for pid in {sim.w.where[m] for m in S}:
                    part = sim.w.parts[pid]
                    if set(part.names) <= S:
                        continue
                    vars_, words = expand(part)
                    if vars_ is None:
                        continue
                    ok = is_parity_product(words, groups_mask(vars_, [S & set(part.names), set(part.names) - S]))
                    stats["L1 " + ("ok" if ok else "FAIL")] += 1
                    if not ok and len(fails) < 10:
                        fails.append({"lemma": "L1", "birth": k, "six": o})
    return {"weighting": weighting, "seed": seed, "births": sim.k, "stats": dict(stats), "fails": fails}


if __name__ == "__main__":
    weighting, seed, n, every = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    out = run(weighting, seed, n, every)
    json.dump(out, open(f"../results/lemmas_{weighting}_{seed}_{n}.json", "w"))
    print(json.dumps(out))
