"""Check removal choices and spare-law reasons directly on the allowed states."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Solver


STUDY = Path(__file__).resolve().parents[1]
OUT = STUDY / "out"
EARLIER = STUDY.parent / "PAIR-TOWER-20261202-001"
TEMPLATE_SLOTS = ((0, 0, 0), (0, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 1), (2, 1, 2), (2, 2, 2))


def load(path):
    return json.loads(path.read_bytes())


def substitution_words(height):
    return list(product(range(len(TEMPLATE_SLOTS)), repeat=height))


def crossing(level, word):
    size = len(level) // 3
    return tuple(
        level[group * size + sum(
            TEMPLATE_SLOTS[letter][group] * 3 ** (len(word) - index - 1)
            for index, letter in enumerate(word)
        )]
        for group in range(3)
    )


RAW = tuple(range(1, 82))
WORDS = substitution_words(3)
LAWS = [crossing(RAW, word) for word in WORDS]


def forbid(inputs, values):
    return [-variable if value else variable for variable, value in zip(inputs, values)]


def law_clauses(triple):
    return [forbid(triple, (0, 0, 0)), forbid(triple, (1, 1, 1))]


class Readings:
    def __init__(self):
        clauses = []
        current = RAW
        next_variable = RAW[-1] + 1
        layers = []
        for _ in range(3):
            outputs = []
            for offset in range(0, len(current), 3):
                inputs = current[offset:offset + 3]
                for bits in product((0, 1), repeat=3):
                    majority = int(sum(bits) >= 2)
                    clauses.append(forbid((*inputs, next_variable), (*bits, 1 - majority)))
                outputs.append(next_variable)
                next_variable += 1
            current = tuple(outputs)
            layers.append(current)
        self.top = layers[-1]
        self.middle = frozenset(layers[0] + layers[1])
        self.crossings = [
            [crossing(layer, word) for word in substitution_words(height)]
            for layer, height in zip(layers, (2, 1))
        ]
        self.selectors = list(range(next_variable, next_variable + len(LAWS)))
        for selector, triple in zip(self.selectors, LAWS):
            for clause in law_clauses(triple):
                clauses.append([-selector, *clause])
        self.solver = Solver(name="g4", bootstrap_with=clauses)

    def assumptions(self, laws):
        return [self.selectors[i] for i in laws]

    def equal_word_model(self, active, triple):
        # All clauses enforce unsigned not-all-equal or Boolean majority, which commute with complementation.
        if not self.solver.solve(assumptions=[*active, *(-variable for variable in triple)]):
            return None
        return self.solver.get_model()

    def bound(self, active, triple):
        return self.equal_word_model(active, triple) is None

    def forced(self, active, omitted):
        return self.bound(active, LAWS[omitted])

    def observed_crossings(self, active):
        return [[triple for triple in layer if self.bound(active, triple)] for layer in self.crossings]

    def read_counts(self, laws):
        active = self.assumptions(laws)
        observed = self.observed_crossings(active)
        covered = {x for layer in observed for triple in layer for x in triple}
        return {
            "held distinctions": len(held(laws)),
            "top bound": self.bound(active, self.top),
            "first crossings bound": len(observed[0]),
            "second crossings bound": len(observed[1]),
            "middle readings covered": len(covered),
        }


def held(laws):
    return {x for law in laws for x in LAWS[law]}


def pair_neighbours(laws):
    owners = defaultdict(list)
    for law in laws:
        for pair in combinations(LAWS[law], 2):
            owners[pair].append(law)
    neighbours = {law: set() for law in laws}
    for competing in owners.values():
        for left, right in combinations(competing, 2):
            neighbours[left].add(right)
            neighbours[right].add(left)
    return neighbours


def connected(laws, neighbours):
    pending = [min(laws)]
    unreached = set(laws) - set(pending)
    while pending:
        choices = neighbours[pending.pop()] & unreached
        unreached.difference_update(choices)
        pending.extend(choices)
    return not unreached


def spare_reasons(reader, path):
    row = load(path)
    laws = row["kept"]
    neighbours = pair_neighbours(laws)
    active = reader.assumptions(laws)
    observed = [triple for layer in reader.observed_crossings(active) for triple in layer]
    assert reader.bound(active, reader.top)
    spare = []
    reasons_by_law = {}
    top_necessary = 0
    for law in laws:
        remaining = [i for i in laws if i != law]
        assumptions = reader.assumptions(remaining)
        if not reader.bound(assumptions, reader.top):
            top_necessary += 1
            continue
        covered = set()
        for triple in observed:
            if covered.issuperset(triple):
                continue
            if reader.bound(assumptions, triple):
                covered.update(triple)
        reasons = []
        if len(held(remaining)) < len(RAW):
            reasons.append("sole holder of a distinction")
        if reader.forced(assumptions, law):
            reasons.append("forced by the rest")
        if covered != reader.middle:
            reasons.append("a middle reading leaves every bound crossing")
        if not connected(remaining, neighbours):
            reasons.append("rest comes apart")
        spare.append(law)
        reasons_by_law[law] = " + ".join(reasons) or "none"
    assert top_necessary == row["laws needed at the top"]
    return {
        "file": path.name,
        "law count": len(laws),
        "top necessary": top_necessary,
        "spare at the top": len(spare),
        "why it stays": dict(Counter(reasons_by_law.values())),
        "reasons by law index": reasons_by_law,
    }


def largest_self_forcing(reader, laws):
    laws = set(laws)
    while laws:
        self_forced = {
            law for law in laws
            if reader.forced(reader.assumptions(sorted(laws - {law})), law)
        }
        if self_forced == laws:
            return laws
        laws = self_forced
    return set()


def removal_obstacle(reader, remaining, removed, mode):
    if len(held(remaining)) != len(RAW):
        return "loses a held distinction"
    active = reader.assumptions(remaining)
    if any(reader.forced(active, i) for i in removed):
        return "forces a removed law"
    if not reader.bound(active, reader.top):
        return "frees the top"
    if mode == "crossings":
        if not all(reader.bound(active, t) for layer in reader.crossings for t in layer):
            return "frees a crossing"
    else:
        bound = reader.observed_crossings(active)
        if {x for layer in bound for t in layer for x in t} != reader.middle:
            return "leaves a middle reading uncovered"
    return "allowed"


def terminal_removals(reader, path):
    record = load(path)
    kept = set(record["kept"])
    core = set(record["core"])
    selected = set(record["minimal"])
    mode = record["mode"]
    active = reader.assumptions(sorted(kept))
    assert len(held(kept)) == len(RAW)
    assert all(not reader.forced(active, i) for i in set(range(len(LAWS))) - kept)
    assert largest_self_forcing(reader, kept) == core
    assert largest_self_forcing(reader, selected) == selected
    assert all(not largest_self_forcing(reader, selected - {i}) for i in selected)
    inside = {}
    for size in (2, 3):
        inside[str(size)] = dict(Counter(
            removal_obstacle(reader, sorted(kept.difference(group)), group, mode)
            for group in combinations(sorted(selected), size)
        ))
    assert all("allowed" not in reasons for reasons in inside.values())
    recorded_eight_sets = [
        tuple(group) for group in load(EARLIER / "out/h3_eight_sets.json")["sets"]
        if set(group) <= core
    ]
    alternatives = [group for group in recorded_eight_sets if set(group) != selected]
    alternatives_by_size = {}
    witness = None
    for size in (2, 3):
        candidates = {
            combo
            for force_set in alternatives
            for combo in combinations(sorted(force_set), size)
            if not selected.issuperset(combo)
        }
        counts = Counter()
        for group in sorted(candidates):
            remaining = sorted(kept.difference(group))
            outcome = removal_obstacle(reader, remaining, group, mode)
            counts[outcome] += 1
            if outcome == "allowed" and witness is None:
                witness = {
                    "removed indices": group,
                    "removed words": [WORDS[i] for i in group],
                    "crossings and top after removal": reader.read_counts(remaining),
                }
        alternatives_by_size[str(size)] = dict(counts)
    smaller = next((group for group in alternatives if len(group) < len(selected)), None)
    if smaller:
        assert largest_self_forcing(reader, smaller) == set(smaller)
    shared_pair = (58, 61)
    pairs_sets = [group for group in recorded_eight_sets if set(shared_pair).issubset(group)]
    overlap_witness = None
    if len(pairs_sets) >= 2:
        remaining = sorted(kept.difference(shared_pair))
        outcome = removal_obstacle(reader, remaining, shared_pair, mode)
        if outcome == "allowed":
            assert all(largest_self_forcing(reader, group) == set(group) for group in pairs_sets)
            overlap_witness = {
                "removed indices": shared_pair,
                "removed words": [WORDS[i] for i in shared_pair],
                "self-forcing sets containing both": pairs_sets,
                "crossings and top after removal": reader.read_counts(remaining),
            }
    return {
        "file": path.name,
        "kept laws": len(kept),
        "largest self-forcing set": len(core),
        "selected inclusion-minimal set": sorted(selected),
        "pairs and triples within selected set": inside,
        "other recorded eight-law forcing sets inside the core": len(alternatives),
        "distinct pairs and triples from those other sets and beyond the selected set": alternatives_by_size,
        "smaller certified self-forcing set, if found": smaller,
        "allowed next removal drawn from another set, if found": witness,
        "allowed pair shared by two self-forcing sets, if found": overlap_witness,
    }


def lean_pool_readings(reader):
    previous = load(EARLIER / "referee-R1/spare_witness.json")
    rows = {}
    for name, key in (
        (35, "top-necessary witness"),
        (40, "every law needed at some specified layer"),
    ):
        kept = set(previous[key]["law indices in birth order"])
        assert len(kept) == name
        for pool in ("upper", "lower", "both"):
            laws = [
                i for i, (a, b, c) in enumerate(WORDS)
                if (pool == "lower" or 7 * a + b in kept) and (pool == "upper" or 7 * b + c in kept)
            ]
            observed = reader.read_counts(laws)
            model = reader.equal_word_model(reader.assumptions(laws), reader.top)
            rows[f"{name} {pool}"] = {"laws": len(laws), **observed}
            if model is not None:
                assert all(model[x - 1] < 0 for x in reader.top)
                assert all(len({model[x - 1] > 0 for x in LAWS[i]}) == 2 for i in laws)
                rows[f"{name} {pool}"]["distinctions with value 1 in an equal-top state"] = [
                    x - 1 for x in RAW if model[x - 1] > 0
                ]
    return rows


def forward_endpoint(reader, path):
    record = load(path)
    order = record["order"]
    used_pairs = {pair for i in order for pair in combinations(LAWS[i], 2)}
    remaining = sorted(set(range(len(LAWS))) - set(order))
    assert len(held(order)) == len(RAW)
    active = reader.assumptions(order)
    assert not any(reader.forced(active, omitted) for omitted in remaining)
    refusals, ineligible, possible = [], [], []
    for candidate in remaining:
        if not (set(combinations(LAWS[candidate], 2)) & used_pairs):
            ineligible.append(candidate)
            continue
        add = [*active, reader.selectors[candidate]]
        forced = next(
            (omitted for omitted in remaining if omitted != candidate and reader.forced(add, omitted)), None
        )
        if forced is None:
            possible.append(candidate)
        else:
            refusals.append([candidate, forced])
    return {
        "file": path.name,
        "ineligible omitted law indices": ineligible,
        "pair-legal additions still passing the faithfulness gate": possible,
        "refused additions with an omitted law each would force": refusals,
    }


def invalid_controls(reader, pilot):
    rows = defaultdict(list)
    files = sorted((OUT / "invalid").glob("third2_*.json"))
    for path in (files[:1] if pilot else files):
        row = load(path)
        rows[tuple(row["order"])].append((path.name, row["registered gate on sampled prefixes"]))
    observations = []
    for order, records in rows.items():
        checkpoints = sorted({*range(1, len(order) + 1, 20), len(order)})
        failures = []
        for size in checkpoints:
            prefix = order[:size]
            distinctions = held(prefix)
            active = reader.assumptions(prefix)
            missing = next(
                (
                    i for i in sorted(set(range(len(LAWS))) - set(prefix))
                    if distinctions.issuperset(LAWS[i]) and reader.forced(active, i)
                ),
                None,
            )
            if missing is not None:
                failures.append([size, missing])
        summary = f"{len(checkpoints) - len(failures)} of {len(checkpoints)}"
        assert all(reported == summary for _, reported in records)
        observations.append({
            "files with this order": [name for name, _ in records],
            "checkpoints": checkpoints,
            "failed checkpoint with one forced omitted law index": failures,
        })
    return observations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="test one saved stage of each kind")
    args = parser.parse_args()
    reader = Readings()

    joint_paths = sorted(OUT.glob("min_third3_joint_*.json"))
    original_notes = {
        Path(row["file"]).name: row["why it stays"]
        for row in map(json.loads, (OUT / "why_spare.jsonl").read_text().splitlines())
    }
    outcomes = []
    for path in (joint_paths[:1] if args.pilot else joint_paths):
        outcome = spare_reasons(reader, path)
        assert "none" not in outcome["why it stays"]
        if path.name in original_notes:
            assert outcome["why it stays"] == original_notes[path.name]
        outcomes.append(outcome)

    terminal_paths = sorted(OUT.glob("third3_crossings_*.json")) + [OUT / "third3_joint_0.json"]
    if args.pilot:
        terminal_paths = terminal_paths[3:4]
    forward_paths = sorted(OUT.glob("forward_*.json"))
    print(json.dumps({
        "pruned plain-pool endpoints": outcomes,
        "plain-pool search endpoints with a saved forcing set": [
            terminal_removals(reader, path) for path in terminal_paths
        ],
        "independently reconstructed lean pools": lean_pool_readings(reader),
        "forward endpoints": [forward_endpoint(reader, path) for path in (forward_paths[:1] if args.pilot else forward_paths)],
        "discarded single-removal attempts as negative controls": invalid_controls(reader, args.pilot),
    }, indent=2))
    reader.solver.delete()


if __name__ == "__main__":
    main()
