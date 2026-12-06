"""Independent check of the frozen historical proper-subhistory certificate."""

import gzip
import hashlib
import itertools
import json
from pathlib import Path

from pysat.solvers import Glucose4


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "research/GROWN-RECURSION-20261205-001L/next_source/source.json.gz"
CERT = Path(__file__).resolve().parents[1] / "grading/calibration.json.gz"
PARTS = ((18, 25, 48, 69), (4, 7, 8, 12, 13, 15, 22, 24, 28, 29, 33, 35, 36, 37, 38, 41, 45, 47, 55, 58, 61, 62, 65))
OUTPUTS = (33, 40)
MEASURED = (39, 48, 9, 19)


def bit_word(assignment, names):
    return "".join(str((assignment >> n) & 1) for n in names)


def satisfies(assignment, roster):
    return all(len(set(bit_word(assignment, knot))) == 2 for knot in roster)


def assumptions(names, word):
    return [name + 1 if bit == "1" else -(name + 1) for name, bit in zip(names, word, strict=True)]


def clauses(roster):
    return [cl for knot in roster for cl in ([n + 1 for n in knot], [-(n + 1) for n in knot])]


def table(solver, names, pinned=()):
    return {"".join(bits) for bits in itertools.product("01", repeat=len(names))
            if solver.solve(assumptions=[*pinned, *assumptions(names, bits)])}


def faithful(roster):
    written = {tuple(sorted(knot)) for knot in roster}
    names = sorted(set().union(*map(set, roster)))
    with Glucose4(bootstrap_with=clauses(roster)) as solver:
        for triple in itertools.combinations(names, 3):
            # NAE is invariant under simultaneous reversal, so four queries cover all eight.
            for suffix in ("00", "01", "10", "11"):
                word = "0" + suffix
                assert solver.solve(assumptions=assumptions(triple, word)) == (
                    triple not in written or word != "000"
                ), (triple, word)


def covered(pair, roster):
    return any(set(pair).issubset(knot) for knot in roster)


def replay_part(base, events, retained, output, originals):
    local = base.copy()
    names = set()
    links = {age: set() for age in retained}
    earliest = next(e["birth"] for e in events if output in e["knot"])
    assert earliest in retained
    for age in retained:
        e = events[age - 1]
        pair, third, knot = e["held_pair"], e["third"], e["knot"]
        assert e["birth"] == age and covered(pair, local)
        actual_previous = base + [item["knot"] for item in events[:age - 1]]
        assert any(third in old for old in actual_previous) == any(third in old for old in local)
        # Every named grown distinction must also have its actual introduction in the part.
        for name in set(knot) - originals:
            assert next(prior["birth"] for prior in events if name in prior["knot"]) in retained
        for earlier in retained:
            if earlier >= age:
                break
            other = events[earlier - 1]["knot"]
            shares_grown = bool((set(knot) & set(other)) - originals)
            is_donor = not covered(pair, base) and set(pair).issubset(other)
            if shares_grown or is_donor:
                links[age].add(earlier)
                links[earlier].add(age)
        local.append(knot)
        names.update(knot)
        faithful(local)
    reached = {earliest}
    while True:
        enlarged = reached.union(*(links[age] for age in reached))
        if enlarged == reached:
            break
        reached = enlarged
    assert reached == set(retained)
    return names


def first_paid_failure(base, events, omitted):
    kept = base.copy()
    for index, e in enumerate(events):
        if e["birth"] in omitted:
            continue
        if not covered(e["held_pair"], kept):
            return e["birth"], "payer"
        was_old = any(e["third"] in knot for knot in base + [e["knot"] for e in events[:index]])
        if any(e["third"] in knot for knot in kept) != was_old:
            return e["birth"], "third type"
        kept.append(e["knot"])
    return None


def aligned_background(rosters, names, max_name):
    # First four copies are the physical prefix constrained to its four output choices.
    # Last two are the respective literal withdrawals, each retaining the upper law.
    per_copy = []
    for index, roster in enumerate(rosters):
        literals = clauses(roster)
        if index < 4:
            literals.extend([[lit] for lit in assumptions(OUTPUTS, format(index, "02b"))])
        if index in (0, 4, 5):
            literals.extend([[lit] for lit in assumptions(MEASURED, "0011")])
        per_copy.append(literals)
    width = max_name + 1
    with Glucose4() as solver:
        for index, literals in enumerate(per_copy):
            offset = index * width
            for clause in literals:
                solver.add_clause([literal + offset if literal > 0 else literal - offset for literal in clause])
            if index:
                for name in names:
                    a = name + 1
                    b = offset + a
                    solver.add_clause([-a, b])
                    solver.add_clause([a, -b])
        return solver.solve()


def main():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == "2d3ec4963beb199f6155d9306bea94b9686727fe66b4f5250729b415778dab6b"
    with gzip.open(SOURCE, "rt") as stream:
        origin = json.load(stream)["origin"]
    base, events = origin["base"], origin["events"]
    originals = set(origin["original_basis"])
    assert len(events) == 80 and origin["axes"] == list(MEASURED)
    before = base + [e["knot"] for e in events[:-1]]
    closing = events[-1]["knot"]
    assert closing == [33, 40, 48] and events[-1]["held_pair"] == [33, 48]
    after = before + [closing]
    assert after == origin["stage"]
    # Check all the historical physical payer donors independently, including 38 and 69.
    for age, e in enumerate(events, 1):
        actual = base + [x["knot"] for x in events[:age - 1]]
        assert e["payer_roster_indices"] == [i for i, k in enumerate(actual) if set(e["held_pair"]) <= set(k)]
    part_names = [replay_part(base, events, part, out, originals) for part, out in zip(PARTS, OUTPUTS)]
    first, second = part_names
    assert set(PARTS[0]).isdisjoint(PARTS[1]) and first & second == {24}
    assert not any((set(knot) & (first - originals)) and (set(knot) & (second - originals)) for knot in before)
    interface = sorted((first & second) | (set(MEASURED) - first - second) | (set(closing) - set(OUTPUTS)))
    assert interface == [24, 39, 48]
    around_74 = events[73]
    assert around_74["knot"] == [15, 21, 48] and around_74["payer_roster_indices"] == [len(base) + 38 - 1]
    assert set(events[37]["knot"]) & (second - originals) == {34}
    assert 69 in PARTS[0] and 38 in PARTS[1] and 74 not in set().union(*PARTS)
    cuts = [base + [e["knot"] for e in events if e["birth"] not in part] for part in PARTS]
    assert [first_paid_failure(base, events, part) for part in PARTS] == [(27, "payer"), (10, "third type")]

    # Verify the producer's actual assignments by direct evaluation of every NAE clause.
    with gzip.open(CERT, "rt") as stream:
        reported = json.load(stream)["evidence"]["calibrations"][2]
    witness = reported["part_search"]["primary_output_binding"]["pair_searches"][0]["witness"]
    assert [tuple(part) for part in witness["parts"]] == list(PARTS)
    found = witness["aligned_output_join"]
    for pair, row in found["before_witnesses_by_output"].items():
        value = int(row["full_state_hex"], 16)
        assert satisfies(value, before) and bit_word(value, interface) == "100"
        assert bit_word(value, OUTPUTS) == pair and bit_word(value, MEASURED) == row["measured_word"]
        assert satisfies(value, after) == (pair != "00")
        if pair == "00":
            assert bit_word(value, MEASURED) == "0011"
    for cut, row in zip(cuts, found["withdrawal_witnesses_at_same_interface"], strict=True):
        value = int(row["full_state_hex"], 16)
        assert satisfies(value, cut) and bit_word(value, interface) == "100" and bit_word(value, MEASURED) == "0011"
        reverse = int(row["complement_hex"], 16)
        assert satisfies(reverse, cut) and bit_word(reverse, interface) == "011" and bit_word(reverse, MEASURED) == "1100"
    # Independently project both sides at fixed anchors and inspect both full erasures.
    for sign, boundary, lost in ((0, "100", "0011"), (1, "011", "1100")):
        pins = assumptions(interface, boundary)
        with Glucose4(bootstrap_with=clauses(before)) as pre, Glucose4(bootstrap_with=clauses(after)) as post:
            assert table(pre, OUTPUTS, pins) == {"00", "01", "10", "11"}
            assert table(post, OUTPUTS, pins) == {"00", "01", "10", "11"} - {str(sign) * 2}
            assert pre.solve(assumptions=pins + assumptions(MEASURED, lost))
            assert not post.solve(assumptions=pins + assumptions(MEASURED, lost))
        for cut in cuts:
            with Glucose4(bootstrap_with=clauses(cut)) as solver:
                assert solver.solve(assumptions=pins + assumptions(MEASURED, lost))
    all_names = set().union(*map(set, after))
    six = [before] * 4 + cuts
    assert aligned_background(six, interface, max(all_names))
    assert not aligned_background(six, set(interface) | originals, max(all_names))
    assert not aligned_background(six, set(interface) | (all_names - first - second), max(all_names))
    print("Historical 80: both parts separately pay their original pairs, preserve third status, connect to "
          "their outputs, and pass every triple on 4 + 23 physical prefixes. No earlier actual knot spans their grown names.")
    print("For (24,39,48)=100 and 011, full physical projections onto (33,40) have 4 then 3 settings, "
          "and both literal withdrawals recover the aligned measured word. All six supplied states pass direct evaluation.")
    print("The omitted birth 74 used an earlier donor in the second part and a grown name from the first. "
          "Paid withdrawals first fail at 27 and 10. All-original and all-ambient alignment fail for these selected parts.")


if __name__ == "__main__":
    main()
