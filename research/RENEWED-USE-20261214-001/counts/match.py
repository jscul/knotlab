"""Check four kinds of matching on the frozen bank of 52 stages."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
BANK = RESEARCH / "CHANGING-ODDS-20261214-001/causes/prefixes.json"
TAPES = RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1/joined_short.json"
sys.path[:0] = [
    str(RESEARCH / "CHANGING-ODDS-20261214-001/survey"),
    str(RESEARCH / "KEPT-CHANGES-20261214-001/code"),
    str(RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1"),
]

from census import State, checked_step, issue, payer_classes, separation
from law3 import birth, meets, seed_part, var_names
from literal_histories import Diagram, History, SEED
from literal_named_follow import parity_counts


MODES = ("permissions", "issuers", "operational", "both")


def part_sets(parts):
    return {frozenset(part.names) for part in parts}


def sorted_sets(sets):
    return sorted(tuple(sorted(names)) for names in sets)


def factor_step(parts, pair, fresh):
    old = next(part for part in parts if pair[0] in part.varof)
    assert pair[1] in old.varof and meets(old, *pair), pair
    children = tuple(birth(old, *pair, fresh))
    return tuple(p for p in parts if p is not old) + children


def weighted_separation(state, rows, factors):
    eligible = sum(len(part) for part in state.parts)
    total = Fraction()
    probability = Fraction()
    legal = separated = representatives = 0
    for pair, multiplicity, size in payer_classes(state):
        updated, row, move = checked_step(state, rows, pair)
        assert part_sets(updated.parts) == part_sets(factor_step(factors, pair, row.fresh))
        need = separation(move, row)[0]
        weight = Fraction(2 * multiplicity, eligible * (size - 1))
        total += weight
        legal += multiplicity
        representatives += 1
        if need:
            probability += weight
            separated += multiplicity
    assert total == 1
    return probability, legal, separated, representatives


def replay(label, tape, bank):
    state, rows, factors = State.seed(), (), (seed_part(),)
    diagram = Diagram()
    literal = History(diagram.primitive(SEED), frozenset(SEED))
    result = []
    for cut, paid in enumerate(tape[:max(bank)], 1):
        pair = tuple(paid)
        state, row, _ = checked_step(state, rows, pair)
        factors = factor_step(factors, pair, row.fresh)
        literal = literal.after(diagram, pair)
        rows += (row,)
        parts = part_sets(state.parts)
        assert parts == part_sets(factors)
        assert frozenset().union(*parts) == literal.live
        if cut not in bank:
            continue

        rate, offered, lost, reps = weighted_separation(state, rows, factors)
        recorded = bank[cut][label]
        assert rate == Fraction(recorded["old_loss"])
        assert offered == recorded["pairs"] and reps == recorded["pair_classes"]
        assert sorted(len(p) for p in parts) == sorted(recorded["parts"])
        live = frozenset().union(*parts)
        issue_groups = defaultdict(list)
        for name in sorted(live):
            issue_groups[issue(name)].append(name)
        mixed_groups = [var_names(variable) for part in factors for block in part.blocks for variable in block.vars]
        record = {
            "stage": f"{cut}-{label}",
            "history": label,
            "births": cut,
            "legal_pairs": offered,
            "separating_pairs": lost,
            "pair_classes": reps,
            "P_E1": str(rate),
            "missing_word_count": sum(parity_counts(diagram, diagram.negate(literal.allowed), sorted(live))),
            "parts": sorted_sets(parts),
            "issuers": sorted_sets(issue_groups.values()),
            "operational": sorted_sets(mixed_groups),
            "knot_scopes": sorted_sets([SEED] + [(r.x, r.y, *r.fresh) for r in rows]),
        }
        for group in ("parts", "issuers", "operational"):
            assert sorted(name for names in record[group] for name in names) == sorted(live)
        result.append(record)
    return result


def holders(inner, outer):
    """Check actual containment and retain each entire inner group."""
    owner = {name: i for i, group in enumerate(outer) for name in group}
    contained = defaultdict(list)
    for group in inner:
        indices = {owner[name] for name in group}
        assert len(indices) == 1, (group, outer)
        contained[indices.pop()].append(group)
    return {group: contained[i] for i, group in enumerate(outer)}


def layout(stage, mode):
    parts, physical, operational = (stage[key] for key in ("parts", "issuers", "operational"))
    if mode == "permissions":
        return tuple(parts)
    if mode == "operational":
        by_part = holders(operational, parts)
        return tuple(tuple(by_part[part]) for part in parts)
    by_part = holders(physical, parts)
    if mode == "issuers":
        return tuple(tuple(by_part[part]) for part in parts)
    by_issue = holders(operational, physical)
    return tuple(tuple(tuple(by_issue[group]) for group in by_part[part]) for part in parts)


def shape(node):
    if isinstance(node, int):
        return ()
    return tuple(sorted(map(shape, node)))


def match_layout(first, second, matching):
    if isinstance(first, int):
        assert isinstance(second, int)
        matching[first] = second
    else:
        for left, right in zip(sorted(first, key=shape), sorted(second, key=shape), strict=True):
            match_layout(left, right, matching)
    return matching


def image(groups, matching):
    return Counter(tuple(sorted(matching[name] for name in group)) for group in groups)


def verify_mapping(first, second, mode, matching):
    assert sorted(matching) == sorted(name for part in first["parts"] for name in part)
    assert sorted(matching.values()) == sorted(name for part in second["parts"] for name in part)
    keys = ["parts"]
    if mode in ("issuers", "both"):
        keys.append("issuers")
    if mode in ("operational", "both"):
        keys.append("operational")
    for key in keys:
        assert image(first[key], matching) == Counter(second[key])


def whole_relation(first, second):
    if first["missing_word_count"] != second["missing_word_count"]:
        return "different_missing_word_count", None
    if {first["history"], second["history"]} != {"AB", "BA"}:
        return "unresolved", None

    exchanged = {}
    for start, stop, size in ((1, 3, 2), (9, 15, 6), (21, 33, 12)):
        for a, b in zip(range(start, start + size), range(stop, stop + size), strict=True):
            exchanged[a], exchanged[b] = b, a
    mapping = {name: exchanged.get(name, name) for scope in first["knot_scopes"] for name in scope}
    assert sorted(mapping.values()) == sorted(set().union(*map(set, second["knot_scopes"])))
    assert image(first["knot_scopes"], mapping) == Counter(second["knot_scopes"])
    # The same assignment correspondence bijects all allowed physical words,
    # and also preserves which variables are quantified away at this cut.
    live = {name: mapping[name] for part in first["parts"] for name in part}
    verify_mapping(first, second, "both", live)
    return "physical_knot_copy", live


def paired_stages(first, second, layouts):
    modes = []
    for mode in MODES:
        left, right = layouts[first["stage"], mode], layouts[second["stage"], mode]
        if shape(left) == shape(right):
            modes.append(mode)
    if not modes:
        return None

    relation, copy_map = whole_relation(first, second)
    if copy_map is not None:
        assert first["P_E1"] == second["P_E1"]
    witnesses = defaultdict(list)
    for mode in modes:
        left, right = layouts[first["stage"], mode], layouts[second["stage"], mode]
        matching = copy_map or match_layout(left, right, {})
        verify_mapping(first, second, mode, matching)
        witnesses[tuple(sorted(matching.items()))].append(mode)
    return {
        "first": first["stage"],
        "second": second["stage"],
        "matching_modes": modes,
        "same_P_E1": first["P_E1"] == second["P_E1"],
        "complete_relation": relation,
        "bijections": [{"modes": modes, "name_map": dict(mapping)} for mapping, modes in witnesses.items()],
    }


def compare(stages):
    layouts = {(stage["stage"], mode): layout(stage, mode) for stage in stages for mode in MODES}
    comparisons = []
    equal_births = 0
    total = 0
    for first, second in combinations(stages, 2):
        total += 1
        if first["births"] != second["births"]:
            continue
        equal_births += 1
        paired = paired_stages(first, second, layouts)
        if paired is not None:
            comparisons.append(paired)

    summary = {}
    for mode in MODES:
        matches = [row for row in comparisons if mode in row["matching_modes"]]
        matched_stages = {row[side] for row in matches for side in ("first", "second")}
        equal_rates = sum(row["same_P_E1"] for row in matches)
        summary[mode] = {
            "stages_with_match": len(matched_stages),
            "stages_without_match": len(stages) - len(matched_stages),
            "matching_pairs": len(matches),
            "nonmatching_pairs_at_same_cut": equal_births - len(matches),
            "same_P_E1": equal_rates,
            "different_P_E1": len(matches) - equal_rates,
            "complete_relation_checks": dict(Counter(row["complete_relation"] for row in matches)),
            "unresolved_relation_comparisons": sum(row["complete_relation"] == "unresolved" for row in matches),
        }
    return {
        "number_of_distinct_pairs": total,
        "different_birth_counts": total - equal_births,
        "same_birth_counts": equal_births,
        "by_mode": summary,
        "positive_matches": comparisons,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--pilot-cut", type=int)
    args = parser.parse_args()
    source = BANK.read_bytes()
    tapes = TAPES.read_bytes()
    bank = {row["births_so_far"]: row["rows"] for row in json.loads(source)}
    assert sorted(bank) == list(range(6, 19))
    if args.pilot_cut is not None:
        bank = {args.pilot_cut: bank[args.pilot_cut]}

    stages = [stage for label, source_record in json.loads(tapes)["ways"].items()
              for stage in replay(label, source_record["tape"], bank)]
    assert len(stages) == 4 * len(bank)
    stages.sort(key=lambda stage: (stage["births"], stage["history"]))
    result = compare(stages)
    result["input_sha256"] = {BANK.name: sha256(source).hexdigest(), TAPES.name: sha256(tapes).hexdigest()}
    result["cuts"] = stages
    text = json.dumps(result, indent=2) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as output:
            output.write(text)


if __name__ == "__main__":
    main()
