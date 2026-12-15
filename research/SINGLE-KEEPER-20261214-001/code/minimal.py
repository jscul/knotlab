"""Is a single keeper one birth or several births jointly? (SINGLE-KEEPER-20261214-001)

Input: the 24 keepers of UNAIDED-CONTROL's census under uniform first name then partner that withhold no further birth
(results/keeper_first_*.json there, dropped_users 0). For each, regrow the free history exactly (seed, the census's
settings LOSSES=3 WINDOW=40) up to the loss. A candidate set is a set of the closure's inside births up to the loss,
closed under use (a later inside birth that pays a name issued by a withheld birth is withheld too). Search sets by
increasing number of generating births, up to MAX_SIZE, for the least whose withholding makes the pair meet again.
"one birth" if a single generating birth suffices; "several jointly" if none does but a larger set does.
Each answer is checked on both engines.
"""
import json, os, sys
from itertools import combinations
os.environ.setdefault("LOSSES", "3"); os.environ.setdefault("WINDOW", "40")
import keeper
from event_check import regrow
from engine import World

MAX_SIZE = int(os.environ.get("MAX_SIZE", "3"))


def closed(tape, inside, gen):
    S = set(gen); dead = set()
    for i in sorted(inside):
        x, y, U = tape[i]
        if i in S or x in dead or y in dead:
            S.add(i); dead |= set(U)
    return S


def meets_without(cls, tape, t, drop, a, b):
    w = cls()
    for i, (x, y, U) in enumerate(tape[:t + 1]):
        if i in drop:
            continue
        if w.where.get(x) is None or w.where.get(x) != w.where.get(y):
            return None
        w.pay(x, y, U)
    return w.where.get(a) is not None and w.where.get(a) == w.where.get(b)


def main():
    src = "../../UNAIDED-CONTROL-20261214-001/results/"
    recs = json.load(open(src + "keeper_first_1_51_1600_L3_W40.json")) + json.load(open(src + "keeper_first_51_101_1600_L3_W40.json"))
    items = [(r, kp) for r in recs for kp in r["keepers"] if kp["outcome"] == "keeper" and kp["dropped_users"] == 0]
    out = []
    for r, kp in items:
        t = r["t"] - 1; o = kp["closure"]; a, b = r["pair"]
        h = regrow(r["seed"], "first", t)
        tape = h.tape[:t + 1]
        inside_all = [i for i in h.inside[o] if i <= t]
        # the losing birth itself is never a candidate: withholding it removes the loss rather than its cause
        inside = [i for i in inside_all if i != t]
        full = meets_without(keeper.RefWorld, tape, t, set(inside), a, b)
        base = meets_without(keeper.RefWorld, tape, t, set(), a, b)
        row = {"seed": r["seed"], "t": r["t"], "pair": [a, b], "closure": o, "inside_births": len(inside_all),
               "losing_birth_is_inside": t in inside_all,
               "meets_with_nothing_withheld": base, "meets_with_all_inside_withheld": full}
        found = None; tried = 0
        for size in range(1, min(MAX_SIZE, len(inside)) + 1):
            minimal = []
            for gen in combinations(inside, size):
                S = closed(tape, inside, gen)
                if any(set(m) <= S for m in minimal):
                    continue
                tried += 1
                if meets_without(keeper.RefWorld, tape, t, S, a, b):
                    minimal.append(sorted(S))
            if minimal:
                found = {"generating_births": size, "sets": minimal[:5], "number_of_sets": len(minimal)}
                break
        row["tested_sets"] = tried
        row["least"] = found
        if found:
            S = set(found["sets"][0])
            row["second_engine_agrees"] = bool(meets_without(World, tape, t, S, a, b)) and \
                not meets_without(World, tape, t, set(), a, b)
        row["verdict"] = ("one birth" if found and found["generating_births"] == 1 else
                          "several jointly" if found else "none up to %d" % MAX_SIZE)
        out.append(row)
        print(json.dumps({k: row[k] for k in ("seed", "t", "closure", "inside_births", "verdict", "tested_sets")} |
                         ({"least_size": len(found["sets"][0]), "n_sets": found["number_of_sets"]} if found else {})), flush=True)
    json.dump(out, open("../results/minimal_sets_without_losing_birth.json", "w"), indent=1)


if __name__ == "__main__":
    main()
