"""Withholding with users: is what a birth separated kept on the replay, or healed?

follow(tape, hi) withholds tape[hi] and every later birth that uses a name issued by a
withheld birth, replays the rest of its family on its own names and in its order, and
tracks the direct kept set (pairs of common names with different labels that lie in one
part on the replay), the whole kept set at the horizons, and the transfers (later kept
losses whose division the replay does not make). Definitions: ../instrument.md.
"""

from engine import World
from law3 import TooBig


def _pairs_diff(counter):
    s = sum(counter.values())
    return (s * s - sum(c * c for c in counter.values())) // 2


def follow(tape, hi, horizons=(60, 120, 240), limit=None, trace=False):
    h = tape[hi]
    act = World([h["part"]])
    _, res, _ = act.pay(h["x"], h["y"], h["U"])
    rep = World([h["part"]])
    withheld = set(h["U"])
    label = {}
    for i, q in enumerate(res):
        for n in q.names:
            if n not in withheld:
                label[n] = i
    # replay part -> {label: count of common names}
    cnt = {}
    for n, lab in label.items():
        pid = rep.where[n]
        cnt.setdefault(pid, {}).setdefault(lab, 0)
        cnt[pid][lab] += 1
    kdir = sum(_pairs_diff(c) for c in cnt.values())
    out = {"k": h["k"], "size": h["size"], "labels": len(res), "kdir0": kdir,
           "at": {}, "emptied": None, "how": None, "transfers": {}, "fam": 0,
           "withheld_births": 1, "trace": [], "undetermined_from": None}
    if kdir == 0:
        out["emptied"], out["how"] = 0, "never"
    fam = 0
    first_act = {}
    sides = set(label.values())
    out["sides"] = len(sides)
    last = limit if limit is not None else max(horizons)

    def remove(n):
        nonlocal kdir
        lab = label.pop(n)
        pid = rep.where[n]
        c = cnt[pid]
        kdir -= _pairs_diff(c)
        c[lab] -= 1
        if not c[lab]:
            del c[lab]
        kdir += _pairs_diff(c)

    for gi in range(hi + 1, len(tape)):
        g = tape[gi]
        if g["x"] not in act.where:
            continue
        fam += 1
        side = next((label[n] for n in act.parts[act.where[g["x"]]].names if n in label), None)
        if side is not None and side not in first_act:
            first_act[side] = fam
        act.pay(g["x"], g["y"], g["U"])
        step_withheld = g["x"] in withheld or g["y"] in withheld
        if step_withheld:
            out["withheld_births"] += 1
            withheld.update(g["U"])
            for z in (g["x"], g["y"]):
                if z in label:
                    remove(z)           # a common name used by a withheld birth
        else:
            x, y = g["x"], g["y"]
            assert label[x] == label[y], "a kept birth across labels"
            assert rep.where[x] == rep.where[y], "replay made a kept birth illegal"
            lab = label[x]
            old = rep.where[x]
            remove(x)
            remove(y)
            kdir -= _pairs_diff(cnt.get(old, {}))
            cnt.pop(old, None)
            try:
                _, rres, _ = rep.pay(x, y, g["U"])
            except TooBig:
                out["undetermined_from"] = g["k"]
                break
            for n in g["U"]:
                label[n] = lab
            for q in rres:
                c = {}
                for n in q.names:
                    if n in label:
                        c[label[n]] = c.get(label[n], 0) + 1
                if c:
                    pid = rep.where[q.names[0]]
                    cnt[pid] = c
                    kdir += _pairs_diff(c)
            if g["lost"]:
                # pairs g separates in fact that stay in one replay part
                per = {}
                for gidx, gr in enumerate(g["groups"]):
                    for n in gr:
                        if n in label:
                            per.setdefault(rep.where[n], {}).setdefault(gidx, 0)
                            per[rep.where[n]][gidx] += 1
                r = sum(_pairs_diff(c) for c in per.values())
                if r:
                    out["transfers"][gi] = r
        if kdir == 0 and out["emptied"] is None:
            out["emptied"] = fam
            # emptied by a kept birth: the replay divided the labels itself (healed);
            # by a withheld birth: it consumed the last common name holding the pair (used up)
            out["how"] = "used up" if step_withheld else "healed"
        if trace:
            out["trace"].append((g["k"], kdir, len(label)))
        if fam in horizons:
            # whole kept set: apart in fact, together on the replay
            byrep = {}
            for n in label:
                byrep.setdefault(rep.where[n], {}).setdefault(act.where[n], 0)
                byrep[rep.where[n]][act.where[n]] += 1
            K = sum(_pairs_diff(c) for c in byrep.values())
            home = {}
            for n in label:
                assert home.setdefault(act.where[n], rep.where[n]) == rep.where[n], "replay finer than fact"
            out["at"][fam] = {"kdir": kdir, "K": K, "common": len(label),
                              "all_sides_acted": all(sd in first_act for sd in sides)}
        if fam >= last:
            break
    out["fam"] = fam
    return out
