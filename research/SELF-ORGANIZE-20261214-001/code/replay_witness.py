"""Replay the referee's and the advisor's witnesses (referee-R1/report.md; advisor, 2026-12-14) on law3.py and
on the KEPT-CHANGES referee engine. Each payment issues the next six names, starting at 9."""
import json
from engine import World
from twobytwo_ref import RefWorld


def run(cls, tape):
    w = cls(); n = 9
    for x, y in tape:
        w.pay(x, y, tuple(range(n, n + 6))); n += 6
    return w


def meet(w, a, b):
    return a in w.where and b in w.where and w.where[a] == w.where[b]


def sizes(w):
    return sorted(len(p.names) for p in w.parts.values())


out = {}
base = [(1, 2), (3, 4), (5, 6), (7, 8), (15, 21), (9, 10), (11, 12), (13, 14), (39, 45)]
for cls in (World, RefWorld):
    r = {}
    for last in [(40, 51), (40, 41)]:
        w = run(cls, base + [last])
        r[str(last)] = {"16 and 27 meet": meet(w, 16, 27), "part sizes": sizes(w)}
    out["referee inside payment, " + cls.__name__] = r
adv = [(1, 2), (3, 9), (4, 10), (5, 6), (27, 28), (29, 33), (30, 34)]
for cls in (World, RefWorld):
    r = {}
    for last in [(31, 35), (31, 32)]:
        w = run(cls, adv + [last])
        r[str(last)] = {"7 and 11 meet": meet(w, 7, 11), "part sizes": sizes(w)}
    out["advisor inside payment, " + cls.__name__] = r
# referee's four histories: S1 grown (9,10) then (11,12) [A] or (11,21) [B]; S2 (15,16) then (17,18) [A] or (17,33) [B]
common = [(13, 19), (14, 20), (5, 6), (7, 8), (57, 63), (51, 52), (53, 54), (55, 75), (56, 81), (45, 46), (47, 48), (49, 99)]
for cls in (World, RefWorld):
    r = {}
    for k in ["AA", "AB", "BA", "BB"]:
        tape = [(1, 2), (3, 4), (9, 10), (11, 12) if k[0] == "A" else (11, 21),
                (15, 16), (17, 18) if k[1] == "A" else (17, 33)] + common
        w = run(cls, tape)
        r[k] = {"(50,105) legal": meet(w, 50, 105), "live names": len(w.where)}
    out["referee four histories, " + cls.__name__] = r
json.dump(out, open("../results/replay_witness.json", "w"), indent=1)
print(json.dumps(out, indent=1))
