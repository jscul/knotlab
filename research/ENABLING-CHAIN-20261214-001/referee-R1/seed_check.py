"""Rebuild seed 120's physical incidences and test alternative paying pairs.

From the repository root, use timeout 1200 taskset -c 0 prlimit
--as=8589934592 -- .venv/bin/python -B PATH --literal --output.
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / "DEEPER-RULES-20261214-001"
sys.path.insert(0, str(PREVIOUS / "referee-R1"))
from fixed_incidence import Position, histories, read, read_menus


GATE = (34, 335)
RIVAL = (339, 342)
QUERY = (334, 351)
OLD, FRESH = QUERY
RESERVED = {7, 13, 19, 33, 25, 31, 14, 20, 32}


def checked_menu(position):
    outcome = read_menus(position.knots)
    assert outcome.keys() == position.unpaid
    return outcome


def pay(position, pair, first_issued, context):
    after = position.copy()
    assert after.pay(pair, context) == tuple(range(first_issued, first_issued + 6))
    return checked_menu(after)


def prefix(fixture, gates, masks):
    root = Position()
    issued = [root.pay(pair, "prelude") for pair in fixture["prelude"]]
    contributions = [issued[index] for index in fixture["contrib"]]
    tape_payers = set().union(*fixture["tape"])
    for mask, position, moved in histories(root, contributions, "B"):
        if mask not in masks:
            continue
        assert tape_payers.isdisjoint(moved)
        for pair in fixture["tape"]:
            position.pay(pair, "common payment")
        for index, gate in enumerate(gates):
            menu = checked_menu(position)
            assert read(menu, gate["rival"]) == "legal"
            passed = read(menu, gate["probe"]) == "legal"
            if index < 3:
                assert passed == ((mask >> (2 * index)) & 3 != 3)
            pair = gate["probe"] if passed else gate["rival"]
            assert position.pay(pair, (mask, index))[0] == gate["issued"]
        yield mask, position, checked_menu(position)


def part(menu, name):
    membership = menu[name]
    return [other for other in menu if membership & (1 << other)]


def old_permissions(before, gate, rival):
    """Count pairs whose two names are unpaid in all three states."""
    common = before.keys() & gate.keys() & rival.keys()
    common_mask = sum(1 << name for name in common)
    counts = Counter()
    for name in common:
        baseline = before[name] & common_mask
        after_gate = gate[name] & common_mask
        after_rival = rival[name] & common_mask
        counts["added_after_gate"] += (after_gate & ~baseline).bit_count()
        counts["added_after_rival"] += (after_rival & ~baseline).bit_count()
        counts["gate_only"] += (after_gate & ~after_rival).bit_count()
        counts["rival_only"] += (after_rival & ~after_gate).bit_count()
    assert all(value % 2 == 0 for value in counts.values())
    return {"tested": len(common) * (len(common) - 1) // 2,
            **{label: count // 2 for label, count in counts.items()}}


def controls(position, before, after_gate, mask, full_panel, source_sixes):
    old_part = part(before, OLD)
    protocol = {pair for six in source_sixes for pair in combinations(six, 2)
                if RESERVED.isdisjoint(pair)}
    for pair in combinations([name for name in old_part if name != OLD], 2):
        menu = pay(position, pair, FRESH, (mask, "same-part control"))
        outcome = read(menu, QUERY)
        assert outcome != "spent"
        yield {
            "rival": pair,
            "query": outcome,
            "disjoint_from_gate": set(pair).isdisjoint(GATE),
            "same_source_six_and_unreserved": pair in protocol,
            "legal_in_every_checked_prefix": all(read(menu, pair) == "legal" for menu in full_panel),
            "fresh_part_if_refused": part(menu, FRESH) if outcome != "legal" else None,
            "old_permissions": old_permissions(before, after_gate, menu),
        }


def run_literal(fixture, steps, trial):
    from literal_births import prepare, replay

    burn_in = dict(fixture, k=6, probe=steps[0][0], joins=fixture["tape"][:6])
    tape, rank = prepare(burn_in)
    index, rival, expected_actual, expected_forced = trial
    changed_steps = [*steps[:-1], (GATE, rival)]
    for name in range(len(rank) + 1, len(rank) + 1 + 6 * len(steps)):
        rank[name] = name
    probes = {0: [], len(steps): [QUERY]}
    baseline = []
    actual = replay(tape, burn_in, rank, changed_steps, probes, index, baseline)
    forced = replay(tape, burn_in, rank, changed_steps, probes, index, baseline,
                    always_rival_at=(len(steps),))
    assert actual["base_payments"] == forced["base_payments"]
    assert actual["gate_payments"][:-1] == forced["gate_payments"][:-1]
    first = actual["reads_after_gate_payments"][len(steps)][0]
    second = forced["reads_after_gate_payments"][len(steps)][0]
    assert not first["absent"] and not second["absent"]
    assert (first["legal"], second["legal"]) == (expected_actual, expected_forced), (trial, first, second)
    return {"mask": index, "rival": rival, "actual": first, "forced": second}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--literal", action="store_true")
    parser.add_argument("--output", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    sources = {}

    def load(name):
        raw = (PREVIOUS / "results" / name).read_bytes()
        sources[name] = sha256(raw).hexdigest()
        return json.loads(raw)

    fixture = load("gadgets_base_3.json")
    seeds = load("auto_ref_inside_live0_101_121_8.json")
    seed, = [row for row in seeds if row["seed"] == 120]
    gates = seed["gates"][:5]
    assert (*map(tuple, (gates[-1]["probe"], gates[-1]["rival"])), gates[-1]["issued"]) == (
        GATE, RIVAL, FRESH,
    )
    source_sixes = [range(first, first + 6) for first in (33, *(g["issued"] for g in gates[:-1]))]
    masks = {0, 12, 63} if args.pilot else set(range(64))
    panel = sorted(prefix(fixture, gates[:-1], masks))
    assert {mask for mask, _, _ in panel} == masks
    all_before = [menu for _, _, menu in panel]
    results = []
    truth_table = []
    summary = Counter()
    old_counts = Counter()
    scoped = Counter()
    literal_trials = {"recorded_rival": (0, RIVAL, True, False),
                      "recorded_rival_when_gate_refused": (63, RIVAL, True, True)}
    for mask, position, before in panel:
        passed = read(before, GATE) == "legal"
        assert passed == all((mask >> (2 * index)) & 3 != 3 for index in range(3))
        assert read(before, RIVAL) == "legal" and OLD in before
        policy = pay(position, GATE if passed else RIVAL, FRESH, (mask, "policy"))
        rival = pay(position, RIVAL, FRESH, (mask, "recorded rival")) if passed else policy
        after_gate = read(policy, QUERY)
        after_rival = read(rival, QUERY)
        assert "spent" not in (after_gate, after_rival)
        gate_in_old_part = passed and before[GATE[0]] == before[OLD]
        rival_in_old_part = before[RIVAL[0]] == before[OLD]
        policy_in_old_part = gate_in_old_part if passed else rival_in_old_part
        g3 = (mask >> 4) & 3 != 3
        truth_table.append({"mask": mask, "H_legal": passed, "G3_legal": g3,
                            "recorded_rival_in_old_part": rival_in_old_part,
                            "policy_payers_in_old_part": policy_in_old_part,
                            "policy_query_legal": after_gate == "legal",
                            "forced_rival_query_legal": after_rival == "legal"})
        summary["histories"] += 1
        summary["recorded_rival_legal"] += 1
        summary["policy_query_legal"] += after_gate == "legal"
        summary["forced_rival_query_legal"] += after_rival == "legal"
        summary["policy_part_prediction_mismatches"] += policy_in_old_part != (after_gate == "legal")
        summary["forced_rival_part_prediction_mismatches"] += rival_in_old_part != (after_rival == "legal")
        summary["policy_not_G3_or_H_mismatches"] += (not g3 or passed) != (after_gate == "legal")
        summary["forced_rival_not_G3_mismatches"] += (not g3) != (after_rival == "legal")
        if not passed:
            summary["gate_refused"] += 1
            summary["gate_refused_and_rival_in_old_part"] += rival_in_old_part
            summary["gate_refused_and_query_legal_in_both_arms"] += after_gate == after_rival == "legal"
            summary["gate_refused_and_query_refused_in_both_arms"] += after_gate == after_rival == "live apart"
            continue
        assert before[GATE[0]] == before[GATE[1]]
        summary["gate_legal"] += 1
        summary["gate_in_old_part"] += gate_in_old_part
        summary["rival_in_old_part"] += rival_in_old_part
        summary["gate_query_legal"] += after_gate == "legal"
        summary["rival_query_legal_in_gate_histories"] += after_rival == "legal"
        summary["gate_histories_with_query_changed"] += after_gate != after_rival
        old_counts.update(old_permissions(before, policy, rival))
        current_counts = Counter()
        for case in controls(position, before, policy, mask, all_before, source_sixes):
            current_counts["same_part_trials"] += 1
            refused = case["query"] != "legal"
            current_counts["same_part_refusals"] += refused
            trial = (mask, case["rival"], after_gate == "legal", not refused)
            if refused:
                literal_trials.setdefault("same_part_refusal", trial)
            for label, count in case["old_permissions"].items():
                current_counts[f"old_permissions_{label}"] += count
            if case["disjoint_from_gate"]:
                current_counts["disjoint_trials"] += 1
                current_counts["disjoint_refusals"] += refused
                if refused:
                    literal_trials.setdefault("disjoint_refusal", trial)
            if case["legal_in_every_checked_prefix"]:
                current_counts["universal_trials"] += 1
                current_counts["universal_refusals"] += refused
                if case["same_source_six_and_unreserved"]:
                    current_counts["universal_inside_trials"] += 1
                    current_counts["universal_inside_refusals"] += refused
                    if case["disjoint_from_gate"]:
                        label = "universal_inside_disjoint_refusal" if refused else "universal_inside_disjoint_acceptance"
                        literal_trials.setdefault(label, trial)
        scoped.update(current_counts)
        results.append({"mask": mask, "old_part": part(before, OLD),
                        "recorded_rival_part": part(before, RIVAL[0]),
                        "query_after_gate": after_gate, "query_after_rival": after_rival,
                        "same_part_control_counts": current_counts})

    literal = {}
    if args.literal:
        steps = [(tuple(gate["probe"]), tuple(gate["rival"])) for gate in gates]
        for trial in sorted(set(literal_trials.values())):
            literal[str(trial[:2])] = run_literal(fixture, steps, trial)
    report = {
        "seed": 120,
        "sources_sha256": sources,
        "coverage": {"checked_masks": sorted(masks), "total": 64},
        "gate": GATE,
        "rival": RIVAL,
        "query": QUERY,
        "old_part": "Names unpaid before the compared payment that can pay a pair with 334, including 334 itself.",
        "same_part_control": "All pairs in 334's prepayment part that leave 334 unpaid, for each gate-legal history.",
        "counts": summary,
        "old_permissions_pair_history_counts": old_counts,
        "same_part_control_counts": scoped,
        "literal_trials": literal,
        "literal_trial_labels": literal_trials,
        "elapsed_seconds": perf_counter() - start,
        "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss,
    }
    print(json.dumps(report, indent=2))
    if args.output:
        assert not args.pilot
        with (HERE / "seed_check.json").open("x") as output:
            json.dump(dict(report, truth_table=truth_table, gate_legal_histories=results), output, indent=2)
            output.write("\n")


if __name__ == "__main__":
    main()
