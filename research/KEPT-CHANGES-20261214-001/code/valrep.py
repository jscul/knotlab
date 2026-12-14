"""Check complete menus on the replays (withholding with users): every pair in every replay part must meet."""
import random, sys
from itertools import combinations
from engine import run_random, World
from law3 import meets
import kept

seed, n, F = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed)
tape = run_random(n, random.Random(seed))
L = [i for i, t in enumerate(tape) if t["lost"]]
checked = bad = 0
for hi in L[:: max(1, len(L) // 12)]:
    h = tape[hi]
    rep = World([h["part"]]); act = World([h["part"]]); act.pay(h["x"], h["y"], h["U"])
    withheld = set(h["U"]); fam = 0
    for gi in range(hi + 1, len(tape)):
        g = tape[gi]
        if g["x"] not in act.where:
            continue
        fam += 1
        act.pay(g["x"], g["y"], g["U"])
        if g["x"] in withheld or g["y"] in withheld:
            withheld.update(g["U"])
        else:
            rep.pay(g["x"], g["y"], g["U"])
        if fam % 20 == 0:
            for p in rep.parts.values():
                names = p.names
                pairs = list(combinations(names, 2))
                if len(pairs) > 3000:
                    pairs = rng.sample(pairs, 3000)
                for a, b in pairs:
                    checked += 1
                    if not meets(p, a, b):
                        bad += 1
                        print("replay part incomplete", h["k"], g["k"], a, b, len(names)); break
        if fam >= F:
            break
print("seed", seed, "pairs checked", checked, "failures", bad)
