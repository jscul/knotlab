"""Replay five named losses using the referee's eight-name law."""

import argparse
import json
import math
import random
import resource
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import law
from factor_audit import audit_block


RESEARCH = Path(__file__).resolve().parents[2]
STUDY = RESEARCH / "DEEP-PARTS-20261214-001"
TAPES = RESEARCH / "KEPT-CHANGES-20261214-001/results/tapes"
CASES = ("103:213", "105:33", "106:135", "110:89", "83-tape:35")
BINDING = {"103:213": (581,), "106:135": (480,), "110:89": (213, 218)}


@dataclass(frozen=True)
class Birth:
    index: int
    inputs: tuple[int, int]
    fresh: tuple[int, ...]


def load_case(case):
    source, index = case.split(":")
    if source == "83-tape":
        path = RESEARCH / "CARRY-CAUSES-20261213-001/replay/recharge.json"
        rows = list(json.loads(path.read_text())["actual_rows"].values())
        assert len(rows) == 83
    else:
        tape = json.loads((TAPES / f"tape_name_{source}.json").read_text())
        assert tape["seed"] == int(source) and tape["weighting"] == "name"
        rows = tape["rows"]
        assert len(rows) == 1500
    births = tuple(Birth(i, tuple(row[:2]), tuple(row[2:])) for i, row in enumerate(rows, 1))
    names = set(range(1, 9))
    for birth in births:
        assert len(birth.fresh) == len(set(birth.fresh)) == 6
        assert not names.intersection(birth.fresh)
        names.update(birth.fresh)
    return births, int(index)


class Parts:
    def __init__(self, parts):
        self.live = {}
        self.owner = {}
        self.next_id = 0
        for part in parts:
            self.add(part)

    def add(self, part):
        self.live[self.next_id] = part
        for name in part.names:
            assert name not in self.owner
            self.owner[name] = self.next_id
        self.next_id += 1

    def fork(self):
        clone = Parts(())
        clone.live = self.live.copy()
        clone.owner = self.owner.copy()
        clone.next_id = self.next_id
        return clone

    def pay(self, birth, step=law.step):
        first, second = birth.inputs
        key = self.owner[first]
        assert self.owner[second] == key
        old = self.live[key]
        results = step(old, first, second, birth.fresh)
        remaining = set(old.names).difference(birth.inputs).union(birth.fresh)
        assert remaining == {name for part in results for name in part.names}
        del self.live[key]
        for name in old.names:
            del self.owner[name]
        for part in results:
            self.add(part)
        return results


def pair_count(counts):
    total = sum(counts)
    return (total * total - sum(count * count for count in counts)) // 2


class Replay:
    def __init__(self, rows, watch):
        self.actual = Parts((law.seed_part(),))
        for birth in rows[:watch - 1]:
            self.actual.pay(birth)
        self.focal = rows[watch - 1]
        assert self.focal.index == watch
        old = self.actual.live[self.actual.owner[self.focal.inputs[0]]]
        self.replayed = Parts((old,))
        self.withheld_receipts = dict.fromkeys(self.focal.fresh, watch)
        following = sorted(self.actual.pay(self.focal), key=lambda part: (len(part.names), min(part.names)))
        self.historic_labels = {name: label for label, part in enumerate(following) for name in part.names}
        self.live_labels = self.historic_labels.copy()
        self.family_births = 0
        self.global_birth = watch
        self.first_actions = {}
        self.initial_sides = [sorted(part.names) for part in following]
        self.direct = self.count_common()[0]
        self.emptying = None

    def fork(self):
        clone = object.__new__(Replay)
        clone.__dict__ = self.__dict__.copy()
        clone.actual = self.actual.fork()
        clone.replayed = self.replayed.fork()
        clone.withheld_receipts = self.withheld_receipts.copy()
        clone.live_labels = self.live_labels.copy()
        clone.historic_labels = self.historic_labels.copy()
        clone.first_actions = self.first_actions.copy()
        return clone

    def count_common(self):
        by_part = defaultdict(Counter)
        homes = {}
        common_per_label = Counter()
        for name, label in self.live_labels.items():
            if name in self.withheld_receipts:
                assert name not in self.replayed.owner
                continue
            in_fact = self.actual.owner[name]
            in_replay = self.replayed.owner[name]
            assert homes.setdefault(in_fact, in_replay) == in_replay
            by_part[in_replay][label] += 1
            common_per_label[label] += 1
        direct = sum(pair_count(tuple(counts.values())) for counts in by_part.values())
        return direct, by_part, common_per_label

    def advance(self, birth):
        self.global_birth = birth.index
        self.actual.pay(birth)
        first, second = birth.inputs
        if first not in self.live_labels:
            assert second not in self.live_labels
            return None
        label = self.live_labels.pop(first)
        assert self.live_labels.pop(second) == label
        self.family_births += 1
        self.first_actions.setdefault(label, (self.family_births, birth.index))
        self.live_labels.update(dict.fromkeys(birth.fresh, label))
        self.historic_labels.update(dict.fromkeys(birth.fresh, label))

        absent = tuple(name for name in birth.inputs if name in self.withheld_receipts)
        if absent:
            self.withheld_receipts.update(dict.fromkeys(birth.fresh, birth.index))
        else:
            self.replayed.pay(birth)
        prior = self.direct
        self.direct = self.count_common()[0]
        if prior == 0:
            assert self.direct == 0
        if prior and not self.direct:
            self.emptying = {
                "family_birth": self.family_births, "global_birth": birth.index,
                "kind": "used up" if absent else "healed",
            }
        return absent


def replay_state(rows, watch, horizon=None):
    """Return the named replay at a family-birth horizon, or by the tape end."""
    state = Replay(rows, watch)
    for birth in rows[watch:]:
        state.advance(birth)
        if horizon is not None and state.family_births >= horizon:
            break
    return state


def projected_missing_counts(block, visible):
    """Count a projection of missing words by its full-word parity options.

    The three counts are for even-only, odd-only and either completion.
    This projects the missing relation itself, not the allowed states.
    """
    if len(visible) == len(block.names):
        return (*block.physical_counts, 0)
    bdd = law.BDD
    full = block.physical_root()
    hidden = set(block.names).difference(visible)
    halves = [bdd.forget(bdd.and_(full, bdd.parity(block.names, p)), hidden) for p in (0, 1)]
    fibers = dict.fromkeys(visible, (1, 1))
    cardinalities = [sum(bdd.parity_counts(root, fibers))
                     for root in (*halves, bdd.and_(*halves))]
    even, odd, either = cardinalities
    return even - either, odd - either, either


def missing_part_count(block_counts, parity):
    totals = [1, 0, 0]
    for counts in block_counts:
        updated = [0, 0, 0]
        for left, left_count in enumerate(totals, 1):
            for right, right_count in enumerate(counts, 1):
                together = 3 if 3 in (left, right) else (1 if left == right else 2)
                updated[together - 1] += left_count * right_count
        totals = updated
    return totals[parity] + totals[2]


def horizon_snapshot(state):
    _, by_part, _ = state.count_common()
    snapshots = []
    for pid, counts_by_label in by_part.items():
        if len(counts_by_label) < 2:
            continue
        part = state.replayed.live[pid]
        projections = defaultdict(list)
        both_labels = []
        other_hidden_name_blocks = []
        hidden_names = {}
        for block in part.blocks:
            groups = {label: set() for label in counts_by_label}
            for name in block.names:
                if name in state.live_labels:
                    groups[state.live_labels[name]].add(name)
            common = set().union(*groups.values())
            hidden = sorted(set(block.names) - common)
            profiles = projected_missing_counts(block, common)
            projections["all"].append(profiles)
            by_label = {}
            for label, names in groups.items():
                counts = projected_missing_counts(block, names)
                by_label[label] = sum(counts)
                projections[label].append(counts)
            spans_labels = sum(map(bool, groups.values())) >= 2
            if hidden:
                hidden_names.update({name: state.historic_labels.get(name) for name in hidden})
            if spans_labels or hidden:
                details = {
                    "name_count": len(block.names), "variable_count": len(block.groups),
                    "compressed_word_count": block.word_count, "block_parities": block.parities,
                    "groups": block.groups, "common_by_label": {label: sorted(names) for label, names in groups.items()},
                    "hidden_names": hidden, "projected_missing_counts_even_only_odd_only_either": profiles,
                    "physical_missing_counts_even_odd": block.physical_counts,
                    "projected_missing_word_count_by_label": by_label,
                }
                if spans_labels:
                    variables = tuple(group if len(group) > 1 else group[0] for group in block.groups)
                    details["factor"] = audit_block(variables, block.words)
                    details["common_missing_relation_is_product_across_labels"] = sum(profiles) == math.prod(by_label.values())
                    both_labels.append(details)
                else:
                    other_hidden_name_blocks.append(details)
        common_joint = missing_part_count(projections["all"], part.parity)
        common_product = math.prod(missing_part_count(projections[label], part.parity) for label in counts_by_label)
        snapshots.append({
            "part_names": len(part.names), "part_parity": part.parity, "blocks": len(part.blocks),
            "common_by_label": dict(counts_by_label), "hidden_names_with_historic_label": hidden_names,
            "both_label_blocks": both_labels, "other_hidden_name_blocks": other_hidden_name_blocks,
            "projected_missing_word_count": common_joint,
            "product_of_label_missing_word_counts": common_product,
            "common_missing_relation_is_product_across_labels": common_joint == common_product,
            "parity_absorbed_for_all_common_block_word_combinations": common_joint == math.prod(map(sum, projections["all"])),
        })
    return {"family_birth": state.family_births, "global_birth": state.global_birth,
            "first_actions": state.first_actions.copy(), "direct_pairs": state.direct, "parts_with_both_labels": snapshots}


def check_payment(state, binding, selected, partner):
    altered = state.fork()
    fresh_start = 9 + 6 * state.global_birth
    fresh = tuple(range(fresh_start, fresh_start + 6))
    absent = altered.advance(Birth(state.global_birth + 1, (selected, partner), fresh))
    assert absent is not None
    return {
        "partner": partner, "consumed_names": [selected, partner], "fresh": fresh,
        "global_birth": altered.global_birth, "family_birth": altered.family_births,
        "applied_on_replay": not absent, "withheld_input_births": {n: state.withheld_receipts[n] for n in absent},
        "direct_pairs_before": state.direct, "direct_pairs_after": altered.direct,
        "common_by_label_after": dict(altered.count_common()[2]), "emptying": altered.emptying,
        "binding_names_still_live_on_replay": [n for n in binding if n in altered.replayed.owner],
        "binding_names_still_common": [n for n in binding if n in altered.live_labels and n in altered.replayed.owner],
    }


def reproduce_draw(rows, seed, selected):
    from draw import record_step

    actual = Parts((law.seed_part(),))
    for birth in rows:
        actual.pay(birth, step=record_step)
    names = actual.live[actual.owner[selected]].names
    random_draw = random.Random(seed)
    return [next_partner(random_draw, selected, names) for _ in range(5)]


def next_partner(random_draw, selected, names):
    while True:
        partner = random_draw.choice(names)
        if partner != selected:
            return partner


def common_legal_partners(state, selected):
    actual = state.actual.live[state.actual.owner[selected]]
    replayed = state.replayed.live[state.replayed.owner[selected]]
    candidates = sorted(set(actual.names).intersection(replayed.names) - {selected})
    fresh = tuple(range(9 + 6 * state.global_birth, 15 + 6 * state.global_birth))
    return [name for name in candidates if law.step(actual, selected, name, fresh)
            and law.step(replayed, selected, name, fresh)]


def audit_case(case):
    rows, watch = load_case(case)
    state = Replay(rows, watch)
    report = {"focal_birth": watch, "held_inputs": state.focal.inputs, "held_outputs": state.focal.fresh,
              "initial_side_sizes": [len(side) for side in state.initial_sides],
              "initial_direct_pairs": state.direct, "checkpoints": {}}
    for birth in rows[watch:]:
        prior = state.family_births
        state.advance(birth)
        if prior < state.family_births and state.family_births in (60, 120, 240):
            report["checkpoints"][state.family_births] = {
                "global_birth": state.global_birth, "direct_pairs": state.direct,
                "common_by_label": dict(state.count_common()[2]),
            }
            if state.family_births == 240:
                report["side_look"] = horizon_snapshot(state)
        if case == "105:33" and birth.index in (733, 734):
            report[f"after_global_birth_{birth.index}"] = {"family_birth": state.family_births, "direct_pairs": state.direct}
    if "side_look" not in report:
        report["side_look"] = horizon_snapshot(state)
    report["tape_end"] = {"global_birth": state.global_birth, "family_birth": state.family_births,
                          "direct_pairs": state.direct, "emptying": state.emptying,
                          "common_by_label": dict(state.count_common()[2])}
    if case not in BINDING:
        return report

    binding = BINDING[case]
    selected = binding[0]
    assert set(binding).issubset(state.replayed.owner) and set(binding).issubset(state.live_labels)
    report["payments_of_binding_names_on_tape"] = [
        birth.index for birth in rows if set(birth.inputs).intersection(binding)
    ]
    published = json.loads((STUDY / "results/pay_b.json").read_text())[case]
    assert published["b"] == selected
    actual_part = state.actual.live[state.actual.owner[selected]]
    recorded = [trial["partner"] for trial in published["trials"].values()]
    generated = reproduce_draw(rows, int(case.split(":")[0]), selected)
    interventions = {
        "fact_part_names": len(actual_part.names), "regenerated_partner_draw": generated,
        "regenerated_matches_record": generated == recorded,
        "recorded_trials": [check_payment(state, binding, selected, name) for name in recorded],
    }
    report["payment_interventions"] = interventions
    if case == "106:135":
        partners = common_legal_partners(state, selected)
        interventions["common_legal_partner_count"] = len(partners)
        controls = [check_payment(state, binding, selected, name) for name in partners]
        assert all(trial["applied_on_replay"] for trial in controls)
        interventions["retained_partner_controls"] = controls
        interventions["retained_control_pair_count_distribution"] = dict(
            Counter(trial["direct_pairs_after"] for trial in controls)
        )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*", default=CASES)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = {}
    for case in args.cases:
        start = time.monotonic()
        report = audit_case(case)
        report["elapsed_seconds"] = round(time.monotonic() - start, 3)
        report["process_peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        output[case] = report
        print(case, report["elapsed_seconds"], "seconds", report["tape_end"], flush=True)
    if args.output:
        args.output.write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
