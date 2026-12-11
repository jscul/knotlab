"""Read every unused physical output before, during and after the extra advance."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from random import Random

from pysat.solvers import Solver


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CANDIDATE-BINDINGS-20261211-001"))
from extra import Trace, choose, formulas, read_knots, selected


def interpretation(history, seed_count):
    reader = read_knots(history, seed_count=seed_count)
    assert reader.error is None and reader.pairs
    return reader


def chronological_prefix(seed_count, t):
    trace = Trace(cyclic=seed_count == 5).line(t.bit_length(), off_branch=True)
    target = selected(t)[2]
    rival = ("A", 2, 8)
    raw = sorted((row for row in trace.raw if max(row) < trace.name(target) - 1), key=max)
    raw.extend(trace.birth[rival].knots)
    raw.extend(trace.birth[target].knots)
    known = {trace.a, trace.b}
    for i, (c, u, fresh) in enumerate(raw):
        assert {c, u} <= known and fresh not in known
        if i:
            assert frozenset((c, u)) in interpretation(raw[:i], seed_count).pairs
        known.add(fresh)

    def earlier(limit):
        visible = [trace.a, trace.name(("H", 1, 0))]
        for n in range(limit.bit_length() - 1):
            p = 1 << n
            e, j, x = selected(p)
            visible.append(trace.name(x))
            visible.extend(trace.name((f"R{e}", p + i, (j // p) * (p - i))) for i in (1, 2) if i < p)
        return [*visible, trace.name(("H", limit, 0))]

    lists = (earlier(t // 2), earlier(t))
    arriving = trace.birth[target].inputs[1]
    carry = trace.birth[arriving]
    assert carry.mode == "advance"
    old_input = carry.inputs[0]
    assert old_input[0] == arriving[0]
    _, i, j = arriving
    added = (arriving[0], i + 1, j + (3 if arriving[0] == "A" else 9))
    d = max(known) + 1
    writes = [(trace.name(arriving), trace.name(old_input), d), (d, trace.a, d + 1)]
    return trace, raw, lists, target, rival, added, writes


def physical_candidates(rows, old):
    knots = {frozenset(row) for row in rows}
    assert len(knots) == len(rows)
    pairs = Counter(frozenset(pair) for row in knots for pair in combinations(row, 2))
    common, = (pair for pair, n in pairs.items() if n > 1)
    thirds = {name for row in knots if common <= row for name in row - common}
    a, = common & old
    incident = defaultdict(set)
    for row in knots:
        for name in row:
            incident[name].add(row)
    uses = {}
    for name, held in incident.items():
        if name in old or name in thirds or name in common or len(held) != 1:
            continue
        finish, = held
        if a not in finish:
            continue  # The private distinction of an unfinished claim.
        assert len(finish & common) == 1
        d, = finish - {a, name}
        claim, = incident[d] - {finish}
        assert claim.isdisjoint(common)
        uses[name] = {"private": d, "inputs": claim - {d}, "group": (claim - {d}) | {a, name}}
    return a, thirds, set(incident), uses


def writer_candidates(history, old, a, seed_count):
    """Only this independent control has the physical write order."""
    finished = {fresh for c, u, fresh in history[seed_count:] if a in (c, u)}
    spent = {name for c, u, _ in history[seed_count:] if a not in (c, u) for name in (c, u)}
    return finished - spent - old


def both_signs(old, a, targets, names, possible):
    out = {name: {} for name in targets}
    for a_bit in (0, 1):
        sign = 1 - 2 * a_bit
        context = [sign * (n if n != a else -n) for n in old]
        assert possible(context)
        feasible = {z for z in names - old if possible([*context, sign * z])}
        for name in targets:
            open_to = [bit for bit in (0, 1) if possible([*context, name if bit else -name])]
            hits = set()
            if len(open_to) == 2:
                for extra in feasible - {name}:
                    if not possible([*context, sign * extra, -sign * name]):
                        hits.add(extra)
            out[name][a_bit] = {"values": open_to, "witnesses": hits}
    for tests in out.values():
        assert tests[0]["values"] == sorted(1 - bit for bit in tests[1]["values"])
        assert tests[0]["witnesses"] == tests[1]["witnesses"]
    return out


def signed_query(solver):
    @lru_cache(maxsize=None)
    def query(lits):
        return solver.solve(assumptions=list(lits))

    def possible(lits):
        return query(tuple(sorted(set(lits))))

    return possible


def passing_inputs(witnesses, allowed, names):
    return {name: sorted(w) for name in allowed if (w := witnesses[name][0]["witnesses"] & names)}


def passes_for_pair(sides, makers, witnesses, names):
    left, right = sides
    shared = makers[left]["inputs"] & makers[right]["inputs"]
    return {candidate: passing for candidate in sides
            if (passing := passing_inputs(witnesses, makers[candidate]["inputs"] - shared, names))}


def outcome(passing, eligible):
    if not passing:
        return "no passing side"
    if len(passing) > 1:
        return "tie"
    candidate, = passing
    return "right" if candidate in eligible else "wrong"


def analyze(rows, old, h, seed_count):
    a, thirds, names, makers = physical_candidates(rows, old)
    assert len(thirds) == seed_count
    actual = interpretation(rows, seed_count)
    assert len(actual.assignments) == 1
    eligible = {x for x in makers if frozenset((x, h)) in actual.pairs}
    targets = targets_for(makers)
    with Solver(name="glucose4", bootstrap_with=formulas(rows)) as solver:
        possible = signed_query(solver)
        witnesses = both_signs(old, a, targets, names, possible)
        scans = {}
        for label, available in (("original thirds", thirds), ("all names", names)):
            unilateral = {name: passing_inputs(witnesses, data["inputs"], available) for name, data in makers.items()}
            pairs = []
            unbeaten = set(makers)
            false_matches = set()
            for pair in combinations(sorted(makers), 2):
                passing = passes_for_pair(pair, makers, witnesses, available)
                frozen = choose(old, {n: makers[n]["group"] for n in pair[::-1]}, available, possible)
                assert passing == frozen, (pair, passing, frozen)
                false_matches.update(set(passing) - eligible)
                pairs.append({"candidates": pair, "shared_inputs": sorted(makers[pair[0]]["inputs"] & makers[pair[1]]["inputs"]),
                              "eligible_in_pair": sorted(eligible.intersection(pair)),
                              "passing_inputs_and_witnesses": passing, "false_matches": sorted(set(passing) - eligible),
                              "outcome": outcome(passing, eligible)})
                if len(passing) == 1:
                    unbeaten.difference_update(set(pair) - set(passing))
                else:
                    unbeaten.difference_update(pair)
            overall = ("no candidates" if not makers else "single candidate" if len(makers) == 1 else
                       outcome(unbeaten, eligible) if unbeaten else "no clear choice")
            scans[label] = {"pair_comparisons": pairs, "pairwise_false_matches": sorted(false_matches),
                            "sole_passing_side_against_all": sorted(unbeaten) if len(makers) > 1 else [],
                            "pairwise_outcome": overall, "unilateral_passing_inputs": unilateral,
                            "unilateral_successful_input_counts": {name: len(hits) for name, hits in unilateral.items()},
                            "unilateral_outcome": outcome([name for name, hits in unilateral.items() if hits], eligible)}
            if label == "original thirds":
                exact_one = [name for name, hits in unilateral.items() if len(hits) == 1]
                scans[label]["unilateral_exactly_one"] = {"candidates": sorted(exact_one), "outcome": outcome(exact_one, eligible)}
    return a, thirds, names, makers, eligible, witnesses, scans


def renamed_check(history, old, h, seed_count, analysis, seed):
    a0, thirds0, names0, makers0, eligible0, witnesses0, _ = analysis
    names = sorted(names0)
    renamed = names.copy()
    rng = Random(seed)
    rng.shuffle(renamed)
    change = dict(zip(names, renamed, strict=True))

    def mapped(values):
        return {change[name] for name in values}

    raw = [tuple(change[name] for name in row[::-1]) for row in history]
    rng.shuffle(raw)
    a, thirds, names, makers, eligible, witnesses, _ = analyze(raw, mapped(old), change[h], seed_count)
    assert a == change[a0] and thirds == mapped(thirds0) and names == mapped(names0)
    assert eligible == mapped(eligible0)
    assert makers == {change[n]: {"private": change[m["private"]], "inputs": mapped(m["inputs"]),
                                  "group": mapped(m["group"])} for n, m in makers0.items()}
    assert witnesses == {change[n]: {bit: {"values": data["values"], "witnesses": mapped(data["witnesses"])}
                                     for bit, data in signs.items()} for n, signs in witnesses0.items()}


def chronological_roles(trace, added, writes):
    roles = {trace.a: ("common", "a"), trace.b: ("common", "b")}
    if trace.e is not None:
        roles[trace.e] = ("seed", "E")
    for tag, name in trace.names.items():
        birth = trace.birth.get(tag)
        roles[name] = ("completed", tag) if birth is not None else ("seed", tag)
        if birth is not None:
            roles[birth.knots[0][2]] = ("private", tag)
    roles[writes[0][2]] = ("private", added)
    roles[writes[1][2]] = ("completed", added)
    return roles


def run(seed_count, t):
    trace, history, lists, target, rival, added, writes = chronological_prefix(seed_count, t)
    old = set().union(*map(set, lists))
    h = trace.name(("H", t, 0))
    x = trace.name(target)
    y = trace.name(rival)
    roles = chronological_roles(trace, added, writes)
    results = []
    starting_candidates = None
    for step, label in enumerate(("saved choice", "after additional claim", "after additional finish")):
        state = analyze(history, old, h, seed_count)
        a, thirds, names, makers, eligible, witnesses, scans = state
        assert set(makers) == writer_candidates(history, old, a, seed_count)
        assert eligible == {x} and frozenset((h, x)) in interpretation(history, seed_count).pairs
        if step == 0:
            starting_candidates = set(makers)
            assert {x, y} <= starting_candidates
        else:
            assert set(makers) == starting_candidates | ({writes[1][2]} if step == 2 else set())
        if step == 1:
            assert writes[0][2] in names and writes[0][2] not in makers and writes[1][2] not in names
        renamed_check(history, old, h, seed_count, state, 184 + t + seed_count + step)
        interesting = {h, *makers, *targets_for(makers)} | set().union(
            *(data[0]["witnesses"] for data in witnesses.values()))
        results.append({"stage": label, "written_knots": len(history), "existing_names": len(names),
                        "candidates": {n: {"private": m["private"], "inputs": sorted(m["inputs"])}
                                       for n, m in sorted(makers.items())},
                        "eligible_with_H": sorted(eligible),
                        "tested_inputs": {name: {bit: {"values": data["values"], "witnesses": sorted(data["witnesses"])}
                                                       for bit, data in signs.items()} for name, signs in witnesses.items()},
                        "name_roles_for_reading_the_record": {n: roles[n] for n in sorted(interesting)},
                        "scans": scans, "double_sign_and_renaming_match": True})
        if step < len(writes):
            next_knot = writes[step]
            assert frozenset(next_knot[:2]) in interpretation(history, seed_count).pairs
            history.append(next_knot)
    final = interpretation(history, seed_count).assignments[0]
    assert final.signals[writes[1][2]] == added
    assert final.producers[writes[1][2]].action == "advance"
    assert final.producers[writes[1][2]].inputs == writes[0][:2]
    assert results[0]["tested_inputs"] == results[1]["tested_inputs"]
    return {"start": seed_count, "T": t, "earlier_lists": lists, "earlier_output_H": h,
            "original_thirds": sorted(thirds), "additional_writes_in_order": writes,
            "claim_preserves_exact_signed_witnesses": True, "stages": results}


def targets_for(makers):
    return {name for data in makers.values() for name in data["inputs"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--T", type=int, nargs="+", choices=(4, 8, 16), default=(4, 8, 16))
    parser.add_argument("--starts", type=int, nargs="+", choices=(5, 6), default=(5, 6))
    args = parser.parse_args()
    print(json.dumps([run(seed_count, t) for t, seed_count in product(args.T, args.starts)], indent=2))
