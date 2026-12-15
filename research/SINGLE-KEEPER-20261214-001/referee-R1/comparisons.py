"""Keep the losing birth, and try each earlier literal singleton in the whole history.

Also read every closed inside set at seed 80, checking each retained payment
and comparing the resulting menus with the independent incidence reader.
"""
import argparse
from itertools import combinations
import json
from time import perf_counter

from tapes import HERE, prior
from law import IllegalMove

def check(seed, pilot):
    data = json.loads((HERE / f"tape_{seed}.json").read_bytes())
    pairs, losses = list(map(tuple,data["pairs"])), data["losses"]
    inside = set(data["inside"])
    target = len(pairs)
    all_paid = {n for p in pairs for n in p}
    physical = [prior.SEED] + [pair + prior.fresh(b) for b,pair in enumerate(pairs,1)]
    # An actual name is unique. A spent output makes a one-birth omission undefined.
    eligible = [b for b in range(1,target) if all_paid.isdisjoint(prior.fresh(b))]
    cases = [("single", (b,)) for b in eligible]
    if seed == 80:
        for size in range(len(inside)+1):
            for s in combinations(sorted(inside),size):
                dropped_names = {n for b in s for n in prior.fresh(b)}
                if all(dropped_names.isdisjoint(p) for b,p in enumerate(pairs,1) if b not in s):
                    cases.append(("closed_inside", s))
    chosen = cases if not pilot else cases[:pilot]
    records = []
    started = perf_counter()
    starts = {min(s) if s else target + 1 for _,s in chosen}
    checkpoints = {}
    baseline = prior.State.seed()
    for b, pair in enumerate(pairs, 1):
        if b in starts:
            checkpoints[b] = baseline.copy()
        baseline.step(*pair, prior.fresh(b))
    checkpoints[target + 1] = baseline
    for kind,s in chosen:
        omitted = set(s)
        kept = [row for i,row in enumerate(physical) if i not in omitted]
        menu = prior.read_menus(kept)
        reads = [prior.meets(menu,p) for p in losses]
        row = {"kind":kind, "omitted":s, "present":[set(p)<=menu.keys() for p in losses], "meets":reads}
        start = min(s) if s else target + 1
        state = checkpoints[start].copy()
        row["illegal_at"] = None
        try:
            for b,pair in enumerate(pairs[start-1:],start):
                if b not in omitted:
                    state.step(*pair,prior.fresh(b))
        except IllegalMove:
            row["illegal_at"] = b
            assert not any(reads)
        else:
            assert reads == [state.can_meet(*p) for p in losses]
        records.append(row)
    return {"seed":seed,"pilot":bool(pilot),"closed_and_single_tests":len(chosen),
            "eligible_earlier_singletons":len(eligible),"inside":sorted(inside),
            "seconds":round(perf_counter()-started,2),"rows":records}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("seed",type=int)
    ap.add_argument("--pilot",type=int)
    args = ap.parse_args()
    data=check(args.seed,args.pilot)
    if not args.pilot:
        (HERE / f"comparisons_{args.seed}.json").write_text(json.dumps(data,indent=1)+"\n")
    for kind in ("single","closed_inside"):
        rows=[r for r in data["rows"] if r["kind"]==kind]
        hits=[r for r in rows if any(r["meets"])]
        print(kind,len(rows),len(hits),[(r["omitted"],r["meets"]) for r in hits[:10]])
    print("seconds",data["seconds"])
