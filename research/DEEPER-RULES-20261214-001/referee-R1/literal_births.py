"""Replay the saved payments by joining eight-place primitives and forgetting payers.

The input records give the common tape, private contribution positions, and
gate/rival pairs. Only the computed permissions choose which pair to pay.
The recorded gate bits and rule tables are used after replay for comparison.
"""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


STUDY = Path(__file__).resolve().parents[1]
PREVIOUS = STUDY.parent / "THREE-INPUTS-20261214-001"
sys.path.insert(0, str(PREVIOUS / "referee-R2"))
from literal_replay import (  # noqa: E402
    ALLOWED_WEIGHTS,
    Birth,
    Diagram,
    SEED,
    Solver,
    append_birth,
    mask,
    match_history,
    physical_clauses,
    prepare,
    truth_table_validation,
)


RESULT_FILES = {
    2: {2: "levels_ref_g2_g2_two_gates.json"},
    3: {4: "levels_ref_g3_g3_three_levels.json", 5: "levels_ref_g3_g3_four_levels.json"},
}


def fixture_path(filename):
    path = STUDY / "results" / filename
    if filename.startswith("levels_ref_") and not path.is_file():
        return path.with_stem(path.stem + "_live0")
    return path


def missing_word(diagram, root, flip):
    """Find a word whose two-flip and itself both fail the projected relation."""
    nodes = diagram.nodes
    stop = sys.maxsize
    no_word = set()

    def search(left, right):
        if left == 1 or right == 1:
            return None
        if left == right == 0:
            return 0
        key = (left, right)
        if key in no_word:
            return None
        left_name = nodes[left][0] if left else stop
        right_name = nodes[right][0] if right else stop
        name = min(left_name, right_name)
        left_low, left_high = nodes[left][1:] if left_name == name else (left, left)
        right_low, right_high = nodes[right][1:] if right_name == name else (right, right)
        if name in flip:
            right_low, right_high = right_high, right_low
        word = search(left_low, right_low)
        if word is not None:
            return word
        word = search(left_high, right_high)
        if word is not None:
            return word | (1 << (name - 1))
        no_word.add(key)
        return None

    return search(root, root)


class LiteralHistory:
    def __init__(self, rank, physical):
        self.rank = rank
        self.physical = physical
        self.diagram = Diagram()
        self.root = self.diagram.primitive(tuple(rank[name] for name in SEED))
        self.swaps = {}
        self.live = set(SEED)
        self.next_name = len(SEED) + 1

    def query(self, named_pair):
        pair = tuple(self.swaps.get(name, name) for name in named_pair)
        assert len(set(pair)) == 2, pair
        absent = [name for name, payer in zip(named_pair, pair) if payer not in self.live]
        record = {"pair": named_pair, "absent": absent, "legal": False}
        if absent:
            return record

        flipped = tuple(self.rank[name] for name in pair)
        word = missing_word(self.diagram, self.root, flipped)
        assert self.diagram.meet(self.root, flipped) == (word is not None), pair
        if word is None:
            return record
        ones = {name for name in self.live if word & (1 << (self.rank[name] - 1))}
        assert word == mask(self.rank[name] for name in ones)
        for missing in (ones, ones.symmetric_difference(pair)):
            assert not self.diagram.allows(self.root, mask(self.rank[name] for name in missing))
            assumptions = [name if name in missing else -name for name in sorted(self.live)]
            assert not self.physical.solve(assumptions=assumptions), (pair, missing)
        return {**record, "legal": True, "physical_missing_word_ones_mask": hex(mask(ones))}

    def pay(self, test):
        assert test["legal"] and not test["absent"], test
        pair = tuple(self.swaps.get(name, name) for name in test["pair"])
        fresh = tuple(range(self.next_name, self.next_name + 6))
        assert set(pair) <= self.live
        self.root = append_birth(self.diagram, self.root, Birth(pair, fresh), self.rank, self.physical)
        assert self.root not in (0, 1) and self.diagram.allows(self.root, 0)
        self.live.difference_update(pair)
        self.live.update(fresh)
        self.next_name += 6
        assert len(self.live) == len(SEED) + 4 * ((self.next_name - len(SEED) - 1) // 6)
        return {**test, "physical_payers": pair, "issued_first_name": fresh[0]}


def indexed_pairs(rows):
    return {tuple(sorted(row["pair"])): row for row in rows}


def replay(tape, base, rank, steps, probes, index, baseline, *, always_rival_at=()):
    started = perf_counter()
    k = len(tape.contributions)
    label = "".join("B" if index & (1 << place) else "A" for place in range(k))
    base_payments = []
    gate_payments = []
    with Solver(name="g4", bootstrap_with=list(physical_clauses(SEED))) as physical:
        history = LiteralHistory(rank, physical)
        for birth_index, (birth, new_swaps) in enumerate(match_history(tape, base, label)):
            assert history.next_name == birth.fresh[0]
            # The fixture supplies physical payers inside the private choices.
            # The existing swaps there are from earlier, disjoint contributions.
            assert all(history.swaps.get(name, name) == name for name in birth.pair)
            test = history.query(birth.pair)
            assert test["legal"], (label, birth_index + 1, test)
            base_payments.append(history.pay(test))
            assert history.swaps.keys().isdisjoint(new_swaps)
            assert all(new_swaps[value] == name and tape.groups[name] == tape.groups[value]
                       for name, value in new_swaps.items())
            history.swaps.update(new_swaps)
            matched = mask(history.swaps.get(name, name) for name in history.live)
            if len(baseline) == birth_index:
                baseline.append(matched)
            assert matched == baseline[birth_index], (label, birth_index + 1)

        reads = {0: [history.query(pair) for pair in probes[0]]}
        for step, (probe, rival) in enumerate(steps, 1):
            trial = history.query(probe)
            alternative = history.query(rival)
            selected = trial if trial["legal"] and step not in always_rival_at else alternative
            assert selected["legal"], (label, step, trial, alternative)
            paid = history.pay(selected)
            gate_payments.append({"gate": trial, "rival": alternative, "paid": paid})
            if step in probes:
                reads[step] = [history.query(pair) for pair in probes[step]]

        assert physical.solve(assumptions=[-name for name in sorted(rank)])
        return {
            "index": index,
            "ways": label,
            "private_name_swaps": [(a, b) for a, b in sorted(history.swaps.items()) if a < b],
            "base_payments": base_payments,
            "gate_payments": gate_payments,
            "reads_after_gate_payments": reads,
            "unpaid_after_last_payment_mask": hex(mask(history.live)),
            "diagram_nodes_created": len(history.diagram.nodes),
            "elapsed_seconds": perf_counter() - started,
        }


def compare(histories, surveys, group_count):
    """Compare all recorded representatives and check the named Boolean rules."""
    by_stage = {stage: Counter() for stage in (0, *surveys)}
    gate_counts = [Counter() for _ in range(max(surveys))]
    named = {}
    for history in histories:
        index = history["index"]
        label = history["ways"]
        first = ["A" in label[2 * j:2 * j + 2] for j in range(group_count)]
        g1, g2 = first[:2]
        q = g2 and not g1
        r = group_count == 3 and first[2] and q
        predicted = [*first, q, r] if group_count == 3 else first

        payments = history["gate_payments"]
        assert [payment["gate"]["legal"] for payment in payments] == predicted, label
        for counts, payment in zip(gate_counts, payments, strict=True):
            for category in ("gate", "rival"):
                test = payment[category]
                counts[f"{category}_available"] += not test["absent"]
                counts[f"{category}_legal"] += test["legal"]
            counts["gate_paid" if payment["gate"]["legal"] else "rival_paid"] += 1

        stages = {stage: indexed_pairs(rows) for stage, rows in history["reads_after_gate_payments"].items()}
        assert [row["legal"] for row in stages[0].values()] == first, label
        expected = (
            {2: {(20, 219): q, (26, 219): not g1}}
            if group_count == 2 else
            {4: {(36, 328): r, (36, 339): q and not first[2],
                 (327, 328): first[2] and not q, (327, 339): not first[2] and not q},
             5: {(36, 37): g2 and not r, (38, 330): not g1 and not r}}
        )
        for stage, pairs in expected.items():
            for pair, prediction in pairs.items():
                test = stages[stage][pair]
                assert test["legal"] == prediction, (label, stage, pair)
                counts = named.setdefault(stage, {}).setdefault(str(pair), Counter())
                counts["available"] += not test["absent"]
                counts["legal"] += test["legal"]

        for stage, fixture in surveys.items():
            actual_gates = [payment["gate"]["legal"] for payment in payments[:stage]]
            assert actual_gates == [gate["bits"][index] for gate in fixture["gates"]], (label, stage)
            assert [p["paid"]["issued_first_name"] for p in payments[:stage]] == [
                gate["issued"] for gate in fixture["gates"]
            ], (label, stage)
            for rule in fixture["rules"]:
                entries, = rule["table"]
                table = {tuple(bits): value for bits, value in entries}
                prediction = table[tuple(actual_gates[j] for j in rule["gates"])]
                for pair in rule["pairs"]:
                    assert stages[stage][tuple(sorted(pair))]["legal"] == prediction, (label, stage, pair)

        for stage, tests in stages.items():
            for test in tests.values():
                by_stage[stage]["tested"] += 1
                by_stage[stage]["available"] += not test["absent"]
                by_stage[stage]["legal"] += test["legal"]
    return {"gate_queries": gate_counts, "stage_queries": by_stage, "named_outcomes": named}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gadgets", choices=(2, 3), type=int)
    parser.add_argument("--indices", type=int, nargs="+")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    g = args.gadgets
    sources = {}

    def fixture(filename):
        raw = fixture_path(filename).read_bytes()
        sources[filename] = sha256(raw).hexdigest()
        return json.loads(raw)

    surveys = {stage: fixture(filename) for stage, filename in RESULT_FILES[g].items()}
    steps = [tuple(map(tuple, step)) for step in surveys[max(surveys)]["steps"]]
    base = fixture(f"gadgets_base_{g}.json")
    base.update(k=2 * g, probe=steps[0][0], joins=base["tape"][:2 * g])
    tape, rank = prepare(base)
    assert len(steps) == max(surveys)
    for name in range(len(rank) + 1, len(rank) + 1 + 6 * len(steps)):
        rank[name] = name
    probes = {
        stage: sorted({tuple(sorted(pair)) for rule in data["rules"] for pair in rule["pairs"]})
        for stage, data in surveys.items()
    }
    probes[0] = [probe for probe, _ in steps[:g]]

    control = truth_table_validation()
    full_count = 1 << base["k"]
    indices = args.indices if args.indices is not None else list(range(full_count))
    assert len(indices) == len(set(indices)) and all(0 <= i < full_count for i in indices)
    baseline = []
    histories = []
    for index in indices:
        result = replay(tape, base, rank, steps, probes, index, baseline)
        histories.append(result)
        print(f"{result['ways']}: {len(result['base_payments'])} base births, {len(steps)} gate payments, "
              f"{result['diagram_nodes_created']} nodes, {result['elapsed_seconds']:.3f} s", flush=True)
    comparisons = compare(histories, surveys, g)
    witnesses = (item for history in histories for item in (
        *history["base_payments"],
        *(test[name] for test in history["gate_payments"] for name in ("gate", "rival")),
        *(test for tests in history["reads_after_gate_payments"].values() for test in tests),
    ))
    max_time = max(history["elapsed_seconds"] for history in histories)
    report = {
        "gadgets": g,
        "coverage": {"checked": len(histories), "total": full_count,
                     "unrun_indices": sorted(set(range(full_count)).difference(indices))},
        "sources_sha256": sources,
        "primitive_allowed_weights": ALLOWED_WEIGHTS,
        "definition": "A pair is legal when it is unpaid and some unpaid word and its exact two-flip are both missing.",
        "witness_encoding": "Bit i-1 represents physical name i. A second missing word is obtained by flipping both payers.",
        "truth_table_control": control,
        "matching_before_gate_payments": [hex(allowed) for allowed in baseline],
        "births_checked": len(histories) * (len(baseline) + len(steps)),
        "physical_cnf_missing_word_checks": 2 * sum(item["legal"] for item in witnesses),
        "comparisons": comparisons,
        "histories": histories,
        "elapsed_seconds": perf_counter() - started,
        "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss,
        "full_panel_seconds_at_slowest_replayed_history_rate": full_count * max_time,
    }
    print(json.dumps({key: value for key, value in report.items() if key in (
        "coverage", "births_checked", "physical_cnf_missing_word_checks", "comparisons",
        "elapsed_seconds", "peak_rss_kib", "full_panel_seconds_at_slowest_replayed_history_rate",
    )}), flush=True)
    if args.output is not None:
        assert args.output.resolve().parent == Path(__file__).resolve().parent
        with args.output.open("x") as output:
            output.write(json.dumps(report, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
