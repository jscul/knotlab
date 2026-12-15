"""Second-engine check of the largest needed histories (law3.py): regrow the free history (needed.py's own draw), then
on law3 replay with only the reported kept set of inside births and confirm the closure is narrow at that birth, and that
every kept set one smaller (closed under issuers) fails."""
import json, random, sys
import needed
from engine import World
from law3 import TooBig


def regrow(seed, upto):
    rng = random.Random(seed); tr = needed.Tracker(); nxt = 9
    for t in range(upto + 1):
        parts = list(tr.w.parts.values())
        elig = [n for p in parts if len(p.names) >= 2 for n in p.names]
        x = elig[rng.randrange(len(elig))]
        nm = tr.w.parts[tr.w.where[x]].names; y = x
        while y == x:
            y = nm[rng.randrange(len(nm))]
        U = tuple(range(nxt, nxt + 6)); nxt += 6
        tr.pay(x, y, U)
    return tr


def narrow_on(cls, tr, o, t, keep):
    drop = set(i for i in tr.inside[o] if i <= t and i not in keep)
    w = cls(); dead = set()
    for i, (x, y, U) in enumerate(tr.tape[:t + 1]):
        if i in drop or x in dead or y in dead:
            dead |= set(U); continue
        if w.where.get(x) is None or w.where.get(x) != w.where.get(y):
            return None
        w.pay(x, y, U)
    root = tr.tape[o - 1][2]
    live = set(n for n in root if n in w.where)
    for i in keep:
        live |= set(n for n in tr.tape[i][2] if n in w.where)
    return bool(live) and all(set(w.parts[w.where[n]].names) <= live for n in live)


cases = json.loads(sys.argv[1])
out = []
for seed, T, o in cases:
    t = T - 1
    tr = regrow(seed, t)
    res = needed.needed_for(tr, o, t)
    keep = set(i - 1 for i in res["kept"])
    row = {"seed": seed, "t": T, "closure": o, "needed_ref": res["needed"], "kept": res["kept"]}
    try:
        row["law3_kept_set_narrow"] = narrow_on(World, tr, o, t, keep)
        smaller = []
        for i in keep:
            K2 = keep - {i}
            if all(needed.issuers_within(tr, o, j) <= K2 for j in K2) and (t not in tr.inside[o] or t in K2):
                smaller.append(bool(narrow_on(World, tr, o, t, K2)))
        row["law3_any_one_smaller_works"] = any(smaller); row["one_smaller_tested"] = len(smaller)
    except TooBig:
        row["law3"] = "censored by the block limit"
    out.append(row); print(json.dumps(row), flush=True)
json.dump(out, open("../results/needed_top_check.json", "w"), indent=1)
