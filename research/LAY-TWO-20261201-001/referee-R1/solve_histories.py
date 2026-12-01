"""Independent necessary-condition and certificate checks for the two-layer targets.

Each distinction has a birth round and a dealing round, including for exterior
holders. Their incidence with target knots specifies roles without numbering
the operations that hold a distinction. All round variables are unbounded.
A loose distinction has no second holder at the read. A dummy later round for
this case has no effect. An exterior role is local to one distinction.

The replay checker uses ordinary integers, compares known holders directly,
and forms whole-stage candidates by intersecting lists of knots meeting the
parents. Neither implementation groups members into actual births.
"""

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

import z3

from target_data import target


HERE = Path(__file__).resolve().parent
OUTSIDE = -1
LOOSE = -2
TARGETS = [f"{i:04b}" for i in range(16)] + ["24", "27", "36"]


def holders_of(laws):
    holders = defaultdict(list)
    for i, law in enumerate(laws):
        if len(set(law)) != len(law):
            raise ValueError(f"repeated distinction in knot {i}")
        for d in law:
            holders[d].append(i)
    return dict(holders)


def check_certificate(laws, rounds, first, second, *, floor=0, takes=1,
                      dealing="next", whole=False, census=False, no_outside=False,
                      same_parent_round=False, max_outside_roles=None):
    """Return violations. IDs are knot indices, -1 for outside, -2 for still loose."""
    holders = holders_of(laws)
    first = {int(d): i for d, i in first.items()}
    second = {int(d): i for d, i in second.items()}
    if (set(first) != set(holders) or set(second) != set(holders)
            or len(rounds) != len(laws) or any(type(r) is not int or r < 0 for r in rounds)):
        return ["certificate domain"]
    problems = []
    starts = {i for i, r in enumerate(rounds) if r == 0}
    last = max(rounds)
    if max_outside_roles is not None and sum(
            i == OUTSIDE for roles in (first, second) for i in roles.values()) > max_outside_roles:
        problems.append("outside role count")
    for d, hs in holders.items():
        f, s = first[d], second[d]
        if (f not in hs and f != OUTSIDE) or (s not in hs and s not in (OUTSIDE, LOOSE)):
            return [f"holder outside declared domain at distinction {d}"]
        if (whole or no_outside) and OUTSIDE in (f, s):
            problems.append(f"outside at distinction {d}")
        if s == LOOSE:
            if len(hs) != 1 or hs[0] != f or rounds[f] != last:
                problems.append(f"unaccounted loose distinction {d}")
            continue
        if f >= 0 and s >= 0:
            delta = rounds[s] - rounds[f]
            if f == s or (not (f in starts and s in starts)
                          and not (delta >= 1 and (dealing == "later" or delta == 1))):
                problems.append(f"dealing at distinction {d}")
        for i in hs:
            if i in (f, s):
                continue
            # Both outside holders can be start knots. A born first holder
            # needs a later second holder before any knot can take it.
            earliest = (rounds[s] + 1 if s >= 0 else
                        rounds[f] + 2 if f >= 0 and f not in starts else 1)
            if rounds[i] < earliest:
                problems.append(f"take before sharing at knot {i}, distinction {d}")

    if census and len(starts) > 5:
        problems.append("census start size")
    if census and whole and len({d for i in starts for d in laws[i]}) > 12:
        problems.append("census start distinctions")
    if census and any(len(set(laws[i]) & set(laws[j])) > 2 for i, j in combinations(starts, 2)):
        problems.append("census start pair")
    for i, law in enumerate(laws):
        fresh = [d for d in law if first[d] == i]
        received = [d for d in law if second[d] == i]
        taken = set(law) - set(fresh) - set(received)
        if i in starts:
            if taken:
                problems.append(f"start knot {i} takes")
            if census and sum(second[d] >= 0 and second[d] not in starts for d in fresh) > 2:
                problems.append(f"census start supplies more than two at knot {i}")
            continue
        if not received or len(taken) > takes:
            problems.append(f"input counts at knot {i}")
        if len(fresh) != max(3 - len(received) - len(taken), floor):
            problems.append(f"fresh count at knot {i}")
        parents = [first[d] for d in received if first[d] >= 0]
        if len(set(parents)) != len(parents):
            problems.append(f"one parent supplied two at knot {i}")
        if same_parent_round and len({rounds[p] for p in parents}) > 1:
            problems.append(f"parents made in different rounds at knot {i}")
        parent_distinctions = {d for p in parents for d in laws[p]}
        if parent_distinctions & taken:
            problems.append(f"parent holds a take at knot {i}")
        if whole:
            before = {w for w in range(len(laws)) if rounds[w] < rounds[i]}
            common = before.difference(parents)
            for p in parents:
                common &= {w for d in laws[p] for w in holders[d]}
            candidates = {d for w in common for d in laws[w]
                          if d not in parent_distinctions and len(before.intersection(holders[d])) >= 2}
            if taken - candidates:
                problems.append(f"take without a meeting holder at knot {i}")
            if candidates and not taken:
                problems.append(f"missed meeting-rule take at knot {i}")
    return problems


def at_most(bs, number):
    if number >= len(bs):
        return z3.BoolVal(True)
    if number == 0:
        return z3.Not(z3.Or(bs))
    return z3.AtMost(*bs, number)


def exactly(bs, number):
    if not bs or number > len(bs):
        return z3.BoolVal(not bs and number == 0)
    return z3.PbEq([(b, 1) for b in bs], number)


def make_problem(laws, *, floor=0, takes=1, dealing="next", whole=False,
                 census=False, no_outside=False, timeout=45, certificate=None,
                 same_parent_round=False, max_outside_roles=None):
    """Use incidence indicators and two clocks per distinction."""
    hs = holders_of(laws)
    n = len(laws)
    s = z3.Solver()
    s.set(timeout=int(timeout * 1000), random_seed=0)
    times = [z3.Int(f"k{i}") for i in range(n)]
    fresh, recv, take = {}, {}, {}
    birth_clock = {d: z3.Int(f"b{d}") for d in hs}
    deal_clock = {d: z3.Int(f"r{d}") for d in hs}
    final = z3.Int("last_read")
    for t in times:
        s.add(t >= 0, t <= final)
    s.add(z3.Or([t == final for t in times]))
    outside_allowed = not whole and not no_outside
    outside_roles = []
    for d, members in hs.items():
        a, b = birth_clock[d], deal_clock[d]
        s.add(a >= 0, z3.Or(z3.And(a == 0, b == 0), b > a if dealing == "later" else b == a + 1))
        for i in members:
            fresh[i, d] = z3.Bool(f"f{i}_{d}")
            recv[i, d] = z3.Bool(f"s{i}_{d}")
            take[i, d] = z3.Not(z3.Or(fresh[i, d], recv[i, d]))
            s.add(z3.Not(z3.And(fresh[i, d], recv[i, d])))
            s.add(z3.Implies(fresh[i, d], times[i] == a),
                  z3.Implies(recv[i, d], times[i] == b),
                  z3.Implies(take[i, d], times[i] > b))
        firsts = [fresh[i, d] for i in members]
        seconds = [recv[i, d] for i in members]
        if outside_allowed:
            firsts.append(z3.Bool(f"first_out_{d}"))
            seconds.append(z3.Bool(f"second_out_{d}"))
            outside_roles.extend((firsts[-1], seconds[-1]))
        if len(members) == 1:
            i = members[0]
            loose = z3.Bool(f"loose_{d}")
            seconds.append(loose)
            s.add(z3.Implies(loose, z3.And(fresh[i, d], times[i] == final, b == a + 1)))
        s.add(exactly(firsts, 1), exactly(seconds, 1))

    if max_outside_roles is not None:
        s.add(at_most(outside_roles, max_outside_roles))
    parents = {}
    start = [t == 0 for t in times]
    for i, law in enumerate(laws):
        receivers = [recv[i, d] for d in law]
        takers = [take[i, d] for d in law]
        sources = [fresh[i, d] for d in law]
        s.add(z3.Implies(start[i], at_most(takers, 0)),
              z3.Implies(z3.Not(start[i]), z3.And(z3.Or(receivers), at_most(takers, takes))))
        if len(law) < 3:
            s.add(start[i])
        elif len(law) > 3:
            s.add(z3.Implies(z3.Not(start[i]), exactly(sources, floor)))
        elif floor:
            s.add(z3.Implies(z3.Not(start[i]), z3.Or(sources)))
        if same_parent_round:
            for d, e in combinations(law, 2):
                s.add(z3.Implies(z3.And(z3.Not(start[i]), recv[i, d], recv[i, e]),
                                 birth_clock[d] == birth_clock[e]))
        for p in {w for d in law for w in hs[d]} - {i}:
            shared = set(law) & set(laws[p])
            supplied = [z3.And(recv[i, d], fresh[p, d]) for d in sorted(shared)]
            parents[i, p] = z3.Or(supplied)
            s.add(z3.Implies(z3.Not(start[i]), at_most(supplied, 1)))
            s.add(z3.Implies(parents[i, p], z3.Not(z3.Or([take[i, d] for d in sorted(shared)]))))

    if census:
        s.add(at_most(start, 5))
        for i, law in enumerate(laws):
            known_loose = [z3.And(fresh[i, d], z3.Or([z3.And(recv[w, d], z3.Not(start[w]))
                           for w in hs[d] if w != i])) for d in law]
            s.add(z3.Implies(start[i], at_most(known_loose, 2)))
        for i, j in combinations(range(n), 2):
            if len(set(laws[i]).intersection(laws[j])) > 2:
                s.add(z3.Not(z3.And(start[i], start[j])))
        if whole:
            s.add(at_most([z3.Or([start[w] for w in members]) for members in hs.values()], 12))

    if whole:
        for i, law in enumerate(laws):
            meeting_holders = {}
            for w in range(n):
                if w == i:
                    continue
                # An older w can witness a candidate only if every parent
                # meets it and w is a different knot from each parent.
                bad_parents = [condition for (k, p), condition in parents.items()
                               if k == i and (p == w or set(laws[w]).isdisjoint(laws[p]))]
                meeting_holders[w] = z3.And(times[w] < times[i], z3.Not(z3.Or(bad_parents)))
            possible = []
            for d, members in hs.items():
                held_by_parent = z3.Or([parents[i, w] for w in members if (i, w) in parents])
                witness = z3.Or([meeting_holders[w] for w in members if w != i])
                candidate = z3.And(deal_clock[d] < times[i], z3.Not(held_by_parent), witness)
                possible.append(candidate)
                if d in law:
                    s.add(z3.Implies(take[i, d], candidate))
            s.add(z3.Implies(z3.And(z3.Not(start[i]), z3.Or(possible)), z3.Or([take[i, d] for d in law])))
    if certificate:
        for i, t in enumerate(certificate["rounds"]):
            s.add(times[i] == t)
        for d, members in hs.items():
            f = certificate["first"][str(d)]
            r = certificate["second"][str(d)]
            for i in members:
                s.add(fresh[i, d] == (i == f), recv[i, d] == (i == r))
            if f == OUTSIDE or r == OUTSIDE:
                if not outside_allowed:
                    s.add(False)
                if f == OUTSIDE:
                    s.add(z3.Bool(f"first_out_{d}"))
                if r == OUTSIDE:
                    s.add(z3.Bool(f"second_out_{d}"))
            if r == LOOSE:
                s.add(z3.Bool(f"loose_{d}") if len(members) == 1 else False)
    return s, times, fresh, recv


def solve(laws, *, timeout=45, **options):
    start = perf_counter()
    s, times, fresh, recv = make_problem(laws, timeout=timeout, **options)
    status = s.check()
    result = {}
    if status == z3.unknown and s.reason_unknown() == "timeout":
        result["before_last_birth_constraints"] = {"status": "unknown", "reason": s.reason_unknown(),
                                                  "seconds": round(perf_counter() - start, 3)}
        # At the last target birth, another target holder of a fresh distinction
        # would have to be strictly later. With three target holders, even its
        # second holder needs a strictly later target taker. A tie of start
        # knots is possible, which is why the last knot must be born.
        hs = holders_of(laws)
        last = z3.Int("last_read")
        if any(len(members) >= 3 for members in hs.values()):
            # At most two start knots can hold any one distinction.
            s.add(last > 0)
        # Every birth receives at least one distinction. Among a last birth's
        # received distinctions there must be one held by at most two target
        # knots. This disjunction combines the individual implications below.
        eligible = [times[i] == last for i, law in enumerate(laws) if any(len(hs[d]) <= 2 for d in law)]
        s.add(z3.Implies(last > 0, z3.Or(eligible)))
        for i, law in enumerate(laws):
            last_birth = z3.And(times[i] > 0, times[i] == last)
            for d in law:
                if len(hs[d]) >= 2:
                    s.add(z3.Implies(last_birth, z3.Not(fresh[i, d])))
                if len(hs[d]) >= 3:
                    s.add(z3.Implies(last_birth, z3.Not(recv[i, d])))
        status = s.check()
    result.update(status=str(status), seconds=round(perf_counter() - start, 3))
    if status == z3.unknown:
        result["reason"] = s.reason_unknown()
    if status == z3.sat:
        m = s.model()
        true = lambda b: z3.is_true(m.eval(b, model_completion=True))
        first, second = {}, {}
        for d, members in holders_of(laws).items():
            first[d] = next((i for i in members if true(fresh[i, d])), OUTSIDE)
            missing = LOOSE if len(members) == 1 and true(z3.Bool(f"loose_{d}")) else OUTSIDE
            second[d] = next((i for i in members if true(recv[i, d])), missing)
        rounds = [m.eval(t).as_long() for t in times]
        errors = check_certificate(laws, rounds, first, second,
                                   **{k: v for k, v in options.items() if k != "certificate"})
        if errors:
            raise AssertionError(errors)
        result["certificate"] = {"rounds": rounds, "first": first, "second": second}
    return result


def read_study_witness(row):
    """Verify all stored incidence roles and outside flags before converting IDs."""
    name = row["stage"].removeprefix("L16-").removeprefix("C")
    laws = target(name)
    hs = holders_of(laws)
    role = {tuple(map(int, key.split(":"))): value for key, value in row["roles"].items()}
    assert set(role) == {(i, d) for i, law in enumerate(laws) for d in law}
    assert set(role.values()) <= {1, 2, 3}
    assert set(row["outside"]) == {str(d) for d in hs}
    first, second = {}, {}
    for d, members in hs.items():
        flags = row["outside"][str(d)]
        for index, mapping in enumerate((first, second)):
            inside = [i for i in members if role[i, d] == index + 1]
            assert len(inside) + flags[index] == 1
            mapping[d] = inside[0] if inside else OUTSIDE
    assert row["outside roles in the solution found"] == sum(
        v == OUTSIDE for mapping in (first, second) for v in mapping.values())
    options = {"floor": int(row["floor"][-1]), "takes": row["takes per birth"],
               "dealing": "later" if row["dealing"].startswith("any") else "next"}
    errors = check_certificate(laws, row["rounds_of"], first, second, **options)
    assert not errors, (name, options, errors)
    mixed_parents = []
    for i, law in enumerate(laws):
        parents = [first[d] for d in law if second[d] == i and first[d] >= 0]
        rounds = [row["rounds_of"][p] for p in parents]
        if row["rounds_of"][i] > 0 and len(set(rounds)) > 1:
            mixed_parents.append({"knot": i, "parent_knots": parents, "parent_birth_rounds": rounds})
    return {"target": name, **options, "outside_roles": row["outside roles in the solution found"],
            "joins_with_visible_parents_made_in_different_rounds": mixed_parents}


def dump(filename, data):
    path = HERE / filename
    pending = path.with_name(path.stem + ".pending.json")
    pending.write_text(json.dumps(data, indent=1) + "\n")
    pending.replace(path)


def focused_checks(timeout):
    # Keep the knot indices and distinction names small enough to replay by hand.
    # Every negative fixes the displayed roles. It need not exclude all other
    # possible histories for the same list of knots.
    examples = [
        ("two same-round births take the same distinction", [(0, 1, 2), (2, 3), (3,), (0, 3, 4), (1, 3, 5)],
         [0, 0, 0, 1, 1], [0, 0, 0, 1, 3, 4], [3, 4, 1, 2, LOOSE, LOOSE], True, True),
        ("each parent has a meeting holder but no single holder meets both",
         [(0, 2), (1, 3), (2, 4), (3, 4), (0, 1, 4)], [0, 0, 0, 0, 1],
         [0, 1, 0, 1, 2], [4, 4, 2, 3, 3], True, False),
        ("the same take with outside meeting holders available",
         [(0, 2), (1, 3), (2, 4), (3, 4), (0, 1, 4)], [0, 0, 0, 0, 1],
         [0, 1, 0, 1, 2], [4, 4, 2, 3, 3], False, True),
        ("birth misses an available take", [(0, 1), (1, 2), (2,), (0, 3, 4)], [0, 0, 0, 1],
         [0, 0, 1, 3, 3], [3, 1, 2, LOOSE, LOOSE], True, False),
        ("same roles with the whole-stage candidate test omitted",
         [(0, 1), (1, 2), (2,), (0, 3, 4)], [0, 0, 0, 1],
         [0, 0, 1, 3, 3], [3, 1, 2, LOOSE, LOOSE], False, True),
        ("two shared distinctions between start knots", [(0, 1, 2), (0, 1, 3)], [0, 0],
         [0, 0, 0, 1], [1, 1, LOOSE, LOOSE], True, True),
        ("take with a born first holder and outside second holder in the immediately following round",
         [(0, 1), (0, 2, 3), (2, 4, 5)], [0, 1, 2], [0, 0, 1, 1, OUTSIDE, 2],
         [1, OUTSIDE, OUTSIDE, OUTSIDE, 2, LOOSE], False, False),
        ("the same outside roles with the take one round later",
         [(0, 1), (0, 2, 3), (2, 4, 5)], [0, 1, 3], [0, 0, 1, 1, OUTSIDE, 2],
         [1, OUTSIDE, OUTSIDE, OUTSIDE, 2, LOOSE], False, True),
    ]
    output = []
    for label, laws, rounds, first, second, whole, allowed in examples:
        cert = {"rounds": rounds, "first": {str(d): f for d, f in enumerate(first)},
                "second": {str(d): s for d, s in enumerate(second)}}
        errors = check_certificate(laws, **cert, whole=whole)
        result = solve(laws, timeout=timeout, whole=whole, certificate=cert)
        assert (not errors) == allowed and result["status"] == ("sat" if allowed else "unsat"), (label, errors, result)
        output.append({"case": label, "whole": whole, "laws": laws, "certificate": cert, "violations": errors,
                       "fixed_solver_result": result["status"]})
    return output


def diagnostics(timeout):
    raw = json.loads((HERE.parent / "out/probes.json").read_text())
    admitted = [r for r in raw if r["result"] == "sat"]
    same_round = []
    for row in admitted:
        if not row["dealing"].startswith("any"):
            continue
        info = read_study_witness(row)
        options = {"floor": info["floor"], "takes": info["takes"], "dealing": "later", "same_parent_round": True}
        result = solve(target(info["target"]), timeout=timeout, **options)
        same_round.append({"target": info["target"], **options, **result})
    minima = []
    for row in admitted:
        if not (row.get("with no outside role") == "unsat" and row["dealing"] == "next round"
                and row["floor"] == "FLOOR0" and row["takes per birth"] == 2):
            continue
        info = read_study_witness(row)
        name = info["target"]
        for cap in range(info["outside_roles"] + 1):
            result = solve(target(name), floor=0, takes=2, dealing="next", max_outside_roles=cap, timeout=timeout)
            minima.append({"target": name, "max_outside_roles": cap, **result})
            if result["status"] == "sat":
                break
    evidence = {"fixed_examples": focused_checks(timeout), "same_parent_birth_round_added": same_round,
                "next_round_two_takes_outside_bounds": minima}
    dump("history_diagnostics.json", evidence)
    print("Fixed examples, parent-round checks and outside bounds:", len(evidence["fixed_examples"]),
          len(same_round), len(minima))


def compare_runs():
    def read(path):
        return json.loads(path.read_text())
    def name(row):
        return row["stage"].removeprefix("L16-").removeprefix("C")
    reg = read(HERE / "history_registered.json")
    reg_source = read(HERE.parent / "out/targets.json")
    reg_local = {(r["target"], r["floor"], r["whole"], r["census"]): r["status"] for r in reg}
    reg_ref = {(name(r), int(r["floor"][-1]), r["mode"] == "whole", r["census starts"]): r["result"]
               for r in reg_source}
    assert len(reg) == len(reg_local) == len(reg_source) == len(reg_ref) == 152
    probes = read(HERE / "history_probes.json")
    expected = {}
    for row in read(HERE.parent / "out/probes.json"):
        k = name(row), int(row["floor"][-1]), row["takes per birth"], ("later" if row["dealing"].startswith("any") else "next")
        assert (*k, False) not in expected
        expected[*k, False] = row["result"]
        if "with no outside role" in row:
            expected[*k, True] = row["with no outside role"]
    observed = {(r["target"], r["floor"], r["takes"], r["dealing"], r["no_outside"]): r["status"] for r in probes}
    assert len(observed) == len(probes) == len(expected) == 149
    assert reg_local.keys() == reg_ref.keys() and observed.keys() == expected.keys()
    differences = [list(k) + [reg_ref[k], v] for k, v in reg_local.items() if reg_ref[k] != v]
    differences.extend(list(k) + [expected[k], v] for k, v in observed.items() if expected[k] != v)
    for row in probes:
        if row["status"] == "sat":
            config = {k: row[k] for k in ("floor", "takes", "dealing", "no_outside")}
            assert not check_certificate(target(row["target"]), **row["certificate"], **config)
    evidence = {"registered_status_counts": dict(Counter(reg_local.values())),
                "probes_all": dict(Counter(r["status"] for r in probes if not r["no_outside"])),
                "probes_supplementary_no_outside_roles": dict(Counter(r["status"] for r in probes if r["no_outside"])),
                "stored_positive_certificates_checked": read(HERE / "history_stored_witnesses.json")["checked"],
                "new_positive_certificates_checked": sum(r["status"] == "sat" for r in probes),
                "disagreements_with_stored_results": differences,
                "used_last_birth_constraints": [{k: v for k, v in r.items() if k != "certificate"}
                                                for r in reg + probes if "before_last_birth_constraints" in r]}
    dump("history_summary.json", evidence)
    print(json.dumps(evidence))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["single", "stored", "registered", "probes", "diagnostics", "compare"])
    parser.add_argument("--target", default="0000", choices=TARGETS)
    parser.add_argument("--timeout", type=float, default=45)
    parser.add_argument("--floor", type=int, choices=(0, 1), default=0)
    parser.add_argument("--takes", type=int, choices=(1, 2), default=1)
    parser.add_argument("--dealing", choices=("next", "later"), default="next")
    parser.add_argument("--whole", action="store_true")
    parser.add_argument("--census", action="store_true")
    parser.add_argument("--no-outside", action="store_true")
    parser.add_argument("--fresh", action="store_true", help="recompute all requested rows")
    parser.add_argument("--same-parent-round", action="store_true")
    args = parser.parse_args()
    if args.command == "single":
        print(json.dumps(solve(target(args.target), timeout=args.timeout, floor=args.floor, takes=args.takes,
                               dealing=args.dealing, whole=args.whole, census=args.census,
                               no_outside=args.no_outside, same_parent_round=args.same_parent_round)))
        return
    if args.command == "diagnostics":
        diagnostics(args.timeout)
        return
    if args.command == "compare":
        compare_runs()
        return
    if args.command == "stored":
        probes = json.loads((HERE.parent / "out/probes.json").read_text())
        checked = [read_study_witness(row) for row in probes if row["result"] == "sat"]
        dump("history_stored_witnesses.json", {"checked": len(checked), "certificates": checked})
        print(f"Checked {len(checked)} stored certificates.")
        return
    filename = f"history_{args.command}.json"
    path = HERE / filename
    existing = json.loads(path.read_text()) if path.exists() and not args.fresh else []
    def key(row):
        return tuple(row.get(k) for k in ("target", "floor", "takes", "dealing", "whole", "census", "no_outside"))
    results = {key(r): r for r in existing}
    def evaluate(name, config):
        row = {"target": name, **config}
        k = key(row)
        if k not in results or results[k]["status"] == "unknown":
            row.update(solve(target(name), timeout=args.timeout, **config))
            results[k] = row
            dump(filename, list(results.values()))
            print(name, config, row["status"], row["seconds"], flush=True)
        return results[k]
    if args.command == "registered":
        for floor, whole, census, name in product((0, 1), (False, True), (False, True), TARGETS):
            evaluate(name, {"floor": floor, "takes": 1, "dealing": "next", "whole": whole, "census": census})
    else:
        for floor, (takes, dealing), name in product((0, 1), ((1, "later"), (2, "next"), (2, "later")), TARGETS):
            config = {"floor": floor, "takes": takes, "dealing": dealing, "no_outside": False}
            row = evaluate(name, config)
            if row["status"] == "sat":
                evaluate(name, {**config, "no_outside": True})
    print(Counter(row["status"] for row in results.values()))


if __name__ == "__main__":
    main()
