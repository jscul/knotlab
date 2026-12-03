"""Recount second-height readings, gate exhaustion, and written substitutions.

The three-group gate reduces to all-zero words on unheld triples with one
distinction per group. On any other partial word of at most three distinctions,
two groups can be set constant and opposite without changing the word. For
three groups this works when the word is mixed. For fewer groups it works by
choosing an unused group and a group whose assigned values are all equal.
Complementation gives the all-one word whenever the all-zero word is realised.

Below an upper layer, a constant lift of an upper state realises the all-zero
word on any lower triple whose block triple takes that word above. This leaves
only the triples of the k = 0 list to test at the lower stage.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random

import numpy as np
from pysat.solvers import MinisatGH


DATA = Path(__file__).resolve().parents[1] / "out"
P6 = tuple((i, 3 + i, 6 + (i + j) % 3) for i, j in product(range(3), range(2)))
LAYER_NAMES = {
    ("k2_supplied.json", 0): "P6 squared",
    ("k2_supplied.json", 1): "48-knot supplied layer",
    ("k2_supplied.json", 2): "27-knot supplied layer",
    ("grow_any_all_gate_c1_q0_f_r_203.json", 7): "first grown strict layer",
    ("grow_any_all_gate_c1_q0_f_r_203.json", 11): "second grown strict layer",
}


def load(name):
    return json.loads((DATA / name).read_text())


def triples(width):
    return tuple(product(range(width), range(width, 2 * width), range(2 * width, 3 * width)))


def knots_from(row, field):
    knots = tuple(tuple(knot) for knot in row[field])
    assert len(set(knots)) == len(knots)
    return knots


def nae(triple):
    positive = [member + 1 for member in triple]
    return [positive, [-literal for literal in positive]]


def all_zero(triple):
    return [-member - 1 for member in triple]


def constant_lift_pool(upper):
    return {
        tuple(3 * member + slot for member, slot in zip(triple, word))
        for triple in upper
        for word in product(range(3), repeat=3)
    }


def implied_missing(knots, pool):
    held = set(knots)
    assert held <= pool
    with MinisatGH(bootstrap_with=[clause for triple in knots for clause in nae(triple)]) as solver:
        return [triple for triple in sorted(pool - held) if not solver.solve(assumptions=all_zero(triple))]


def state_count(width, knots):
    """Count by fixing the first and third groups, leaving independent choices in the second."""
    group_words = np.arange(1 << width, dtype=np.uint16)
    first = group_words[:, None]
    third = group_words[None, :]
    required_zero = np.zeros((len(first), third.size), dtype=np.uint16)
    required_one = np.zeros_like(required_zero)
    for a, b, c in knots:
        first_one = (first >> a) & 1
        third_one = (third >> (c - 2 * width)) & 1
        second_bit = np.uint16(1 << (b - width))
        required_one |= ((1 - first_one) & (1 - third_one)) * second_bit
        required_zero |= (first_one & third_one) * second_bit
    conflict = (required_zero & required_one) != 0
    free_choices = np.array([1 << (width - int(word).bit_count()) for word in group_words])
    return int(free_choices[required_zero | required_one][~conflict].sum())


def p6_states():
    return [
        word for word in product((0, 1), repeat=9)
        if all(len({word[member] for member in triple}) > 1 for triple in P6)
    ]


def majority_clauses(level, first_output):
    """Encode majority by ruling out the wrong reading in each of eight assignments."""
    next_level = []
    clauses = []
    for i in range(0, len(level), 3):
        children = level[i:i + 3]
        output = first_output + len(next_level)
        next_level.append(output)
        for word in product((0, 1), repeat=3):
            excluded = [-child if bit else child for child, bit in zip(children, word)]
            clauses.append(excluded + [output if sum(word) >= 2 else -output])
    return next_level, clauses


def read_tower(width, knots, crossings, upper_words=None):
    """Read bindings and test each one-knot deletion with independent majority clauses."""
    levels = [list(range(1, 3 * width + 1))]
    next_literal = 3 * width + 1
    clauses = []
    while len(levels[-1]) > 3:
        lit, majority = majority_clauses(levels[-1], next_literal)
        levels.append(lit)
        clauses.extend(majority)
        next_literal += len(lit)
    levels.reverse()
    switches = list(range(next_literal, next_literal + len(knots)))
    for switch, triple in zip(switches, knots):
        clauses.extend([[-switch] + clause for clause in nae(triple)])
    with MinisatGH(bootstrap_with=clauses) as solver:
        assert solver.solve(assumptions=switches)
        top_zero = [-literal for literal in levels[0]]
        top = not solver.solve(assumptions=switches + top_zero)
        needed = None
        if top:
            needed = sum(
                solver.solve(assumptions=switches[:i] + [-switch] + switches[i + 1:] + top_zero)
                for i, switch in enumerate(switches)
            )
        still_unbound = {
            str(level): [triple for triple in targets if solver.solve(
                assumptions=switches + [-levels[level][member] for member in triple]
            )]
            for level, targets in crossings.items()
        }
        missing = None
        if upper_words is not None:
            missing = sum(
                not solver.solve(assumptions=switches + [
                    literal if bit else -literal for literal, bit in zip(levels[1], word)
                ])
                for word in upper_words
            )
    return {
        "knots": len(knots),
        "strict": top and needed == len(knots) and not any(still_unbound.values()),
        "top bound": top,
        "knots needed at the top": needed,
        "crossings bound": {
            str(level): len(targets) - len(still_unbound[str(level)])
            for level, targets in crossings.items()
        },
        "unbound crossings": still_unbound,
        "upper words missing": missing,
    }


def checked_prefixes(knots):
    """Given a gate-passing final stage, one projection per birth checks all its prefixes.

    A prefix could imply only a knot of the final stage. If it implied a future
    knot, the prefix just before that knot is added would also imply it.
    """
    already_implied = []
    with MinisatGH() as solver:
        for triple in knots:
            if not solver.solve(assumptions=all_zero(triple)):
                already_implied.append(triple)
            solver.append_formula(nae(triple))
    return already_implied


def terminal_gate(knots, pool, width):
    """Test the final gate, then seek an implied unheld triple for each remaining birth."""
    labels = sorted(pool - set(knots))
    switches = list(range(3 * width + 1, 3 * width + 1 + len(labels)))
    clauses = [clause for triple in knots for clause in nae(triple)]
    for switch, triple in zip(switches, labels):
        clauses.extend([[-switch] + clause for clause in nae(triple)])
    missing = []
    samples = []
    refusals = {}
    with MinisatGH(bootstrap_with=clauses) as solver:
        for triple in labels:
            if solver.solve(assumptions=all_zero(triple)):
                samples.append([literal > 0 for literal in solver.get_model()[:3 * width]])
            else:
                missing.append(triple)
        if missing or not labels:
            return missing, refusals

        # A satisfying state surviving the birth and realising a target's zero
        # word proves that this target cannot be the reason for refusing it.
        observed = np.asarray(samples, dtype=bool)[:, np.asarray(labels)]
        zeros = ~observed.any(axis=2)
        same = zeros | observed.all(axis=2)
        zero_masks, same_masks = (
            [int.from_bytes(packed, "little") for packed in np.packbits(array.T, axis=1)]
            for array in (zeros, same)
        )
        targets = [all_zero(triple) for triple in labels]
        for i, (birth, switch) in enumerate(zip(labels, switches)):
            surviving = ~same_masks[i]
            for j, mask in enumerate(zero_masks):
                if i == j or mask & surviving:
                    continue
                if not solver.solve(assumptions=[switch, *targets[j]]):
                    refusals[birth] = labels[j]
                    break
    return missing, refusals


def founder(upper):
    upper_founder = (0, 9, 18)
    if upper_founder not in upper:
        upper_founder = min(upper)
    return tuple(3 * member for member in upper_founder)


def substitution(upper):
    return tuple(sorted(
        tuple(3 * member + slot for member, slot in zip(crossing, (a, b - 3, c - 6)))
        for crossing in upper for a, b, c in P6
    ))


def read_upper(key):
    filename, number = key
    row = next(row for row in load(filename)["rows"] if row["run"] == number)
    assert row["stop"] == "finished"
    upper = knots_from(row, "thinned list")
    absent = implied_missing(upper, set(triples(9)))
    readings = read_tower(9, upper, {1: P6}, upper_words=p6_states())
    pool = constant_lift_pool(set(upper) | set(absent))
    readings.update({
        "source": filename,
        "run": number,
        "name": LAYER_NAMES[key],
        "gate": not absent,
        "states": state_count(9, upper),
        "k0 list size": len(pool),
    })
    return upper, pool, readings


def audit_substitution(key, upper, pool, original_rows):
    lower = substitution(upper)
    assert set(lower) <= pool
    readings = read_tower(27, lower, {1: P6, 2: upper})
    reading_gate = not implied_missing(lower, pool)
    initial = founder(upper)
    order = (initial,) + tuple(triple for triple in lower if triple != initial)
    legal = initial in lower and reading_gate and not checked_prefixes(order)
    readings.update({
        "name": LAYER_NAMES[key],
        "gate": reading_gate,
        "founder": initial,
        "legal order from the stored rule's founder": legal,
        "constant lift exists for every upper state": True,
    })
    if key[0] == "k2_supplied.json":
        original = original_rows[key[1]]["substitution"]
        readings["agrees with stored substitution readings"] = all(
            readings[check] == original[check] for check in ("knots", "strict", "crossings bound", "gate")
        ) and readings["knots needed at the top"] == original["needed at the top"]
    return readings


def audit_stage(filename, row, upper, pool, upper_reading):
    knots = knots_from(row, "knots list")
    outside = set(knots) - pool
    assert not outside, (filename, row["run"], outside)
    reads = read_tower(27, knots, {1: P6, 2: upper})
    missing, refusals = terminal_gate(knots, pool, 27)
    left = len(pool) - len(knots)
    already_implied = checked_prefixes(knots)
    lower_crossings = constant_lift_pool(upper)
    reads.update({
        "gate": not missing,
        "off the crossings": sum(triple not in lower_crossings for triple in knots),
    })
    checked_stop = "finished" if reads["crossings bound"]["2"] == len(upper) else None
    if checked_stop is None and len(refusals) == left and not missing:
        checked_stop = "stuck"
    matches = (
        all(reads[check] == value for check, value in row["grown"].items())
        and checked_stop == row["stop"]
        and len(knots) == row["births"] + 1
        and knots[0] == tuple(row["founder"]) == founder(upper)
        and set(row["refused"]) <= {"gate"}
        and row["refused"].get("gate", 0) >= len(refusals)
        and row["SAT calls"] == row["repairs"] == 0
    )
    example = next(iter(refusals.items()), None)
    return {
        "file": filename,
        "run": row["run"],
        "upper": upper_reading["name"],
        "reported stop": row["stop"],
        "checked stop": checked_stop,
        "agrees with stored readings": matches,
        "founder and accepted births checked": len(knots),
        "implied before birth": already_implied,
        "reported gate refusals across the run": row["refused"].get("gate", 0),
        "remaining k0 births": left,
        "remaining births proved refused by gate": len(refusals),
        "example refused birth and implied unheld knot": example,
        **reads,
    }


def check_draw_count(row, pool, rng):
    """Reconstruct draws conditional on the recorded acceptance sequence."""
    knots = knots_from(row, "knots list")
    remaining = pool - {knots[0]}
    refused = 0
    for accepted in knots[1:]:
        proposals = sorted(remaining)
        chosen = proposals.pop(rng.randrange(len(proposals)))
        while chosen != accepted:
            refused += 1
            chosen = proposals.pop(rng.randrange(len(proposals)))
        remaining.remove(accepted)
    if row["stop"] == "stuck":
        for all_left in range(len(remaining), 0, -1):
            rng.randrange(all_left)
        refused += len(remaining)
    return refused


def audit_record(filename, row, upper_data, rng):
    result = audit_stage(filename, row, *upper_data)
    result["gate refusal count from seeded draws conditional on accepted sequence"] = check_draw_count(
        row, upper_data[1], rng
    )
    result["agrees with stored readings"] &= (
        result["gate refusal count from seeded draws conditional on accepted sequence"]
        == result["reported gate refusals across the run"]
    )
    return result


def second_height(files, uppers):
    records = []
    archives = []
    for path in files:
        data = load(path.name)
        source, number, rule, check, count, seed = data["argv"]
        assert rule == "any" and check == "k0"
        upper_data = uppers[Path(source).name, int(number)]
        upper, _, readings = upper_data
        assert knots_from(data, "K2") == upper
        assert data["states of K2"] == readings["states"]
        assert [row["run"] for row in data["rows"]] == list(range(int(count)))
        archives.append({"file": path.name, "seed": int(seed), "rows": len(data["rows"]),
                         "sha256": sha256(path.read_bytes()).hexdigest()})
        rng = random.Random(int(seed))
        for row in data["rows"]:
            records.append(audit_record(path.name, row, upper_data, rng))
    return records, archives


def second_height_metrics(records, uppers):
    by_upper = defaultdict(list)
    for row in records:
        by_upper[row["upper"]].append(row)
    metrics = {}
    for upper, _, reading in uppers.values():
        name = reading["name"]
        rows = by_upper[name]
        if not rows:
            continue
        bound = [row["crossings bound"]["2"] for row in rows]
        unbound = Counter(tuple(triple) for row in rows for triple in row["unbound crossings"]["2"])
        metrics[name] = {
            "runs": len(rows),
            "bound": sum(bound),
            "crossings read": len(rows) * len(upper),
            "bound fraction": sum(bound) / (len(rows) * len(upper)),
            "bound per run": bound,
            "per-crossing bound counts": [
                {"crossing": triple, "bound in runs": len(rows) - unbound[triple]} for triple in sorted(upper)
            ],
        }
    return metrics


def height_two_reference():
    filename = "grow_any_all_k0_c1_qu_f_r_410.json"
    data = load(filename)
    assert data["argv"] == ["any", "all", "k0", "1", "u", "f", "r", "15", "410"]
    bound = [read_tower(9, knots_from(row, "knots list"), {1: P6})["crossings bound"]["1"]
             for row in data["rows"]]
    assert bound == [row["grown"]["crossings bound"] for row in data["rows"]]
    fraction = sum(bound) / (len(bound) * len(P6))
    return {
        "source": filename,
        "runs": len(bound),
        "finished": sum(count == len(P6) for count in bound),
        "bound": sum(bound),
        "crossings read": len(bound) * len(P6),
        "bound fraction": fraction,
        "fixed common-rate independence illustration": {
            "product using exact height-2 fraction": fraction ** 27,
            "product using rounded height-2 fraction": 0.86 ** 27,
            "zero finishes in 18 independent runs, using rounded prediction": (1 - 0.86 ** 27) ** 18,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timing", action="store_true", help="time one archived run and the largest substitution")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    assert len(p6_states()) == state_count(3, P6) == 126
    uppers = {key: read_upper(key) for key in LAYER_NAMES}
    original = load("supplied.json")
    witness_keys = [("k2_supplied.json", 1)] if args.timing else list(uppers)
    witnesses = [audit_substitution(key, *uppers[key][:2], original) for key in witness_keys]
    if args.timing:
        path = DATA / "h3_k2_supplied_r0_any_k0_54.json"
        data = load(path.name)
        rng = random.Random(int(data["argv"][-1]))
        records = [audit_record(path.name, data["rows"][0], uppers[("k2_supplied.json", 0)], rng)]
        archives = []
    else:
        records, archives = second_height(sorted(DATA.glob("h3_*.json")), uppers)
    knot_counts = [row["knots"] for row in records]
    matches = all(row["agrees with stored readings"] and not row["implied before birth"] for row in records)
    result = {
        "settings": {"timing sample": args.timing, "P6 states": len(p6_states())},
        "scope": {
            "not run": ["new unbounded or bounded growth runs", "independent gate reading of every preterminal refusal"],
            "no completed stored run": ["unbounded pilot beneath P6 squared", "growth beneath the 48-knot supplied layer"],
        },
        "counts": {
            "rows": len(records),
            "finished": sum(row["checked stop"] == "finished" for row in records),
            "stuck": sum(row["checked stop"] == "stuck" for row in records),
            "knots at termination": [min(knot_counts), max(knot_counts)],
            "prefixes checked": sum(row["founder and accepted births checked"] for row in records),
            "legal-list births remaining at termination": sum(row["remaining k0 births"] for row in records),
            "remaining births proved refused by gate": sum(row["remaining births proved refused by gate"]
                                                           for row in records),
            "agrees with stored rows": matches,
        },
        "archive files": archives,
        "upper layers": [reading for _, _, reading in uppers.values()],
        "written substitutions": witnesses,
        "second-height metrics": second_height_metrics(records, uppers),
        "height-2 reference": height_two_reference(),
        "rows": records,
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    else:
        print(json.dumps(result["counts"], indent=2))
        print(json.dumps(witnesses, indent=2))


if __name__ == "__main__":
    main()
