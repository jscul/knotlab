"""Do law3.py and the referee's independent engine (KEPT-CHANGES-20261214-001/referee-R1/law.py) give
the same parts after every birth? Random histories under uniform name then partner, replayed on both."""
import json, random, sys
from engine import World
from law3 import TooBig
from twobytwo_ref import RefWorld

seed, hist, births = map(int, sys.argv[1:4])
rng = random.Random(seed); compared = 0; mismatches = []
for h in range(hist):
    a, b = World(), RefWorld(); nxt = 9
    try:
        for k in range(births):
            live = list(a.where); x = live[rng.randrange(len(live))]
            names = a.parts[a.where[x]].names; y = x
            while y == x:
                y = names[rng.randrange(len(names))]
            U = tuple(range(nxt, nxt + 6)); nxt += 6
            a.pay(x, y, U); b.pay(x, y, U)
            pa = {frozenset(p.names) for p in a.parts.values()}
            pb = {frozenset(p.names) for p in b.parts.values()}
            compared += 1
            if pa != pb and len(mismatches) < 5:
                mismatches.append({"history": h, "birth": k + 1})
    except TooBig:
        pass
out = {"seed": seed, "histories": hist, "births": births, "stages compared": compared, "mismatches": mismatches}
json.dump(out, open(f"../results/agree_{seed}_{hist}_{births}.json", "w")); print(out)
