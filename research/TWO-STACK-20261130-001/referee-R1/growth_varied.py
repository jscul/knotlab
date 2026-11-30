"""Bounded fixed-seed search for another stage under the recorded co-knotted-pair proposal."""
import argparse
from collections import Counter
from itertools import combinations, permutations
import json
from random import Random
from time import perf_counter

from pysat.solvers import Solver

from growth_other import HERE, SUPPORTS, nae_clauses, overlap_order, raw_faithful, read_clauses, templates

FOUR = [(0, 3, 6), (0, 4, 7), (1, 3, 7), (1, 4, 6)]
SIX = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]
PERMS = tuple(permutations(range(3)))


def instantiate(upper, lower_menu, rng, mode):
    result = []
    for e in upper:
        if mode == "unpermuted square":
            lower = upper
            place = [PERMS[0]] * 3
        else:
            lower = rng.choice(lower_menu)
            place = [rng.choice(PERMS) for _ in range(3)]
        for t in lower:
            result.append(tuple(3 * e[g] + place[g][t[g] % 3] for g in range(3)))
    return result


def bound_by(knots):
    with Solver(bootstrap_with=nae_clauses(knots)) as s:
        return all(not s.solve(assumptions=[(1 if w >> i & 1 else -1) * (i + 1) for i in range(9)])
                   for w in top_zero_words())


def top_zero_words():
    return [w for w in range(512) if all(sum((w >> i) & 1 for i in range(a, a+3)) < 2 for a in (0, 3, 6))]


def evaluate(knots, rng):
    if len({x for e in knots for x in e}) != 27:
        return {"status": "incomplete raw pool"}
    if len(overlap_order(knots)) > 1:
        return {"status": "disconnected before minimizing"}
    n = len(knots)
    st = list(range(n))
    rng.shuffle(st)
    with Solver(bootstrap_with=read_clauses()) as s:
        for j, e in enumerate(knots):
            for clause in nae_clauses([e]):
                s.add_clause([*clause, -(40 + j)])
        active = set(range(n))
        def feasible(used, assumptions):
            return s.solve(assumptions=[40 + i for i in used] + list(assumptions))

        allzero = [-37, -38, -39]
        assert not feasible(active, allzero)
        for j in st:
            active.remove(j)
            if feasible(active, allzero):
                active.add(j)
        exact = [knots[j] for j in sorted(active)]
        prefix = {"laws_before": n, "laws_kept": len(active)}
        if len({x for e in exact for x in e}) < 27:
            return {"status": "incomplete raw pool after minimizing", **prefix}
        comps = overlap_order(exact)
        if len(comps) != 1:
            return {"status": "disconnected after minimizing", **prefix}
        eligible = [e for e in SUPPORTS if not feasible(active, [-28 - v for v in e])]
        used_maj = len({x for e in eligible for x in e})
        if used_maj < 9:
            return {"status": "some majority in no bound triple", "upper_count": len(eligible),
                    "covered_majorities": used_maj, **prefix}
        if not bound_by(eligible):
            return {"status": "bound upper triples do not force top", "upper_count": len(eligible), **prefix}
        raw_extra = raw_faithful(exact, 27)
        if raw_extra:
            return {"status": "extra raw triples preclude faithfulness", "extra_count": len(raw_extra), **prefix}
        # Check the upper image, necessary upper laws and all raw deletions independently.
        exact_image = [w for w in range(512)
                       if feasible(active, [(1 if w >> i & 1 else -1) * (28 + i) for i in range(9)])]
        from_upper = [w for w in range(512)
                      if all(len({w >> i & 1 for i in e}) > 1 for e in eligible)]
        assert all(feasible(active - {j}, allzero) for j in active)
        return {"status":"qualified" if exact_image == from_upper else "upper image smaller", **prefix,
                "upper": eligible, "upper_alone_essential": [not bound_by(eligible[:j] + eligible[j+1:])
                                                             for j in range(len(eligible))],
                "upper_image_size":len(exact_image), "upper_constraints_size":len(from_upper),
                "birth_order":[exact[j] for j in comps[0]]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--cases", type=int, default=600)
    args = ap.parse_args()
    t = perf_counter()
    family, search = templates(7, 24)
    rng = Random(17147)
    data = {}
    hist = Counter()
    kept = None
    modes = ["unpermuted square", "seven per knot", "four and six", "four six seven"]
    for i in range(12 if args.pilot else args.cases):
        name = modes[i % len(modes)]
        upper = rng.choice(family)
        menu = {"unpermuted square": [upper], "seven per knot":family,
                "four and six":[FOUR, SIX], "four six seven":[FOUR, SIX, *family[:2]]}[name]
        rr = evaluate(instantiate(upper, menu, rng, name), rng)
        hist[name, rr["status"]] += 1
        key = (name, rr["status"])
        if key not in data:
            data[key] = rr
        if rr["status"] == "qualified":
            kept = rr
            break
    records = [dict(family=name, status=status, count=count,
                    first=data[name, status]) for (name, status), count in sorted(hist.items())]
    out = dict(seconds=perf_counter()-t, prefix=i+1, seed=17147, family=search,
               histogram=records, witness=kept)
    path = HERE / ("growth_varied_pilot.json" if args.pilot else "growth_varied.json")
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(out["seconds"], out["prefix"], sorted(hist.items()), bool(kept))


if __name__ == "__main__":
    main()
