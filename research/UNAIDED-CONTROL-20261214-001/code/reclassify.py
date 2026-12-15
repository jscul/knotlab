"""The advisor's control for the two-keeper events (UNAIDED-CONTROL-20261214-001).

For each distinct two-keeper event of the keeper census, regrow the free history exactly (same seed and draw, the
census's settings LOSSES=3 WINDOW=40) and, for each keeper, compute the set of births withheld (its inside growth and
every later birth using a name it issued). Then:
  1. flag whether the dividing birth itself was withheld (if so, the loss simply did not happen in the replay);
  2. withhold only the intersection of the two keepers' withheld sets: if the meeting returns, one cause was counted
     twice;
  3. matched births: withhold, with their users, births of the same age (within 5 of each inside birth) in no candidate
     closure, 20 seeded draws per keeper, and record how often the meeting returns, split by whether the dividing birth
     was withheld.
An event counts as joint control only if both keepers keep the dividing birth, the intersection alone does not return
the meeting, and matched births return it less often than the keepers.
"""
import json, os, random
os.environ.setdefault("LOSSES", "3"); os.environ.setdefault("WINDOW", "40")
import keeper
from event_check import regrow


def withheld_set(tape, upto, seeds):
    dead = set(); out = set()
    for i, (x, y, U) in enumerate(tape[:upto + 1]):
        if i in seeds or x in dead or y in dead:
            dead |= set(U); out.add(i)
    return out


def replay_drop(tape, upto, drop):
    w = keeper.RefWorld()
    for i, (x, y, U) in enumerate(tape[:upto + 1]):
        if i in drop:
            continue
        if w.where.get(x) is None or w.where.get(x) != w.where.get(y):
            return None
        w.pay(x, y, U)
    return w


def meets(w, a, b):
    return w is not None and w.where.get(a) is not None and w.where.get(a) == w.where.get(b)


def main():
    events = []
    for draw in ("first", "pairs"):
        for f in (f"../results/keeper_{draw}_1_51_1600_L3_W40.json", f"../results/keeper_{draw}_51_101_1600_L3_W40.json"):
            for r in json.load(open(f)):
                if r["k"] >= 2:
                    events.append((draw, r))
    out = []; seen = set()
    for draw, r in events:
        key = (draw, r["seed"], r["t"], tuple(r["pair"]))
        if key in seen:
            continue
        seen.add(key)
        t = r["t"] - 1
        h = regrow(r["seed"], draw, t)
        tape = h.tape[:t + 1]; a, b = r["pair"]
        ks = [kp["closure"] for kp in r["keepers"] if kp["outcome"] == "keeper"]
        cand = [kp["closure"] for kp in r["keepers"]]
        sets = {}
        row = {"draw": draw, "seed": r["seed"], "t": r["t"], "pair": [a, b], "keepers": {}}
        for o in ks:
            seeds = set(i for i in h.inside[o] if i <= t)
            D = withheld_set(tape, t, seeds)
            sets[o] = D
            row["keepers"][str(o)] = {"inside_births": len(seeds), "withheld": len(D), "dividing_birth_withheld": t in D,
                                      "meets_when_withheld": meets(replay_drop(tape, t, D), a, b)}
        inter = set.intersection(*sets.values()) if sets else set()
        row["intersection_size"] = len(inter)
        row["intersection_returns_meeting"] = meets(replay_drop(tape, t, inter), a, b) if inter else False
        rng = random.Random(1000 + r["seed"] * 7 + r["t"])
        cand_births = set(i for o in cand for i in h.inside[o])
        matched = {"returns": 0, "trials": 0, "returns_with_dividing_withheld": 0, "trials_with_dividing_withheld": 0}
        for o in ks:
            for _ in range(20):
                i0 = rng.choice(sorted(i for i in h.inside[o] if i <= t))
                pool = [j for j in range(max(0, i0 - 5), min(t, i0 + 6)) if j not in cand_births and j != t]
                if not pool:
                    continue
                j = rng.choice(pool)
                D = withheld_set(tape, t, {j})
                ret = meets(replay_drop(tape, t, D), a, b)
                matched["trials"] += 1; matched["returns"] += ret
                if t in D:
                    matched["trials_with_dividing_withheld"] += 1; matched["returns_with_dividing_withheld"] += ret
        row["matched"] = matched
        both_keep = all(not v["dividing_birth_withheld"] for v in row["keepers"].values())
        row["joint_control"] = bool(both_keep and not row["intersection_returns_meeting"] and
                                    matched["trials"] and matched["returns"] / matched["trials"] < 1.0)
        out.append(row)
        print(json.dumps(row), flush=True)
    json.dump(out, open("../results/keeper_reclassified.json", "w"), indent=1)


if __name__ == "__main__":
    main()
