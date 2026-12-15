"""Independently replay the step-two rival control from physical incidences."""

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
DEEPER = HERE.parents[1] / "DEEPER-RULES-20261214-001"
sys.path.insert(0, str(DEEPER / "referee-R1"))
from auto_replay import make_base, permissions, read_menus


GATE = (7, 13)
KEPT = {13, 14, 19, 20, 31, 32}
ALL_HISTORIES = (1 << 64) - 1
SOURCE = DEEPER / "results" / "gadgets_base_3.json"
RESULTS = HERE.parent / "results"
CENSUS = RESULTS / "chain_ref_any_step1_any.json"
ARTIFACT = RESULTS / "artifact_check.json"


def canonical_fixture():
    prelude = [(1, 2), (3, 4), (5, 6), (21, 22), (23, 24)]
    sources = (9, 15, 27)
    prelude += [pair for s in sources for pair in ((s, s + 1), (s + 2, s + 3))]
    contributions = list(range(5, 11))
    six_starts = [9 + 6 * i for i in contributions]
    joins = [(a + d, b + d) for a, b in zip(six_starts[::2], six_starts[1::2])
             for d in (4, 5)]
    first_join = 9 + 6 * len(prelude) + 12 * len(contributions)
    first_narrowing = first_join + 6 * len(joins)
    tape = joins.copy()
    for index in range(len(joins)):
        s = first_join + 6 * index
        f = first_narrowing + 24 * index
        tape += [(s, s + 1), (s + 2, s + 3), (s + 4, f), (s + 5, f + 6)]
    decoded = {"prelude": prelude, "contrib": contributions, "tape": tape}
    fixture = json.loads(SOURCE.read_bytes())
    assert json.loads(json.dumps(decoded)) == {key: fixture[key] for key in decoded}
    return decoded


def read_birth(tape, before, parents, six):
    first, second = parents
    assert before.get(first, 0) & (1 << second), parents
    after = read_menus(tape + (parents + six,))
    assert set(after) == (set(before) - set(parents)) | set(six), parents
    return after


def partner_bits(parts):
    bits = {}
    for history, part in enumerate(parts):
        bit = 1 << history
        while part:
            singleton = part & -part
            part ^= singleton
            name = singleton.bit_length() - 1
            bits[name] = bits.get(name, 0) | bit
    return bits


def reads_next_gadget(bits):
    return any(((bits >> history) ^ (bits >> (history ^ (1 << bit)))) & 1
               for bit in (2, 3) for history in range(64) if not history & (1 << bit))


def placement_changes(before, after, parents, six_first):
    old_names = (1 << six_first) - 1
    payers = (1 << parents[0]) | (1 << parents[1])
    losses = gains = 0
    first_loss = first_gain = None
    for history, (old, new) in enumerate(zip(before, after)):
        if new is None:
            continue
        predicted = old[parents[0]] & ~payers
        actual = new[six_first] & old_names
        lost, gained = predicted & ~actual, actual & ~predicted
        losses += lost.bit_count()
        gains += gained.bit_count()
        if lost and first_loss is None:
            first_loss = {"history": history, "old_name": (lost & -lost).bit_length() - 1}
        if gained and first_gain is None:
            first_gain = {"history": history, "old_name": (gained & -gained).bit_length() - 1}
    return {"losses": losses, "gains": gains, "first_loss": first_loss, "first_gain": first_gain}


def examine(rival, tapes, before, gate_arms, gate_bits, gate_before, private, six):
    rival_arms = tuple(read_birth(tape, menu, rival, six)
                       for tape, menu in zip(tapes, before))
    mixed_arms = tuple(gate if gate is not None else control
                       for gate, control in zip(gate_arms, rival_arms))
    surviving = set.intersection(*(set(arm) for arm in mixed_arms + rival_arms))
    existing = surviving - private - set(six)
    assert all(all(arm[u] == arm[six[0]] for u in six) for arm in mixed_arms + rival_arms)
    mixed = partner_bits(arm[six[0]] for arm in mixed_arms)
    control = partner_bits(arm[six[0]] for arm in rival_arms)
    rival_before = partner_bits(menu[rival[0]] for menu in before)
    assert all(menu[rival[0]] == menu[rival[1]] for menu in before)

    groups = Counter()
    diag = Counter(dict.fromkeys(("legal somewhere", "enabled somewhere", "strictly enabled",
                                  "reads the new gadget", "enabled somewhere and reads the new gadget"), 0))
    fresh_pairs = len(six) * (len(six) - 1) // 2
    diag["pairs with a fresh name"] = len(six) * len(existing) + fresh_pairs
    diag["legal somewhere"] = fresh_pairs
    candidates = []
    same_part_history_count = 0
    same_part_candidate_count = 0
    same_part_enabled_histories = 0
    prediction_errors = Counter(dict.fromkeys(("mixed_false_positive", "mixed_false_negative",
                                               "rival_false_positive", "rival_false_negative"), 0))
    first_prediction_error = None
    for name in sorted(existing):
        legal = mixed.get(name, 0)
        if legal == 0:
            continue
        rival_legal = control.get(name, 0)
        enabled = legal & gate_bits & ~rival_legal
        strict = legal == enabled
        reads = reads_next_gadget(legal)
        same_part = enabled & rival_before.get(name, 0)
        same_part_enabled_histories += same_part.bit_count() * len(six)
        diag["legal somewhere"] += len(six)
        diag["enabled somewhere"] += len(six) * bool(enabled)
        diag["strictly enabled"] += len(six) * strict
        diag["reads the new gadget"] += len(six) * reads
        diag["enabled somewhere and reads the new gadget"] += len(six) * bool(enabled and reads)
        if strict and reads:
            same_part_candidate_count += bool(same_part) * len(six)
            same_part_history_count += same_part.bit_count() * len(six)
            groups[legal.bit_count()] += len(six)
            rival_prediction = rival_before.get(name, 0)
            mixed_prediction = (gate_before.get(name, 0) & gate_bits) | (rival_prediction & ~gate_bits)
            errors = {"mixed_false_positive": mixed_prediction & ~legal,
                      "mixed_false_negative": legal & ~mixed_prediction,
                      "rival_false_positive": rival_prediction & ~rival_legal,
                      "rival_false_negative": rival_legal & ~rival_prediction}
            for kind, pattern in errors.items():
                prediction_errors[kind] += pattern.bit_count() * len(six)
                if pattern and first_prediction_error is None:
                    first_prediction_error = {"rival": rival, "pair": (six[0], name),
                                              "error": kind, "history": (pattern & -pattern).bit_length() - 1}
            candidates.append({"old": name, "gate_arm_legal_hex": f"{legal:016x}",
                               "rival_arm_legal_hex": f"{rival_legal:016x}",
                               "gate_arm_parent_part_prediction_hex": f"{mixed_prediction:016x}",
                               "rival_arm_parent_part_prediction_hex": f"{rival_prediction:016x}",
                               "rival_in_old_part_before_on_legal_hex": f"{same_part:016x}"})

    return {"rival": rival, "candidates": len(six) * len(candidates), "diag": dict(diag),
            "candidates_with_rival_in_y_part": same_part_candidate_count,
            "candidate_histories_with_rival_in_y_part": same_part_history_count,
            "enabled_pair_histories_with_rival_in_y_part_even_if_nonstrict": same_part_enabled_histories,
            "rival_birth_placement_changes": placement_changes(before, rival_arms, rival, six[0]),
            "candidate_pair_history_parent_part_prediction_errors": dict(prediction_errors),
            "first_candidate_prediction_error": first_prediction_error,
            "histories_when_legal_histogram": dict(groups), "old_names": candidates}


def literal_control(fixture, six, sample_rows):
    """Check one candidate's positive and negative cases by literal projection."""
    from literal_births import prepare, replay

    row = next(row for row in sample_rows if row["first_candidate_prediction_error"])
    example = row["first_candidate_prediction_error"]
    assert example["error"] == "mixed_false_positive"
    candidate = example["pair"]
    detail = next(detail for detail in row["old_names"] if detail["old"] == candidate[1])
    positive_bits = int(detail["gate_arm_legal_hex"], 16)
    positive_history = (positive_bits & -positive_bits).bit_length() - 1
    fixture = {**fixture, "k": 6, "probe": GATE, "joins": fixture["tape"][:6]}
    tape, rank = prepare(fixture)
    rank.update({name: name for name in six})
    steps = [(GATE, row["rival"])]
    probes = {0: [(GATE[0], candidate[1]), (row["rival"][0], candidate[1])], 1: [candidate]}
    checks = []
    baseline = []
    for index in (example["history"], positive_history):
        for force in (False, True):
            trace = replay(tape, fixture, rank, steps, probes, index, baseline,
                           always_rival_at=(1,) if force else ())
            old, rival_old = trace["reads_after_gate_payments"][0]
            (new,) = trace["reads_after_gate_payments"][1]
            assert not old["absent"] and not rival_old["absent"] and not new["absent"]
            assert old["legal"] and not rival_old["legal"]
            assert new["legal"] == (index == positive_history and not force)
            check = trace["gate_payments"][0]
            assert check["gate"]["legal"] and check["rival"]["legal"]
            assert check["paid"]["pair"] == (row["rival"] if force else GATE)
            checks.append({"history": index, "ways": trace["ways"], "paid": check["paid"],
                           "before": [old, rival_old], "after": new,
                           "seconds": round(trace["elapsed_seconds"], 3)})
    return checks


def run(limit):
    start = perf_counter()
    fixture = canonical_fixture()
    tapes, private = make_base(fixture)
    before = tuple(map(read_menus, tapes))
    gate_bits = permissions(before, GATE)
    gate_before = partner_bits(menu[GATE[0]] for menu in before)
    first_fresh = 9 + 6 * (len(tapes[0]) - 1)
    six = tuple(range(first_fresh, first_fresh + 6))
    gate_arms = tuple(read_birth(tape, menu, GATE, six) if (gate_bits >> history) & 1 else None
                      for history, (tape, menu) in enumerate(zip(tapes, before)))
    gate_placement_changes = placement_changes(before, gate_arms, GATE, six[0])
    names = sorted(set.intersection(*map(set, before)) - private - KEPT - set(GATE))
    rivals = [rival for rival in combinations(names, 2) if permissions(before, rival) == ALL_HISTORIES]
    sample = rivals[::len(rivals) // 40][:40]
    sample_set = set(sample)
    replay_order = sample + [rival for rival in rivals if rival not in sample_set]
    census = json.loads(CENSUS.read_bytes())
    assert rivals == [tuple(row["rival1"]) for row in census["step2"]]
    assert len(rivals) == census["pool1"]
    sampled_controls = json.loads(ARTIFACT.read_bytes())["enabling_chain_step2"]
    assert sample == [tuple(row["rival"]) for row in sampled_controls]
    original = {tuple(row["rival1"]): row for row in census["step2"]}
    sample_index = {rival: record for rival, record in zip(sample, sampled_controls)}
    setup_seconds = perf_counter() - start

    rows = []
    histogram = Counter()
    prediction_errors = Counter()
    for rival in replay_order[:limit]:
        row = examine(rival, tapes, before, gate_arms, gate_bits, gate_before, private, six)
        assert row["candidates"] == original[rival]["candidates"], (row, original[rival])
        assert row["diag"] == original[rival]["diag"], (row, original[rival])
        if rival in sample_index:
            control = sample_index[rival]
            assert row["candidates"] == control["candidates"], (row, control)
            assert row["candidates_with_rival_in_y_part"] == control["candidates_with_rival_in_y_part"], (row, control)
        histogram.update(row["histories_when_legal_histogram"])
        prediction_errors.update(row["candidate_pair_history_parent_part_prediction_errors"])
        rows.append(row)

    sample_rows = rows[:len(sample)]
    sample_prediction_errors = Counter()
    for row in sample_rows:
        sample_prediction_errors.update(row["candidate_pair_history_parent_part_prediction_errors"])
    literal_checks = literal_control(fixture, six, sample_rows) if len(sample_rows) == len(sample) else []
    return {"inputs_sha256": {path.name: sha256(path.read_bytes()).hexdigest()
                               for path in (SOURCE, CENSUS, ARTIFACT)},
            "policies": {"gate_arm": "Pay the gate where legal and the rival in every other history.",
                         "rival_arm": "Pay the rival in every history."},
            "history_encoding": "Bit h of a hex mask indicates history h. A set bit j of h selects way B in contribution j.",
            "sample_rule": "Every 35th pair from the lexicographically ordered rival pool, taking the first 40.",
            "histories": len(tapes), "gate": GATE, "gate_legal_histories": gate_bits.bit_count(),
            "gate_legal_hex": f"{gate_bits:016x}", "fresh_six": six, "rival_pool": len(rivals),
            "replayed": len(rows), "sample_replayed": min(len(rows), len(sample)),
            "candidate_counts": dict(Counter(row["candidates"] for row in rows)),
            "histories_when_legal_histogram": dict(histogram),
            "gate_birth_placement_changes": gate_placement_changes,
            "rival_birth_placement_losses": sum(row["rival_birth_placement_changes"]["losses"] for row in rows),
            "rival_birth_placement_gains": sum(row["rival_birth_placement_changes"]["gains"] for row in rows),
            "candidates_with_rival_in_y_part": sum(row["candidates_with_rival_in_y_part"] for row in rows),
            "candidate_histories_with_rival_in_y_part": sum(row["candidate_histories_with_rival_in_y_part"] for row in rows),
            "enabled_pair_histories_with_rival_in_y_part_even_if_nonstrict":
                sum(row["enabled_pair_histories_with_rival_in_y_part_even_if_nonstrict"] for row in rows),
            "candidate_pair_history_parent_part_prediction_errors": dict(prediction_errors),
            "first_candidate_prediction_error": next((row["first_candidate_prediction_error"] for row in rows
                                                       if row["first_candidate_prediction_error"]), None),
            "sample_candidate_pair_history_parent_part_prediction_errors": dict(sample_prediction_errors),
            "literal_projection_checks": literal_checks,
            "sample": sample_rows,
            "setup_seconds": round(setup_seconds, 3),
            "seconds": round(perf_counter() - start, 3),
            "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=1402)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 1402:
        parser.error("limit must be in 1..1402")
    result = run(args.limit)
    if args.write:
        with (HERE / "step_two.json").open("x") as output:
            json.dump(result, output, indent=2)
            output.write("\n")
    detail = {"sample", "literal_projection_checks"}
    print(json.dumps({key: value for key, value in result.items() if key not in detail}, indent=2))


if __name__ == "__main__":
    main()
