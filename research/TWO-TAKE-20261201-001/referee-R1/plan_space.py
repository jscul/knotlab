"""Whole-stage chronology read from the first two holders of each distinction.

Read target incidences from the deposited role keys, ignoring all deposited
rounds, roles and givers. No study code is imported. A parent gives a receipt
or a previously shared distinction. In a whole stage that giver has another
distinction whose second holder appears in the birth round. At a positive
round a distinction is fresh, received or already shared according to the
rounds of its first two holders. All the targets here are ternary and have
at least two holders per distinction. These hypotheses make FLOOR0 automatic.
"""
import argparse
from collections import Counter, defaultdict
import itertools
import json
import os
from pathlib import Path
import resource
import time

import z3


HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "out" / "targets2.json"
NONE = -2
RULE_TAKE = -1


def at_least_one(items):
    return z3.Or(list(items))


def at_most_one(items):
    items = list(items)
    return z3.AtMost(*items, 1) if len(items) > 1 else z3.BoolVal(True)


def read_targets():
    targets = {}
    rows = json.loads(DATA.read_text())
    for row in rows:
        if "roles" not in row:
            continue
        grouped = defaultdict(set)
        for key in row["roles"]:
            k, d = (int(value) for value in key.split(":"))
            grouped[k].add(d)
        assert sorted(grouped) == list(range(len(grouped)))
        laws = tuple(frozenset(grouped[k]) for k in range(len(grouped)))
        previous = targets.setdefault(row["stage"], laws)
        assert previous == laws
    return targets


def whole_chronology(laws, *, grading_only=False):
    """Independent chronology of whole stages, with no bound on start size."""
    holders = defaultdict(list)
    for k, law in enumerate(laws):
        assert len(law) == 3
        for d in law:
            holders[d].append(k)
    assert min(map(len, holders.values())) >= 2
    n = len(laws)
    s = z3.Solver()
    s.set(threads=1, timeout=30000)
    rounds = [z3.Int(f"r{k}") for k in range(n)]
    for r in rounds:
        s.add(r >= 0)
        if not grading_only:
            # A non-start has a parent in the immediately preceding round.
            s.add(r < n)
    first = {d: z3.Int(f"first{d}") for d in holders}
    second = {d: z3.Int(f"second{d}") for d in holders}
    for d, hs in holders.items():
        possibilities = []
        for a, b in itertools.permutations(hs, 2):
            ordered = rounds[b] == rounds[a] + 1
            if a < b:
                # The labels of two start holders have no later effect.
                ordered = z3.Or(ordered, z3.And(rounds[a] == 0, rounds[b] == 0))
            possibilities.append(z3.And(
                ordered, first[d] == rounds[a], second[d] == rounds[b],
                *(rounds[i] > rounds[b] for i in hs if i not in (a, b))))
        s.add(at_least_one(possibilities))
    if grading_only:
        return s, rounds, {}

    # A member must own a loose distinction at the beginning of the next round.
    member = [
        at_least_one(z3.And(first[d] == rounds[k], second[d] == rounds[k] + 1)
                     for d in law)
        for k, law in enumerate(laws)
    ]
    supplier = {(k, d): z3.Int(f"source_{k}_{d}")
                for k, law in enumerate(laws) for d in law}
    for (k, d), who in supplier.items():
        fresh_or_start = z3.Or(rounds[k] == 0, rounds[k] == first[d])
        earlier = [i for i in holders[d] if i != k]
        s.add(z3.Implies(fresh_or_start, who == NONE))
        receipt = z3.And(rounds[k] > 0, rounds[k] == second[d])
        s.add(z3.Implies(receipt, at_least_one(
            z3.And(who == i, rounds[i] == first[d]) for i in earlier)))
        s.add(z3.Implies(rounds[k] > second[d], z3.Or(
            who == RULE_TAKE, at_least_one(
                z3.And(who == i, rounds[i] == rounds[k] - 1, member[i])
                for i in earlier))))
    # For one giver, the shared distinctions given in a round are distinct.
    for d, hs in holders.items():
        for q in hs:
            s.add(at_most_one(
                z3.And(rounds[k] > second[d], supplier[k, d] == q)
                for k in hs if k != q))
    for k, law in enumerate(laws):
        parents = {}
        for q, other in enumerate(laws):
            shared = law & other
            if q != k and shared:
                deals = [supplier[k, d] == q for d in shared]
                s.add(at_most_one(deals))
                parents[q] = at_least_one(deals)
        takes = [supplier[k, d] == RULE_TAKE for d in law]
        s.add(at_most_one(takes))
        parent_count = z3.Sum([z3.If(par, 1, 0) for par in parents.values()])
        s.add(z3.Implies(rounds[k] > 0, parent_count >= 1))
        s.add(z3.Implies(parent_count == 1,
                         at_least_one(rounds[k] == second[d] for d in law)))
        for d in law:
            # A given distinction is held by its giver and no other parent.
            # A rule take is held by no parent.
            for q in holders[d]:
                if q in parents:
                    s.add(z3.Implies(
                        z3.And(rounds[k] > second[d], parents[q]), supplier[k, d] == q))
        for d, hs in holders.items():
            witnesses = []
            for w in hs:
                if w != k:
                    witnesses.append(z3.And(
                        rounds[w] < rounds[k],
                        *(z3.Not(par) for q, par in parents.items()
                          if not (laws[q] & laws[w]))))
            eligible = z3.And(
                rounds[k] > second[d],
                *(z3.Not(parents[q]) for q in hs if q in parents),
                at_least_one(witnesses))
            if d in law:
                s.add(z3.Implies(supplier[k, d] == RULE_TAKE, eligible))
            s.add(z3.Implies(eligible, at_least_one(takes)))
    return s, rounds, supplier


def stage_counts(laws):
    counts = Counter(d for law in laws for d in law)
    return {"knots": len(laws), "holder_counts": dict(sorted(Counter(counts.values()).items()))}


def connected_sizes(laws):
    unseen = set(range(len(laws)))
    sizes = []
    while unseen:
        waiting = [unseen.pop()]
        count = 0
        while waiting:
            k = waiting.pop()
            count += 1
            met = {q for q in unseen if laws[q] & laws[k]}
            unseen -= met
            waiting.extend(met)
        sizes.append(count)
    return sorted(sizes)


def count_supplies(laws, rounds):
    """Enumerate concrete suppliers, with the ages fixed. No solver here."""
    holders = defaultdict(list)
    for k, law in enumerate(laws):
        for d in law:
            holders[d].append(k)
    in_order = {d: sorted(hs, key=lambda k: (rounds[k], k))
                for d, hs in holders.items()}
    first = {d: hs[0] for d, hs in in_order.items()}
    second = {d: hs[1] for d, hs in in_order.items()}
    ties = sum(rounds[first[d]] == rounds[second[d]] == 0 for d in holders)
    live = {first[d] for d in holders if rounds[second[d]] == rounds[first[d]] + 1}
    alternatives = []
    for k, law in enumerate(laws):
        t = rounds[k]
        if t == 0:
            continue
        ds = sorted(law)
        earlier = {d for d in law if rounds[second[d]] < t}
        receipts = {d for d in law if second[d] == k}
        choices = []
        for d in ds:
            if d in earlier:
                previous_givers = [q for q in holders[d] if rounds[q] == t - 1 and q in live]
                choices.append(previous_givers + [RULE_TAKE])
            elif d in receipts:
                choices.append([first[d]])
            else:
                assert first[d] == k
                choices.append([NONE])
        options = []
        for sources in itertools.product(*choices):
            parents = [q for q in sources if q >= 0]
            if not parents or len(parents) != len(set(parents)):
                continue
            if len(parents) == 1 and not receipts:
                continue
            rules = {d for d, q in zip(ds, sources) if q == RULE_TAKE}
            if len(rules) > 1:
                continue
            given = {(d, q) for d, q in zip(ds, sources) if d in earlier and q >= 0}
            if any(d in laws[p] for d, q in given for p in parents if p != q):
                continue
            all_held = set().union(*(laws[q] for q in parents))
            common = [w for w in range(len(laws)) if rounds[w] < t and w not in parents
                      and all(laws[w] & laws[q] for q in parents)]
            eligible = {d for w in common for d in laws[w] - all_held if rounds[second[d]] < t}
            if (rules and not rules <= eligible) or (not rules and eligible):
                continue
            options.append((given, len(rules)))
        alternatives.append((k, options))
    histogram = Counter()
    giver_counts = Counter()

    def count(k, spent, rules):
        if k == len(alternatives):
            histogram[rules] += 1
            giver_counts[len({q for _, q in spent})] += 1
            return
        for g, n_rules in alternatives[k][1]:
            if not (g & spent):
                count(k + 1, spent | g, rules + n_rules)

    count(0, set(), 0)
    assert histogram
    return {"law_supplier_options_before_testing_repeated_gifts": {
                str(k): len(options) for k, options in alternatives},
            "supplier_assignments_by_number_of_rule_takes": dict(sorted(histogram.items())),
            "supplier_assignments_by_number_of_givers": dict(sorted(giver_counts.items())),
            "supplier_assignments": sum(histogram.values()), "double_start_distinctions": ties,
            "orientations_of_first_and_second_start_holders": 2 ** ties,
            "assignments_including_start_holder_orders": sum(histogram.values()) * 2 ** ties,
            "start_component_sizes_by_sharing_a_distinction":
                connected_sizes([law for k, law in enumerate(laws) if rounds[k] == 0]),
            "target_component_sizes_by_sharing_a_distinction": connected_sizes(laws)}


def enumerate_profiles(laws):
    start = time.perf_counter()
    s, rounds, supplier = whole_chronology(laws)
    profiles = []
    supplies = {}
    while True:
        status = s.check()
        if status != z3.sat:
            break
        m = s.model()
        rs = [m[r].as_long() for r in rounds]
        profiles.append(rs)
        counted = count_supplies(laws, rs)
        # A second count blocks the complete supplier map in the integer model.
        s.push()
        s.add(*(r == value for r, value in zip(rounds, rs)))
        total_maps = 0
        while True:
            fixed = s.check()
            if fixed != z3.sat:
                break
            assigned = s.model()
            total_maps += 1
            s.add(at_least_one(v != assigned[v].as_long() for v in supplier.values()))
        s.pop()
        counted["fixed_rounds_search"] = {"supplier_assignments": total_maps,
                                           "remaining": str(fixed)}
        if fixed == z3.unsat:
            assert total_maps == counted["supplier_assignments"]
        supplies[tuple(rs)] = counted
        s.add(at_least_one(r != value for r, value in zip(rounds, rs)))
    out = {"chronologies": sorted(profiles), "remaining": str(status)}
    if profiles:
        out["suppliers_by_chronology"] = [supplies[tuple(rs)] for rs in sorted(profiles)]
    if status == z3.unknown:
        out["reason"] = s.reason_unknown()
    reduced, graded, _ = whole_chronology(laws, grading_only=True)
    reduced.add(z3.AtMost(*(r == 0 for r in graded), 5))
    out["at_most_five_starts_first_two_holder_rounds_only"] = str(reduced.check())
    out["elapsed_seconds"] = round(time.perf_counter() - start, 3)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="one full target at the same settings")
    parser.add_argument("--target", help="check one named target")
    args = parser.parse_args()
    targets = read_targets()
    pilot = "L16-0001"
    chosen = [args.target] if args.target else [pilot]
    if not (args.target or args.pilot):
        chosen += sorted(set(targets) - {pilot})
    started = time.perf_counter()
    out = {"input": str(DATA.relative_to(HERE.parents[2])),
           "rerun_from_repository_root": (
               "ulimit -v 1900000\n"
               "OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "
               "research/TWO-TAKE-20261201-001/referee-R1/plan_space.py"),
           "settings": {"worker_processes": 1, "solver_threads": 1,
                        "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
                        "address_space_limit_bytes": resource.getrlimit(resource.RLIMIT_AS)[0]},
           "targets": {}}
    for name in chosen:
        row = stage_counts(targets[name])
        row.update(enumerate_profiles(targets[name]))
        out["targets"][name] = row
        if name == pilot:
            out["exact_configuration_pilot"] = {
                "target": name, "seconds": row["elapsed_seconds"],
                "estimate_for_all_targets_seconds": round(len(targets) * row["elapsed_seconds"], 2)}
    out["serial_elapsed_seconds"] = round(time.perf_counter() - started, 3)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
