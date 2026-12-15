"""Replay both saved tapes by joining eight-place primitives and forgetting payers.

Run from the repository root with the referee resource limits. The saved
records supply the physical payments and contribution indices. The probe
patterns are read only for the final comparison, after the queries run.
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter


STUDY = Path(__file__).resolve().parents[1]
REPOSITORY = STUDY.parents[1]
R1 = STUDY / "referee-R1"
EARLIER_R1 = STUDY.parent / "SELF-ORGANIZE-20261214-001" / "referee-R1"
FIXTURES = tuple(STUDY / "results" / f"witnesses2_{engine}.json" for engine in ("ref", "law3"))
sys.path.insert(0, str(R1))
from literal_three import (  # noqa: E402
    ALLOWED_WEIGHTS,
    Birth,
    Diagram,
    SEED,
    Solver,
    Tape,
    append_birth,
    closures,
    match_history,
    physical_clauses,
    truth_table_validation,
    witness,
)


def prepare(saved):
    groups = dict.fromkeys(SEED, 1)

    def issue(pair, group=None):
        first = len(groups) + 1
        fresh = tuple(range(first, first + 6))
        groups.update(dict.fromkeys(fresh, first if group is None else group))
        return Birth(tuple(pair), fresh)

    prelude = [issue(pair) for pair in saved["prelude"]]
    contributions = [prelude[index].fresh for index in saved["contrib"]]
    assert len(set(contributions)) == len(contributions) == saved["k"]
    inside = [(issue(root[:2], root[0]), issue(root[2:4], root[0])) for root in contributions]
    join_count = len(saved["joins"])
    assert saved["tape"][:join_count] == saved["joins"]
    common = [issue(pair) for pair in saved["joins"]]
    join_groups = {birth.fresh[0] for birth in common}
    for pair in saved["tape"][join_count:]:
        first, second = pair
        group = groups[first]
        assert group == groups[second] and group in join_groups, pair
        common.append(issue(pair, group))

    tape = Tape(prelude, contributions, inside, common, tuple(saved["probe"]), groups)
    group_order = {group: group for group in groups.values()}
    # Place each join's names just after the later of its two contribution groups.
    for join in common[:join_count]:
        group_order[join.fresh[0]] = max(groups[name] for name in join.pair) + 1
    ordered = sorted(groups, key=lambda name: (group_order[groups[name]], groups[name], name))
    return tape, {name: rank for rank, name in enumerate(ordered, 1)}


def mask(names):
    return sum(1 << (name - 1) for name in names)


def checked_query(diagram, root, pair, live, rank, physical):
    assert len(set(pair)) == 2 and set(pair) <= live, (pair, sorted(live))
    ones = witness(diagram, root, pair, live, rank, physical)
    # The independent diagram traversal tests the decision, while witness()
    # checks both missing words against the physical clauses on a positive query.
    assert diagram.meet(root, tuple(rank[name] for name in pair)) == (ones is not None), pair
    if ones is None:
        return None
    for word in (set(ones), set(ones).symmetric_difference(pair)):
        assert not diagram.allows(root, mask(rank[name] for name in word)), (pair, word)
    return hex(mask(ones))


def replay_history(tape, saved, rank, label, baseline, counts):
    started = perf_counter()
    diagram = Diagram()
    root = diagram.primitive(tuple(rank[name] for name in SEED))
    live = set(SEED)
    issued = set(SEED)
    swaps = {}
    rows = []
    checks = []
    first_inside = len(tape.prelude)
    first_common = first_inside + 2 * len(tape.contributions)
    steps = list(match_history(tape, saved, label))
    assert len(steps) == first_common + len(tape.common)

    with Solver(name="g4", bootstrap_with=list(physical_clauses(SEED))) as physical:
        assert physical.solve(assumptions=[-name for name in SEED])
        for index, (birth, new_swaps) in enumerate(steps):
            if index < first_inside:
                phase = "prelude"
            elif index < first_common:
                phase = "private"
            else:
                phase = "common"
                assert all(swaps.get(name, name) == name for name in birth.pair), (label, birth)

            expected_first = len(issued) + 1
            assert birth.fresh == tuple(range(expected_first, expected_first + 6)), (label, birth)
            legal_witness = checked_query(diagram, root, birth.pair, live, rank, physical)
            assert legal_witness is not None, (label, phase, index + 1, birth)
            checks.append({"pair": birth.pair, "two_missing_words_first_ones_mask": legal_witness})
            counts[f"{phase}_payments"] += 1
            root = append_birth(diagram, root, birth, rank, physical)
            assert root not in (0, 1), (label, index + 1, birth)
            assert diagram.allows(root, 0)
            live.difference_update(birth.pair)
            live.update(birth.fresh)
            issued.update(birth.fresh)
            rows.append((birth.pair, birth.fresh))

            assert swaps.keys().isdisjoint(new_swaps), (label, index, new_swaps)
            assert all(new_swaps[value] == name and tape.groups[name] == tape.groups[value]
                       for name, value in new_swaps.items()), (label, index, new_swaps)
            swaps.update(new_swaps)
            matched = {swaps.get(name, name) for name in live}
            assert len(live) == len(SEED) + 4 * (index + 1) == len(matched)
            matched_mask = hex(mask(matched))
            if label == "A" * len(label):
                baseline["roster_masks"].append(matched_mask)
            assert matched_mask == baseline["roster_masks"][index], (label, index + 1)
            counts["matched_prefix_rosters"] += 1

            if index == first_common - 1:
                own_closures = closures(tape, live, rows, swaps)
                assert sum(map(len, own_closures)) == len(set().union(*map(set, own_closures)))
                if label == "A" * len(label):
                    baseline["contribution_closures_before_common"] = own_closures
                assert own_closures == baseline["contribution_closures_before_common"], label
                counts["matched_contribution_closures"] += len(own_closures)

        assert issued == tape.groups.keys()
        assert len(live) == saved["live"], label
        assert all(swaps.get(name, name) == name for name in tape.probe), (label, tape.probe)
        assert physical.solve(assumptions=[-name for name in sorted(issued)])
        final_witness = checked_query(diagram, root, tape.probe, live, rank, physical)
        counts["final_probes"] += 1
        counts["physical_cnf_missing_word_checks"] += 2 * (len(checks) + (final_witness is not None))

    return {
        "history": label,
        "payments_in_order": checks,
        "physical_to_baseline_swaps": sorted((name, value) for name, value in swaps.items() if name < value),
        "probe_legal": final_witness is not None,
        "probe_two_missing_words_first_ones_mask": final_witness,
        "diagram_nodes_created": len(diagram.nodes),
        "elapsed_seconds": perf_counter() - started,
    }


def decisiveness(probes, k):
    report = []
    for position in range(k):
        settings = []
        for others in map("".join, product("AB", repeat=k - 1)):
            a = f"{others[:position]}A{others[position:]}"
            b = f"{others[:position]}B{others[position:]}"
            if probes[a] != probes[b]:
                settings.append({"other_inputs": others, "A": probes[a], "B": probes[b]})
        report.append({"input_one_based": position + 1, "settings_checked": 2 ** (k - 1),
                       "decisive_settings": settings})
    return report


def run_case(name, saved, pilot):
    tape, rank = prepare(saved)
    k = len(tape.contributions)
    labels = ["A" * k, "B" * k] if pilot else list(map("".join, product("AB", repeat=k)))
    baseline = {"roster_masks": []}
    counts = Counter()
    histories = []
    for label in labels:
        history = replay_history(tape, saved, rank, label, baseline, counts)
        histories.append(history)
        print(f"{name} {label}: {len(history['payments_in_order'])} births; probe legal = "
              f"{history['probe_legal']}; {history['elapsed_seconds']:.3f} s", flush=True)

    probes = {history["history"]: history["probe_legal"] for history in histories}
    result = {"name": name, "contribution_sixes": tape.contributions, "probe": tape.probe,
              "stage_lengths": {"prelude": len(tape.prelude), "private": 2 * k, "common": len(tape.common)},
              "baseline": baseline, "counts": dict(counts), "histories": histories}
    if pilot:
        print(f"{name}: estimated full replay <= "
              f"{2**k * max(history['elapsed_seconds'] for history in histories):.3f} s at the slower pilot rate",
              flush=True)
        return result

    pattern = [int(probes[label]) for label in labels]
    decisive = decisiveness(probes, k)
    essential = [item["input_one_based"] - 1 for item in decisive if item["decisive_settings"]]
    directions = []
    for item in decisive:
        orientation = {int(row["B"]) - int(row["A"]) for row in item["decisive_settings"]}
        directions.append(next(iter(orientation)) if len(orientation) == 1 else 0)
    assert pattern == saved["pattern"] and sum(pattern) == saved["legal_in"], (name, probes)
    assert essential == saved["essential"] and directions == saved["directions"], (name, decisive)
    if name == "two_inside_one_six":
        assert all(probes[label] == ("A" in label) for label in labels)
        assert all(len(item["decisive_settings"]) == 1 for item in decisive)
    else:
        assert name == "four_as_two_pairs"
        assert all(probes[label] == ("A" in label[:2] and "A" in label[2:]) for label in labels)
        assert all(len(item["decisive_settings"]) == 3 for item in decisive)
    result.update({"legal_histories": [label for label in labels if probes[label]],
                   "refused_histories": [label for label in labels if not probes[label]],
                   "pattern_in_A_then_B_order": pattern, "decisiveness": decisive})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.pilot and args.output:
        parser.error("pilot results go to standard output")

    baseline_data, duplicate_data = (path.read_bytes() for path in FIXTURES)
    assert duplicate_data == baseline_data
    saved = json.loads(baseline_data)
    assert set(saved) == {"two_inside_one_six", "four_as_two_pairs"}
    started = perf_counter()
    control = truth_table_validation()
    print(f"one-birth truth-table control: {control}; {perf_counter() - started:.3f} s", flush=True)
    cases = [run_case(name, row, args.pilot) for name, row in saved.items()]
    sources = (*FIXTURES, STUDY / "instrument.md", R1 / "literal_three.py", EARLIER_R1 / "literal_histories.py",
               Path(__file__).resolve())
    result = {
        "complete_replay": not args.pilot,
        "sources_sha256": {str(path.relative_to(REPOSITORY)): sha256(path.read_bytes()).hexdigest()
                           for path in sources},
        "primitive": {"seed_physical_names": SEED, "allowed_weights": ALLOWED_WEIGHTS},
        "query": "A missing word and its exact two-distinction flip both have no paid-name filling.",
        "query_checks": "Projected BDD SAT query and direct BDD pair traversal. On a positive query, both words "
                        "were verified missing by direct BDD evaluation and by UNSAT under their respective "
                        "live-name assumptions in the full physical primitive CNF.",
        "witness_encoding": "Bit n-1 of each hexadecimal mask is the value at physical or roster name n. "
                            "For a witness use the physical roster before the payment or probe, with its "
                            "other live names set to zero. The second word toggles the queried pair. "
                            "A null probe witness records refusal.",
        "ordering": "Each join's names follow the later of its two contribution groups in the BDD. "
                    "Payments and witnesses use the original physical names.",
        "truth_table_validation": control,
        "cases": cases,
        "elapsed_seconds": perf_counter() - started,
    }
    if args.output:
        with args.output.open("x") as file:
            json.dump(result, file, indent=2)
            file.write("\n")


if __name__ == "__main__":
    main()
