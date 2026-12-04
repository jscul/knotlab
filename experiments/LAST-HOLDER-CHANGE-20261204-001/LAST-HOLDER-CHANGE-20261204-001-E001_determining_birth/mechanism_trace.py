"""Replay the archived h0009 twin word and expose its NAE deductions."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.solvers import MinisatGH


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
SELECTION = Path("artifacts") / PRIOR / (PRIOR + "-E001_independent_start") / "growth/selection.json"
MILESTONES = Path("research") / PRIOR / "milestones.json"
OUTPUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "mechanism/concrete_trace.json"
SOURCE_SHA = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
VARIABLE_ORIGINALS = (2, 5, 23)
PIVOT = 40


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def word(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def valid_state(state, knots):
    return all(len(set(word(state, knot))) == 2 for knot in knots)


def law_identity(index, base_count, knots):
    if index < base_count:
        return {"starting_knot_index": index, "knot": knots[index]}
    return {"birth": index - base_count + 1, "knot": knots[index]}


def propagate(knots, assumptions):
    """Only two assigned equal values can force the remaining value."""
    values = dict(assumptions)
    reasons = {}
    while True:
        new = False
        for index, knot in enumerate(knots):
            known = [name for name in knot if name in values]
            if len(known) < 2 or values[known[0]] != values[known[1]]:
                continue
            if len(known) == 3:
                if values[known[2]] == values[known[0]]:
                    return values, reasons, index
                continue
            forced = next(name for name in knot if name not in values)
            values[forced] = 1 - values[known[0]]
            reasons[forced] = (index, known)
            new = True
        if not new:
            return values, reasons, None


def backtrace(knots, base_count, values, reasons, targets):
    pending = list(targets)
    used = set()
    leaves = set()
    while pending:
        name = pending.pop()
        require(name in values, ("unproved requested value", name))
        if name in used:
            continue
        used.add(name)
        if name in reasons:
            pending.extend(reasons[name][1])
        else:
            leaves.add(name)
    steps = [
        {**law_identity(index, base_count, knots),
         "from": [[premise, values[premise]] for premise in premises],
         "forces": [name, values[name]]}
        for name, (index, premises) in reasons.items() if name in used
    ]
    return steps, leaves


def claims_law(record, knots, base_count):
    index = record["starting_knot_index"] if "starting_knot_index" in record else base_count + record["birth"] - 1
    require(knots[index] == record["knot"], ("trace cites a different archived law", record))
    return knots[index]


def replay(steps, assumptions, knots, base_count, *, flip=0):
    """Check only the displayed facts, independently of the full closure."""
    values = dict(assumptions)
    for step in steps:
        knot = claims_law(step, knots, base_count)
        premises = step["from"]
        name, value = step["forces"]
        require(len(premises) == 2 and {name, *(x for x, _ in premises)} == set(knot),
                ("invalid scope of a unit step", step))
        require(premises[0][1] == premises[1][1] == 1 - value and name not in values
                and all(values.get(x) == (bit ^ flip) for x, bit in premises),
                ("a unit step does not follow from displayed facts", step))
        values[name] = value ^ flip
    return values


def clauses(knots):
    for knot in knots:
        raw = [name + 1 for name in knot]
        yield raw
        yield [-v for v in raw]


def pins(values):
    return [(x + 1) if b else -(x + 1) for x, b in values.items()]


def boundary_words(knots, input_values, holder, boundary):
    results = {}
    with MinisatGH(bootstrap_with=list(clauses(knots))) as solver:
        for value in (0, 1):
            assumptions = pins({**input_values, holder: value})
            results[str(value)] = [
                "".join(map(str, bits)) for bits in product((0, 1), repeat=3)
                if solver.solve(assumptions=[*assumptions, *pins(dict(zip(boundary, bits)))])
            ]
    return results


def check_forced_zero(knots, assumptions, boundary, example):
    require(valid_state(example, knots)
            and all((example >> x) & 1 == bit for x, bit in assumptions.items()),
            "the claimed antecedent lacks its archived witness")
    with MinisatGH(bootstrap_with=list(clauses(knots))) as solver:
        for name in boundary:
            require(not solver.solve(assumptions=[*pins(assumptions), name + 1]),
                    ("a contrary boundary value still extends", name))


def fixed_trace(knots, base_count, input_values, holder, excluded_state, boundary):
    available = {**input_values, holder: 1}
    values, reasons, conflict = propagate(knots, available)
    require(conflict is None and all(values.get(name) == 0 for name in boundary),
            "unit propagation did not force the excluded word")
    steps, leaves = backtrace(knots, base_count, values, reasons, boundary)
    used = {name: available[name] for name in sorted(leaves)}
    result = replay(steps, used, knots, base_count)
    require(all(result.get(name) == 0 for name in boundary), "fixed-word trace did not replay")
    check_forced_zero(knots, used, boundary, excluded_state)
    return {"original_assumptions_used": [[name, bit] for name, bit in used.items() if name != holder],
            "holder_assumption": [holder, 1], "unit_steps": steps, "forced_word": "000"}


def broader_trace(knots, base_count, input_values, holder, excluded_state, boundary):
    available = {x: bit for x, bit in input_values.items() if x not in VARIABLE_ORIGINALS}
    available[holder] = 1
    initial, reasons, conflict = propagate(knots, available)
    plain = [initial.get(name) for name in boundary]
    require(conflict is None and plain == [0, 0, None] and PIVOT not in initial,
            "the failed-literal control requires a stalled, consistent closure")

    rejected, branch_reasons, hit = propagate(knots, {**initial, PIVOT: 0})
    require(hit is not None, "the proposed failed literal did not contradict an earlier knot")
    branch, branch_inputs = backtrace(knots, base_count, rejected, branch_reasons, knots[hit])
    conflict_record = {**law_identity(hit, base_count, knots),
                       "values": [[name, rejected[name]] for name in knots[hit]]}

    continued, remainder, conflict = propagate(knots, {**initial, PIVOT: 1})
    require(conflict is None and all(continued.get(name) == 0 for name in boundary),
            "unit propagation after the failed literal did not finish")
    finish, continuation_inputs = backtrace(knots, base_count, continued, remainder, boundary)
    initial_targets = (branch_inputs | continuation_inputs) - {PIVOT}
    preliminary, leaves = backtrace(knots, base_count, initial, reasons, initial_targets)
    used = {name: available[name] for name in sorted(leaves)}
    require(not set(used).intersection(VARIABLE_ORIGINALS), "a variable original was assumed")

    def verify(flip):
        facts = replay(preliminary, {x: bit ^ flip for x, bit in used.items()}, knots, base_count, flip=flip)
        failed = replay(branch, {**facts, PIVOT: flip}, knots, base_count, flip=flip)
        conflict_knot = claims_law(conflict_record, knots, base_count)
        require(len({failed.get(name) for name in conflict_knot}) == 1
                and all(failed.get(name) == (bit ^ flip) for name, bit in conflict_record["values"]),
                "the displayed branch does not violate its final knot")
        accepted = replay(finish, {**facts, PIVOT: 1 ^ flip}, knots, base_count, flip=flip)
        require(all(accepted.get(name) == flip for name in boundary), "broader trace did not replay")

    verify(0)
    verify(1)
    check_forced_zero(knots, used, boundary, excluded_state)
    return {
        "originals_left_unpinned": VARIABLE_ORIGINALS,
        "available_original_assumptions": [[x, bit] for x, bit in available.items() if x != holder],
        "original_assumptions_used": [[x, bit] for x, bit in used.items() if x != holder],
        "holder_assumption": [holder, 1],
        "plain_propagation_on_boundary": plain,
        "before_case_split": preliminary,
        "failed_literal": {"assume": [PIVOT, 0], "unit_steps": branch,
                           "contradiction": conflict_record, "conclude": [PIVOT, 1]},
        "after_case_split": finish,
        "forced_word": "000",
        "complementary_forced_word": "111",
    }


def main():
    raw = (ROOT / SELECTION).read_bytes()
    milestones_raw = (ROOT / MILESTONES).read_bytes()
    selection = json.loads(raw)
    milestones = json.loads(milestones_raw)
    require(sha256(raw).hexdigest() == SOURCE_SHA == milestones["source_sha256"], "unsealed archive")
    point = milestones["first_determined_on_originals"]
    birth, holder = point["after_birth"], milestones["holder"]
    base = selection["base"]
    earlier = base + selection["births"][:birth - 1]
    boundary = selection["births"][birth - 1]
    originals = point["inputs"]
    require((selection["case"], birth, holder, boundary, originals) == ("h0009", 364, 27, [55, 60, 74], list(range(27))),
            "unexpected archived determining birth")
    twins = {word(int(state, 16), [holder]): int(state, 16) for state in point["opposite_outputs_before"]}
    require(set(twins) == {"0", "1"} and all(valid_state(s, earlier) for s in twins.values()),
            "archived opposite-holder states do not replay")
    input_word = word(twins["1"], originals)
    require(word(twins["0"], originals) == input_word, "the before-states disagree on an original input")
    input_values = dict(zip(originals, map(int, input_word)))
    before = boundary_words(earlier, input_values, holder, boundary)
    after = boundary_words(earlier + [boundary], input_values, holder, boundary)
    require(before == {"0": ["000", "001"], "1": ["000"]} and after == {"0": ["001"], "1": []},
            ("the archived example's projection changed", before, after))
    require(valid_state(twins["0"], earlier + [boundary]) and not valid_state(twins["1"], (boundary,)),
            "the archived surviving and rejected extensions disagree")

    result = {
        "schema_version": 1,
        "case": selection["case"],
        "selection": {"file": str(SELECTION), "sha256": SOURCE_SHA},
        "milestones": {"file": str(MILESTONES), "sha256": sha256(milestones_raw).hexdigest()},
        "original_name_order": originals,
        "original_word": input_word,
        "holder": holder,
        "birth": birth,
        "new_knot": boundary,
        "prefix": {"starting_knots": len(base), "previous_births": birth - 1},
        "before": [{"holder": int(sign), "state_hex": hex(state), "word_on_new_knot": word(state, boundary)}
                   for sign, state in sorted(twins.items())],
        "surviving_holder": 0,
        "word_projection_by_holder_before": before,
        "word_projection_by_holder_after": after,
        "fixed_word_trace": fixed_trace(earlier, len(base), input_values, holder, twins["1"], boundary),
        "broader_trace": broader_trace(earlier, len(base), input_values, holder, twins["1"], boundary),
        "trace_order": "Deduction order. All cited knots already hold at birth 363.",
        "scope": ("Each trace forces the excluded word in every state satisfying its displayed pins. "
                  "The archived mixed word is one surviving extension of the chosen original word. "
                  "The traces establish sufficient assumptions and do not claim the shortest possible deduction."),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print("Replayed the archived twins and two concrete deductions.")


if __name__ == "__main__":
    main()
