"""Check the outside-law role conditions using first and second holding rounds."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import resource
from time import perf_counter

import z3


HERE = Path(__file__).resolve().parent
ORDER = ("t1", "t2", "t4", "t5", "t3")
MIDDLE = [[0, 3, 6], [0, 4, 7], [1, 3, 7], [2, 4, 6], [0, 5, 8]]
ARCHIVED_HISTORIES = HERE.parents[1] / "LAY-TWO-20261201-001/referee-R1/engine_controls_certificates.json"
PROFILES = {
    "registered": {},
    "later_dealing": {"delay": True},
    "later_dealing_same_age": {"delay": True, "same_age": True},
    "two_takes": {"takes": 2},
    "without_parent_exclusions": {"parents": False},
}


def holdings(laws):
    result = defaultdict(list)
    for knot, law in enumerate(laws):
        if len(law) != 3 or len(set(law)) != 3:
            raise ValueError(f"not a three-place law: {law}")
        for x in law:
            result[x].append(knot)
    return dict(sorted(result.items()))


def certificate_errors(laws, witness, *, floor=0, takes=1, delay=False, same_age=False, parents=True):
    """Check a certificate in ordinary Python, including the virtual holder rounds."""
    holders = holdings(laws)
    rounds = witness["rounds"]
    errors = set()
    inherited = [[] for law in laws]
    taken = [set() for law in laws]
    fresh = Counter()
    for x, knots in holders.items():
        first, first_round = witness["first"][x]
        second, second_round = witness["second"][x]
        if any(knot is not None and knot not in knots for knot in (first, second)):
            errors.add("holder_absent")
        if first is not None and first == second:
            errors.add("first_is_second")
        if first is not None:
            fresh[first] += 1
            if rounds[first] != first_round:
                errors.add("first_round")
        if second is not None:
            inherited[second].append((first, first_round))
            if rounds[second] != second_round:
                errors.add("second_round")
        gap = second_round - first_round
        if first_round < 0 or not (first_round == second_round == 0 or gap == 1 or delay and gap > 1):
            errors.add("dealing")
        for knot in knots:
            if knot != first and knot != second:
                taken[knot].add(x)
                if rounds[knot] <= second_round:
                    errors.add("take_before_second")
    for knot, birth in enumerate(rounds):
        if birth < 0 or birth > 0 and not inherited[knot]:
            errors.add("missing_parent")
        if birth > 0 and fresh[knot] < floor:
            errors.add("fresh_minimum")
        if len(taken[knot]) > takes:
            errors.add("take_cap")
        if same_age and birth > 0 and len({age for _, age in inherited[knot]}) > 1:
            errors.add("different_age_parents")
        if parents and birth > 0:
            visible_parents = [p for p, _ in inherited[knot] if p is not None]
            if len(visible_parents) != len(set(visible_parents)):
                errors.add("repeated_parent")
            if any(taken[knot].intersection(laws[parent]) for parent in visible_parents):
                errors.add("parent_holds_take")
    return sorted(errors)


def solve(laws, timeout, *, floor=0, takes=1, delay=False, same_age=False, parents=True, pinned=None):
    """Use optional visible holders for each of two roles, with independent virtual holders."""
    begin = perf_counter()
    holders = holdings(laws)
    solver = z3.SolverFor("QF_IDL")
    solver.set(timeout=timeout)
    rounds = [z3.Int(f"round_{knot}") for knot in range(len(laws))]
    first_round = {x: z3.Int(f"first_round_{x}") for x in holders}
    second_round = {x: z3.Int(f"second_round_{x}") for x in holders}
    first = {}
    second = {}
    late = {}
    for x, knots in holders.items():
        for knot in knots:
            key = knot, x
            first[key] = z3.Bool(f"first_{knot}_{x}")
            second[key] = z3.Bool(f"second_{knot}_{x}")
            late[key] = z3.Not(z3.Or(first[key], second[key]))
            solver.add(z3.Not(z3.And(first[key], second[key])))
            solver.add(z3.Implies(first[key], rounds[knot] == first_round[x]))
            solver.add(z3.Implies(second[key], rounds[knot] == second_round[x]))
            solver.add(z3.Implies(late[key], rounds[knot] > second_round[x]))
        if len(knots) > 1:
            solver.add(z3.AtMost(*(first[knot, x] for knot in knots), 1))
            solver.add(z3.AtMost(*(second[knot, x] for knot in knots), 1))
        old = z3.And(first_round[x] == 0, second_round[x] == 0)
        if delay:
            dealt = second_round[x] > first_round[x]
        else:
            dealt = second_round[x] == first_round[x] + 1
        solver.add(first_round[x] >= 0, z3.Or(old, dealt))

    for knot, law in enumerate(laws):
        born = rounds[knot] > 0
        solver.add(rounds[knot] >= 0)
        solver.add(z3.Implies(born, z3.Or(*(second[knot, x] for x in law))))
        solver.add(z3.AtMost(*(late[knot, x] for x in law), takes))
        if floor:
            solver.add(z3.Implies(born, z3.Or(*(first[knot, x] for x in law))))
        if same_age:
            for x, y in combinations(law, 2):
                both_parents = z3.And(born, second[knot, x], second[knot, y])
                solver.add(z3.Implies(both_parents, first_round[x] == first_round[y]))
        if parents:
            for x, y in combinations(law, 2):
                for parent in set(holders[x]).intersection(holders[y]) - {knot}:
                    deals_x = z3.And(first[parent, x], second[knot, x])
                    deals_y = z3.And(first[parent, y], second[knot, y])
                    solver.add(z3.Implies(z3.And(born, deals_x), z3.Not(z3.Or(deals_y, late[knot, y]))))
                    solver.add(z3.Implies(z3.And(born, deals_y), z3.Not(late[knot, x])))

    if pinned is not None:
        for knot, birth in enumerate(pinned["rounds"]):
            solver.add(rounds[knot] == birth)
        for x, knots in holders.items():
            for selection, variables, times in (("first", first, first_round), ("second", second, second_round)):
                knot, birth = pinned[selection][x]
                solver.add(times[x] == birth)
                solver.add(*(variables[k, x] == (k == knot) for k in knots))

    status = solver.check()
    result = {"status": str(status), "seconds": round(perf_counter() - begin, 4)}
    if status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    if status != z3.sat:
        return result
    model = solver.model()
    witness = {"rounds": [model.eval(birth).as_long() for birth in rounds]}
    for selection, variables, times in (("first", first, first_round), ("second", second, second_round)):
        witness[selection] = {}
        for x, knots in holders.items():
            knot = next((k for k in knots if z3.is_true(model.eval(variables[k, x]))), None)
            witness[selection][x] = [knot, model.eval(times[x]).as_long()]
    errors = certificate_errors(laws, witness, floor=floor, takes=takes, delay=delay,
                                same_age=same_age, parents=parents)
    if errors:
        raise ValueError(f"bad solver certificate: {errors}")
    result["certificate"] = witness
    return result


def make_certificate(laws, rounds, first, second):
    """Extend the recorded part with compatible rounds for unseen holders."""
    witness = {"rounds": rounds, "first": {}, "second": {}}
    for x in holdings(laws):
        p, q = first.get(x), second.get(x)
        p_round = 0
        if p is not None:
            p_round = rounds[p]
        elif q is not None:
            p_round = max(0, rounds[q] - 1)
        q_round = 0
        if q is not None:
            q_round = rounds[q]
        elif p_round > 0:
            q_round = p_round + 1
        witness["first"][x] = [p, p_round]
        witness["second"][x] = [q, q_round]
    return witness


def archived_histories():
    """Project archived engine histories to whole laws with three places."""
    seen = set()
    for entry in json.loads(ARCHIVED_HISTORIES.read_text()):
        keep = [i for i, law in enumerate(entry["laws"]) if len(law) == 3]
        laws = [entry["laws"][i] for i in keep]
        if not laws:
            continue
        new_index = {old: new for new, old in enumerate(keep)}
        rounds = [entry["rounds"][i] for i in keep]
        first = {int(x): new_index.get(i) for x, i in entry["first"].items()}
        second = {int(x): new_index.get(i) for x, i in entry["second"].items()}
        witness = make_certificate(laws, rounds, first, second)
        key = json.dumps([laws, witness, entry["floor"]], sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        yield entry["case"], laws, entry["floor"], witness


def controls(timeout, limit):
    archived = list(archived_histories())
    away = []
    checked = []
    for name, laws, floor, witness in archived:
        errors = certificate_errors(laws, witness, floor=floor)
        if errors:
            raise ValueError(f"invalid projected engine history {name}: {errors}")
        if any(p is None and witness["second"][x][0] is None for x, (p, _) in witness["first"].items()):
            away.append((name, laws, floor, witness))
    chosen = sorted(random.Random(20261201).sample(archived, limit))
    if away and not any(entry in away for entry in chosen):
        chosen[-1] = away[0]
    for name, laws, floor, witness in chosen:
        result = solve(laws, timeout, floor=floor, pinned=witness)
        free = solve(laws, timeout, floor=floor)
        checked.append({"id": name, "floor": floor, "fixed": result["status"], "free": free["status"],
                        "seconds": result["seconds"] + free["seconds"], "typed_laws": len(laws),
                        "both_holders_outside": sum(p is None and witness["second"][x][0] is None
                                                    for x, (p, _) in witness["first"].items())})
        if result["status"] != "sat" or free["status"] != "sat":
            raise ValueError(f"failed engine control {name}: {result}, {free}")

    # The child of two visible parents receives in round two, one round late.
    laws = [[0, 2, 3], [1, 4, 5], [0, 1, 6]]
    witness = make_certificate(laws, [0, 0, 2], {0: 0, 1: 1, 2: 0, 3: 0, 4: 1, 5: 1, 6: 2}, {0: 2, 1: 2})
    cases = [("delayed_internal_receive", laws, witness,
              [("registered", "unsat"), ("later_dealing", "sat"), ("later_dealing_same_age", "sat")])]
    witness = make_certificate(laws, [0, 1, 2], {0: 0, 1: 1, 2: 0, 3: 0, 5: 1, 6: 2},
                               {0: 2, 1: 2, 4: 1})
    cases.append(("delayed_parents_of_different_ages", laws, witness,
                  [("registered", "unsat"), ("later_dealing", "sat"), ("later_dealing_same_age", "unsat")]))
    laws = [[0, 1, 2], [1, 3, 4], [0, 1, 5]]
    witness = make_certificate(laws, [0, 0, 1], {0: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 2}, {0: 2, 1: 1})
    cases.append(("take_already_held_by_parent", laws, witness,
                  [("registered", "unsat"), ("without_parent_exclusions", "sat")]))
    laws = [[0, 1, 2], [0, 1, 3]]
    witness = make_certificate(laws, [0, 1], {0: 0, 1: 0, 2: 0, 3: 1}, {0: 1, 1: 1})
    cases.append(("two_receives_from_one_parent", laws, witness,
                  [("registered", "unsat"), ("without_parent_exclusions", "sat")]))
    laws = [[0, 1, 2]]
    witness = make_certificate(laws, [1], {}, {0: 0})
    cases.append(("two_takes_after_outside_holders", laws, witness,
                  [("registered", "unsat"), ("two_takes", "sat")]))
    laws = [[0, 1, 2], [0, 3, 4], [0, 5, 6]]
    first = {0: 0, 1: 0, 2: 0, 4: 1, 6: 2}
    second = {0: 1, 3: 1, 5: 2}
    witness = make_certificate(laws, [0, 1, 1], first, second)
    cases.append(("take_in_the_second_holding_round", laws, witness,
                  [("registered", "unsat"), ("later_dealing", "unsat"), ("two_takes", "unsat")]))
    witness = make_certificate(laws, [0, 1, 2], first, second)
    cases.append(("take_after_the_second_holding_round", laws, witness, [("registered", "sat")]))
    discriminators = []
    for name, laws, witness, expected_rows in cases:
        rows = []
        for profile, expected in expected_rows:
            settings = PROFILES[profile]
            result = solve(laws, timeout, pinned=witness, **settings)
            errors = certificate_errors(laws, witness, **settings)
            if result["status"] != expected or bool(errors) != (expected == "unsat"):
                raise ValueError(f"failed discriminator {name}/{profile}: {result}, {errors}")
            rows.append({"profile": profile, "status": result["status"], "violations": errors})
        discriminators.append({"id": name, "laws": laws, "certificate": witness, "outcomes": rows})
    return {"distinct_archived_histories": len(archived), "selected": checked, "fixed_controls": discriminators}


def source_pilot():
    data = json.loads((HERE.parent / "out/dfs5.json").read_text())
    archived = data["survivor_list"]
    order = random.Random(20261202).sample(range(len(archived)), len(archived))
    return [{"id": f"recorded-survivor-{i}", "index": i, "stratum": "recorded_survivor_prefix",
             "covers": [archived[i][k] for k in ORDER],
             "laws": [law for k in ORDER for law in archived[i][k]]} for i in order]


def representatives(path):
    data = json.loads(path.read_text())
    if data["middle_triples"] != MIDDLE:
        raise ValueError("unexpected middle triple order")
    entries = data["representatives"]
    if len({tuple(entry["cover_masks"]) for entry in entries}) != len(entries):
        raise ValueError("repeated representative mask list")
    expected = json.loads((HERE.parent / "out/dfs5.json").read_text())["survivors"]
    if sum(entry["multiplicity"] for entry in entries) != expected:
        raise ValueError("representatives do not account for every recorded survivor")
    for entry in entries:
        covers = []
        for blocks, mask in zip(MIDDLE, entry["cover_masks"], strict=True):
            if not 0 < mask < 1 << 27:
                raise ValueError(f"invalid cover mask: {mask}")
            cover = []
            for i in range(27):
                if mask & 1 << i:
                    members = (i // 9, i // 3 % 3, i % 3)
                    cover.append([3 * block + member for block, member in zip(blocks, members)])
            covers.append(cover)
        index = entry["row_index"]
        yield {"id": f"representative-{index}", "index": index, "stratum": "survivor_representatives",
               "covers": covers, "laws": [law for cover in covers for law in cover],
               "multiplicity": entry["multiplicity"]}


def check_sample(samples, timeout, profiles, limit, rep_limit):
    rows = []
    counts = defaultdict(Counter)
    sizes = defaultdict(Counter)
    for sample in samples:
        stratum = sample["stratum"]
        is_representative = stratum == "survivor_representatives"
        bound = rep_limit if is_representative else limit
        if bound is not None and sizes[stratum]["checked"] >= bound:
            continue
        laws = sample["laws"]
        covers = sample["covers"]
        if laws != [law for cover in covers for law in cover] or len({tuple(sorted(law)) for law in laws}) != len(laws):
            raise ValueError(f"inconsistent sample {sample['id']}")
        degree = Counter(map(len, holdings(laws).values()))
        extra = sum((h - 2) * count for h, count in degree.items() if h > 2)
        slack = len(laws) - 2 - extra
        if slack < 0:
            raise ValueError(f"sample failed the stated take bound: {sample['id']}")
        sizes[stratum]["checked"] += 1
        bags = sorted(map(len, covers))
        count_key = stratum, tuple(bags), len(laws), sum(degree.values()), slack
        row = {"id": sample["id"], "index": sample["index"], "stratum": stratum,
               "cover_sizes": [len(cover) for cover in covers], "holder_counts": dict(sorted(degree.items())),
               "conditions": {}}
        for extra_field in ("multiplicity", "c3_seed_choices"):
            if extra_field in sample:
                row[extra_field] = sample[extra_field]
        for profile in ["registered"] if is_representative else profiles:
            if profile == "later_dealing_same_age" and "later_dealing" in row["conditions"]:
                # Rows already excluded with arbitrary ages cannot be made feasible by equating ages.
                if row["conditions"]["later_dealing"]["status"] == "unsat":
                    row["conditions"][profile] = {"status": "unsat", "by_strengthening": "later_dealing"}
                    counts[count_key][f"{profile}:unsat"] += 1
                    continue
            result = solve(laws, timeout, **PROFILES[profile])
            row["conditions"][profile] = result
            counts[count_key][f"{profile}:{result['status']}"] += 1
        rows.append(row)
    bins = [{"stratum": stratum, "sorted_cover_sizes": sizes, "laws": n, "distinctions": d,
             "take_bound_slack": slack, "counts": dict(counts[key])}
            for key in sorted(counts) for stratum, sizes, n, d, slack in [key]]
    return rows, bins


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inputs", type=Path, default=HERE / "growth_inputs.json")
    cli.add_argument("--pilot", action="store_true", help="use a sample from the archived survivor prefix")
    cli.add_argument("--limit", type=int, help="cap the sample in each stratum")
    cli.add_argument("--representatives", type=Path, help="also check every reading-preserving survivor representative")
    cli.add_argument("--rep-limit", type=int, help="cap the representative check for a pilot")
    cli.add_argument("--only", nargs="+", help="check only these strata")
    cli.add_argument("--profiles", nargs="+", choices=PROFILES, default=["registered"])
    cli.add_argument("--control-count", type=int, default=36)
    cli.add_argument("--timeout-ms", type=int, default=5000)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    begin = perf_counter()
    if args.pilot:
        samples = source_pilot()
        provenance = {"samples": "out/dfs5.json, survivor_list", "seed": 20261202}
    else:
        data = json.loads(args.inputs.read_text())
        samples = data["samples"]
        provenance = {"samples": args.inputs.name, "weightings": data["weightings"]}
    if args.representatives:
        samples.extend(representatives(args.representatives))
        provenance["representatives"] = args.representatives.name
    if args.only:
        samples = [sample for sample in samples if sample["stratum"] in args.only]
    comparison = controls(args.timeout_ms, args.control_count)
    rows, bins = check_sample(samples, args.timeout_ms, args.profiles, args.limit, args.rep_limit)
    totals = defaultdict(Counter)
    weighted_representative_totals = Counter()
    for row in rows:
        for profile, outcome in row["conditions"].items():
            totals[row["stratum"]][f"{profile}:{outcome['status']}"] += 1
        if "multiplicity" in row:
            weighted_representative_totals[row["conditions"]["registered"]["status"]] += row["multiplicity"]
    run = {"seconds": round(perf_counter() - begin, 3),
           "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
           "timeout_ms": args.timeout_ms, "limit_per_stratum": args.limit,
           "representative_limit": args.rep_limit, "controls_checked": len(comparison["selected"]),
           "totals": totals, "weighted_representative_totals": weighted_representative_totals}
    if args.output:
        result = {"input": provenance, "run": run, "stratified_counts": bins, "samples": rows, "controls": comparison}
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(run, indent=2))


if __name__ == "__main__":
    main()
