"""Check unused-candidate comparisons directly on written not-all-equal knots."""

import argparse
import json
import pathlib
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations

from pysat.solvers import Solver

OLD = pathlib.Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001"
sys.path[:0] = [str(OLD / "referee"), str(OLD / "finite")]
from reader import read_knots  # noqa: E402
from replay import Trace, selected  # noqa: E402


def raw_makers(raw, old):
    rows = [frozenset(knot) for knot in raw]
    counts = Counter(frozenset(pair) for row in rows for pair in combinations(row, 2))
    hub, = (pair for pair, count in counts.items() if count > 1)
    a, = hub & old
    seeds = {name for row in rows if hub <= row for name in row - hub}
    incident = defaultdict(list)
    for row in rows:
        for name in row:
            incident[name].append(row)

    unused = {}
    for name in incident.keys() - old - seeds - hub:
        occurrences = incident[name]
        if len(occurrences) == 1 and a in occurrences[0]:
            private, = occurrences[0] - {a, name}
            assert len(incident[private]) == 2
            claim, = (row for row in incident[private] if a not in row)
            unused[name] = claim - {private}
    return a, seeds, set(incident), unused


def ledger_makers(trace, raw, old):
    written = set(raw)
    spent = {name for birth in trace.birth.values() if birth.knots[0] in written
             for name in birth.knots[0][:2]}
    return {trace.name(block): frozenset(birth.knots[0][:2]) for block, birth in trace.birth.items()
            if birth.knots[1] in written and trace.name(block) not in old | spent}


def compare(raw, old, h, core):
    a, seeds, names, makers = raw_makers(raw, old)
    assert len(seeds) == core
    read = read_knots(raw, seed_count=core)
    assert len(read.assignments) == 1
    all_partners = {other for pair in read.pairs if h in pair for other in pair - {h}}
    goals = {target for inputs in makers.values() for target in inputs}
    clause_set = [tuple(sign * n for n in row) for row in raw for sign in (-1, 1)]
    with Solver(name="minisat22", bootstrap_with=clause_set) as solver:
        def solve(assumptions):
            return solver.solve(assumptions=assumptions)

        probes = {}
        for target in goals:
            result = []
            for sign in (-1, 1):
                context = sorted(sign * (n if n != a else -a) for n in old)
                allowed = [solve([*context, sign * letter * target]) for letter in (-1, 1)]
                witnesses = set()
                if all(allowed):
                    for probe in names - old - {target}:
                        positive = [*context, sign * probe]
                        if not solve([*positive, -sign * target]) and solve(positive):
                            witnesses.add(probe)
                result.append((allowed, witnesses))
            assert result[0] == result[1]
            (same, opposite), hits = result[0]
            probes[target] = {"opposite_a_possible": opposite, "equal_a_possible": same,
                              "starting_thirds": sorted(hits & seeds), "any_name": sorted(hits)}

    pairs = list(combinations(sorted(makers), 2))
    results = {}
    for scope in ("starting_thirds", "any_name"):
        alone = {r: sorted(i for i in inputs if probes[i][scope]) for r, inputs in makers.items()}
        details = []
        best = set(makers) if pairs else set()
        false_matches = set()
        for c, v in pairs:
            shared = makers[c] & makers[v]
            left, right = (sorted(set(alone[r]) - shared) for r in (c, v))
            passing = {r for r, tested in ((c, left), (v, right)) if tested}
            false_matches.update(passing - all_partners)
            if len(passing) == 1:
                best.difference_update({c, v} - passing)
                pair_choice = next(iter(passing))
                outcome = "right" if pair_choice in all_partners else "wrong"
            else:
                best.difference_update({c, v})
                pair_choice = None
                outcome = "tie" if passing else "no_choice"
            details.append({"candidates": [c, v], "shared_inputs": sorted(shared),
                            "passing_inputs": {c: left, v: right}, "choice": pair_choice, "outcome": outcome})
        assert len(best) <= 1
        choice = next(iter(best), None)
        results[scope] = {"pairs": details, "choice": choice, "false_matches": sorted(false_matches),
                          "individual_inputs": alone,
                          "exactly_one_input": sorted(r for r, hits in alone.items() if len(hits) == 1)}
    return {"knots": len(raw), "names": len(names), "a": a, "original_thirds": sorted(seeds),
            "h": h, "offered_partners": sorted(all_partners), "unused_makers": makers,
            "input_probes": probes, "counts": results}


def add(raw, knot, core):
    reading = read_knots(raw, seed_count=core)
    old_pair = frozenset(knot[:2])
    assert len(reading.assignments) == 1 and old_pair in reading.pairs, knot
    assert all(knot[-1] not in row for row in raw)
    raw.append(knot)
    reading = read_knots(raw, seed_count=core)
    assert len(reading.assignments) == 1


def add_birth(raw, trace, block, core):
    for knot in trace.birth[block].knots:
        add(raw, knot, core)


def earlier(trace, t):
    tagged = [("H", 1, 0), ("H", t // 2, 0), ("H", t, 0)]
    for p in (1 << k for k in range(t.bit_length() - 1)):
        e, j, x = selected(p)
        tagged.append(x)
        tagged.extend((f"R{e}", p + delta, j - delta * (j // p)) for delta in (1, 2) if delta < p)
    return {trace.a, *(trace.name(block) for block in tagged)}


def annotated(trace, raw, old, h, core):
    result = compare(raw, old, h, core)
    assert result["unused_makers"] == ledger_makers(trace, raw, old)
    tags = {name: block for block, name in trace.names.items()}
    result["candidate_tags_for_verifier"] = {name: tags[name] for name in result["unused_makers"]}
    result["unused_makers"] = {name: sorted(inputs) for name, inputs in result["unused_makers"].items()}
    return result


def renamed(raw, old, h, core, original):
    names = sorted({v for row in raw for v in row})
    shuffled = names[:]
    random.Random(27049).shuffle(shuffled)
    f = dict(zip(names, shuffled, strict=True))
    g = {value: name for name, value in f.items()}
    transported = compare([tuple(f[v] for v in reversed(row)) for row in reversed(raw)],
                          {f[v] for v in old}, f[h], core)
    assert {g[c]: {g[v] for v in ins} for c, ins in transported["unused_makers"].items()} == original["unused_makers"]
    assert sorted(g[v] for v in transported["offered_partners"]) == original["offered_partners"]
    for target, result in transported["input_probes"].items():
        result = dict(result)
        for scope in ("starting_thirds", "any_name"):
            result[scope] = sorted(g[z] for z in result[scope])
        assert result == original["input_probes"][g[target]]


def pair_between(record, scope, left, right):
    both = {left, right}
    match, = (pair for pair in record["counts"][scope]["pairs"] if set(pair["candidates"]) == both)
    return match


def present(core, t):
    trace = Trace(cyclic=core == 5).line(t.bit_length(), off_branch=True)
    e, j, x = selected(t)
    side = ("A", 2, 8)
    advance_from, = (block for block in trace.birth[x].inputs if block[0] in ("A", "B"))
    v = ("V", t, j)
    new = trace.advance(advance_from)
    next_priv = trace.birth[x].knots[0][-1]
    raw = sorted((row for row in trace.raw if max(row) < next_priv), key=max)
    old = earlier(trace, t)
    h, xn, yn, vn, sn, nn = (trace.name(block) for block in (("H", t, 0), x, advance_from, v, side, new))

    add_birth(raw, trace, side, core)
    before_x = annotated(trace, raw, old, h, core)
    add(raw, trace.birth[x].knots[0], core)
    pending_x = annotated(trace, raw, old, h, core)
    add(raw, trace.birth[x].knots[1], core)
    saved = annotated(trace, raw, old, h, core)
    at_saved = raw[:]

    add(raw, trace.birth[new].knots[0], core)
    pending_new = annotated(trace, raw, old, h, core)
    assert set(pending_new["unused_makers"]) == set(saved["unused_makers"])
    assert pending_new["input_probes"] == saved["input_probes"]
    add(raw, trace.birth[new].knots[1], core)
    expanded = annotated(trace, raw, old, h, core)
    assert set(expanded["unused_makers"]) == set(saved["unused_makers"]) | {nn}
    for phase in (saved, pending_new, expanded):
        assert phase["offered_partners"] == [xn]
    assert yn not in pending_x["unused_makers"] and xn not in pending_x["unused_makers"]
    assert nn not in pending_new["unused_makers"]
    assert {trace.birth[block].knots[0][-1] for block in (x, new)}.isdisjoint(expanded["unused_makers"])
    key = trace.name(("A", 1, 5))
    assert expanded["input_probes"][yn]["starting_thirds"] == [key]
    assert pair_between(saved, "starting_thirds", xn, sn)["choice"] == xn
    assert pair_between(saved, "any_name", xn, sn)["choice"] == xn
    for scope in ("starting_thirds", "any_name"):
        assert saved["counts"][scope]["choice"] == xn
        assert pair_between(saved, scope, xn, sn) == pair_between(expanded, scope, xn, sn)
    bolder, = set(expanded["unused_makers"][nn]) - {yn}
    assert key in expanded["input_probes"][bolder]["starting_thirds"]
    small = expanded["counts"]["starting_thirds"]
    broad = expanded["counts"]["any_name"]
    assert small["choice"] == nn and small["exactly_one_input"] == [xn]
    assert small["individual_inputs"][nn] == sorted((bolder, yn))
    assert small["individual_inputs"][xn] == [yn]
    shared_match = pair_between(expanded, "any_name", xn, nn)
    assert shared_match["shared_inputs"] == [yn]
    assert shared_match["passing_inputs"][nn] == [bolder]
    if t == 4:
        ep, _, _ = selected(t // 2)
        terminal = trace.name((f"R{ep}", t, 0))
        assert terminal in expanded["input_probes"][vn]["any_name"]
        assert shared_match["passing_inputs"][xn] == [vn]
        assert broad["choice"] is None and shared_match["outcome"] == "tie"
    else:
        terminal = None
        assert not expanded["input_probes"][vn]["equal_a_possible"]
        assert shared_match["passing_inputs"][xn] == []
        assert broad["choice"] == nn and shared_match["outcome"] == "wrong"
    renamed(raw, old, h, core, compare(raw, old, h, core))
    result = {"T": t, "core": core, "old": sorted(old), "true_product": xn, "saved_rival": sn,
              "new_rival": nn, "arriving_input": yn, "V": vn, "additional_advance_older_input": bolder,
              "initial_A": key, "terminal_R_probe_on_V": terminal,
              "writes": {name: trace.birth[block].knots for name, block in (("A", side), ("X", x), ("additional", new))},
              "before_X": before_x, "X_claim_only": pending_x, "saved": saved,
              "additional_claim_only": pending_new, "additional_finished": expanded, "renaming_checked": True}
    if t == 4:
        result["other_pending_claim"] = partial(trace, at_saved, e, t, j, x, h, old, core)
    return result


def partial(trace, raw, e, t, j, x, h, old, core):
    p, q = ((f"{kind}{e}", t, j) for kind in ("P", "Q"))
    xn, pn, qn = (trace.name(tag) for tag in (x, p, q))
    raw = raw[:]
    add(raw, trace.birth[p].knots[0], core)
    pending_p = annotated(trace, raw, old, h, core)
    add(raw, trace.birth[p].knots[1], core)
    complete_p = annotated(trace, raw, old, h, core)
    claim, finish = trace.birth[q].knots
    assert set(claim[:2]) == {xn, pn}
    add(raw, claim, core)
    pending_q = annotated(trace, raw, old, h, core)
    assert complete_p["offered_partners"] == pending_q["offered_partners"] == [xn]
    assert set(complete_p["unused_makers"]) - set(pending_q["unused_makers"]) == {xn, pn}
    assert {claim[-1], qn}.isdisjoint(pending_q["unused_makers"])
    assert len(pending_q["unused_makers"]) == 1
    assert len(pending_p["unused_makers"]) == 2 and len(complete_p["unused_makers"]) == 3
    assert complete_p["counts"]["any_name"]["choice"] == xn
    assert complete_p["counts"]["any_name"]["false_matches"] == [pn]
    assert complete_p["counts"]["starting_thirds"]["false_matches"] == []
    reading = read_knots(raw, seed_count=core)
    assert frozenset(finish[:2]) in reading.pairs
    assert sum(claim[-1] in knot for knot in raw) == 1
    renamed(raw, old, h, core, compare(raw, old, h, core))
    return {"P_claim": trace.birth[p].knots[0], "P_finish": trace.birth[p].knots[1],
            "Q_claim": claim, "Q_finish_still_offered": finish[:2], "Q_not_made": qn,
            "P_claim_only": pending_p, "P_complete": complete_p, "Q_claim_only": pending_q}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    tests = ((5, 4),) if pilot else [(core, t) for t in (4, 8, 16) for core in (5, 6)]
    print(json.dumps([present(core, t) for core, t in tests], sort_keys=True, separators=(",", ":")))
