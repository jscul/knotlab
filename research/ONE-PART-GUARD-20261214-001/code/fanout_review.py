"""Spectator fan-out test (review question 3).

price/size.md: a loss Y leaves n mixed sixes with exactly one odd in one part; the
next service X_n crosses two of the groups and the other n-2 separate as mixed even
sixes. Here: build that part directly (n untouched sixes, parity vector one-hot),
pay X_n, grow the family by uniform name then uniform partner, and count the losses
that directly need X_n (single omission, missing-input rule). A scaffold: the part is
built by hand, not reached from 35.
"""

import json, random, sys
from collections import Counter
from law3 import Block, normalize, six, TooBig
from engine import World, lost_pairs, links_from


def build(n, o0=200):
    vars_ = [six(o0 + i) for i in range(n)]
    words = [1 << i for i in range(n)]
    parts = normalize([Block(vars_, words)], 1)
    return parts, [six(o0 + i) for i in range(n)], o0 + n


def run(n, rng, F):
    parts, groups, onext = build(n)
    w = World(parts)
    G1, G2 = groups[0], groups[1]
    x, y = G1[0], G2[0]
    U = six(onext)
    tape = []
    part, res, gr = w.pay(x, y, U)
    tape.append({"k": 0, "x": x, "y": y, "U": U, "part": part, "groups": gr,
                 "lost": lost_pairs(gr), "size": len(part.names)})
    after = sorted(len(q.names) for q in res)
    o = onext + 1
    live = [m for p in w.parts.values() for m in p.names]
    spect = {m: i for i, g in enumerate(groups[2:], 2) for m in g}
    for k in range(1, F + 1):
        a = live[rng.randrange(len(live))]
        p = w.parts[w.where[a]]
        b = a
        while b == a:
            b = p.names[rng.randrange(len(p.names))]
        V = six(o)
        o += 1
        try:
            part, res, gr = w.pay(a, b, V)
        except TooBig:
            break
        live.remove(a); live.remove(b); live += V
        tape.append({"k": k, "x": a, "y": b, "U": V, "part": part, "groups": gr,
                     "lost": lost_pairs(gr), "size": len(part.names)})
    win = {}
    ch = links_from(tape, 0, win)
    where = []
    for g in ch:
        names = set(tape[g]["part"].names)
        sp = {spect[m] for m in names if m in spect}
        where.append("spectator" if sp else "main")
    return {"after": after, "direct": len(ch), "where": where, "window": win[0],
            "losses": sum(1 for t in tape[1:] if t["lost"])}


if __name__ == "__main__":
    seed, samples, F = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    ns = [int(v) for v in sys.argv[4].split(",")]
    rng = random.Random(seed)
    out = {}
    for n in ns:
        rs = [run(n, rng, F) for _ in range(samples)]
        out[n] = {"after_X": Counter(tuple(r["after"]) for r in rs).most_common(3),
                  "mean_direct": sum(r["direct"] for r in rs) / samples,
                  "direct_hist": dict(Counter(r["direct"] for r in rs)),
                  "where": dict(Counter(z for r in rs for z in r["where"])),
                  "mean_window": sum(r["window"] for r in rs) / samples}
        print(n, json.dumps(out[n]), flush=True)
