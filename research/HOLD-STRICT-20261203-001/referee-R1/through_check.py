"""Recount the four height-three through holdings, their closures and laying orders."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

from gate import check_gate
from tower import COMPACT_LISTS, Readings, chains, groups, parts


HERE = Path(__file__).resolve().parent
TOWER_GROUPS = groups(3)
WIDE_LISTS = ((*range(17), 0), (0, 17, 9, 0))
VARIANTS = (
    ("9 pairs, A, B, knot", "C through the 9 pairs of first letter 0, A and B private, knot", 9, True),
    ("9 pairs only", "C through the 9 pairs of first letter 0 only (no A, B, knot)", 9, False),
    ("18 pairs, A, B, knot", "C through all 18 pairs, A and B private, knot", 18, True),
    ("18 pairs only", "C through all 18 pairs only", 18, False),
)
CROSSINGS = ((0, 3, 6), (2, 5, 6))


def summarize(base, outside, outputs, with_ab, gate):
    with Readings(base + outside, TOWER_GROUPS) as model:
        readings = model.layers[0]
        whole = list(range(len(base) + len(outside)))
        tower_indices = range(len(base))
        outside_indices = range(len(base), len(whole))
        needed = set(model.needed(whole, tower_indices, readings[-1]))
        spare_by_crossing = Counter(str(i // 36) for i in tower_indices if i not in needed)
        agrees = [model.equivalent(whole, readings[2][g], output + 1)
                  for g, output in zip((0, 3, 6), outputs)]
        facts = {
            "outside knots": len(outside),
            "gate": gate.passed,
            "C output equals the reading in every state": agrees[2],
            "states left": model.sat(whole),
            "tower laws needed": len(needed),
            "spare by crossing (first letter)": dict(spare_by_crossing),
        }
        if not gate.passed:
            facts["why"] = gate.reason
        if with_ab:
            facts["A, B outputs equal their readings"] = agrees[:2]
        for crossing in CROSSINGS:
            name = "(" + ",".join(map(str, crossing)) + ")"
            facts[f"crossing {name} bound by outside knots alone"] = model.bound(
                outside_indices, tuple(readings[2][g] for g in crossing)
            )
        details = {
            "top words": model.words(whole, readings[-1]),
            "layer-2 C readings held by the output": [
                g for g in (6, 7, 8) if model.equivalent(whole, readings[2][g], outputs[2] + 1)
            ],
            "nearby tower laws that can free the C reading when removed": [
                base[i] for i in tower_indices if i // 36 in (0, 5) and not model.equivalent(
                    [j for j in whole if j != i], readings[2][6], outputs[2] + 1
                )
            ],
            "needed tower laws of first crossing letter 1": [
                base[i] for i in sorted(needed) if i // 36 == 1
            ],
        }
        return facts, details


def gate_counts(gate):
    assert gate.allowed  # Global complementation then keeps every single distinction free.
    return {
        "implied knots of the law shape (unlaid)": len(gate.missing),
        "bonds of another shape": len(gate.bonds),
        "ties": len(gate.ties),
        "frozen": 0,
    }


class Prefixes:
    """Use the terminal projections as a list of possible prefix refusals.

    An earlier stage allows all terminal states. All pairs are free at the
    terminal stage in these cases, and its laid knots lose only equal words.
    An absent word at an earlier prefix must also be absent at the terminal
    stage. For a triple currently visible, only a future laid knot, an unlaid
    terminal knot, or a terminal mixed missing word can refuse the prefix.
    """

    def __init__(self, base, outside, terminal):
        assert terminal.allowed and not terminal.ties and not terminal.invalid_laid
        self.model = Readings(base + outside)
        self.indices = {knot: i for i, knot in enumerate(base + outside)}
        self.equal = tuple(sorted(set(outside) | set(terminal.missing)))
        self.mixed = terminal.bonds

    def refusal(self, laid, visible):
        active = [self.indices[knot] for knot in laid]
        for triple in self.equal:
            if triple not in laid and visible.issuperset(triple):
                if not self.model.sat(active, tuple(-x - 1 for x in triple)):
                    return triple, (0, 0, 0)
        for triple, word in self.mixed:
            if visible.issuperset(triple):
                literals = tuple(x + 1 if bit else -x - 1 for x, bit in zip(triple, word))
                if not self.model.sat(active, literals):
                    return triple, word
        return None


def order_check(base, order, prefix):
    laid = set(base)
    visible = set().union(*base)
    held_pairs = {pair for knot in base for pair in combinations(knot, 2)}
    first_gate = None
    first_unsupported = {"one held distinction": None, "held pair": None}
    for position, knot in enumerate(order, 1):
        for rule, supported in (
            ("one held distinction", bool(visible.intersection(knot))),
            ("held pair", any(pair in held_pairs for pair in combinations(knot, 2))),
        ):
            if not supported and first_unsupported[rule] is None:
                first_unsupported[rule] = {"position": position, "proposed knot": knot}
        laid.add(knot)
        visible.update(knot)
        held_pairs.update(combinations(knot, 2))
        if first_gate is None:
            refusal = prefix.refusal(laid, visible)
            if refusal is not None:
                first_gate = {"position": position, "proposed knot": knot, "missing word": refusal}
    return {"first gate refusal": first_gate, "first unsupported birth": first_unsupported}


def greedy_order(base, outside, prefix):
    """Try the first available one-distinction birth in the given preference order."""
    laid = set(base)
    visible = set().union(*base)
    remaining = list(outside)
    order = []
    while remaining:
        for knot in remaining:
            if visible.intersection(knot) and prefix.refusal(laid | {knot}, visible | set(knot)) is None:
                order.append(knot)
                laid.add(knot)
                visible.update(knot)
                remaining.remove(knot)
                break
        else:
            break
    return order


def projections(base, outside, triples):
    with Readings(base + outside) as model:
        whole = range(len(base) + len(outside))
        return {str(triple): model.words(whole, tuple(x + 1 for x in triple)) for triple in triples}


def three_step_check(base, anchors, chain, output):
    pairs = (0, 18, 26)
    first, second = pairs[1:]
    c_words = {a: {c for x, _, c in base if x == a} for a in (first, second)}
    shared = sorted(c_words[first] & c_words[second])
    predicted_mixed = ((27, 54, 83), (27, 72, 83), (0, 54, 83), (1, 54, 83), (25, 54, 83))
    predicted_equal = ((0, 1, 54), (0, 25, 54), *((p, 27 + p, 83) for p in range(9, 18)))
    controls = {"all steps": chain, "without the three-step list": chain[:-3]}
    for step in range(len(chain) - 3, len(chain)):
        controls[f"without step {step - len(chain) + 4} of the three-step list"] = chain[:step] + chain[step + 1:]
    evidence = {}
    for name, links in controls.items():
        outside = anchors + links
        with Readings(base + outside, TOWER_GROUPS) as model:
            active = range(len(base) + len(outside))
            holds = model.equivalent(active, model.layers[0][2][6], output + 1)
        words = projections(base, outside, predicted_mixed)
        evidence[name] = {"words": words, "C output equals the reading in every state": holds}
    return {
        "tower row IDs of the three-step list, without its repeated end": pairs,
        "C words shared by the other two rows": shared,
        "predicted mixed triples": predicted_mixed,
        "predicted unlaid not-all-equal triples": predicted_equal,
        "mixed triple projections by list intervention": evidence,
    }


def forced_labels(base, outside, pairs, output):
    """Condition on precisely one listed pair agreeing, away from either shared index."""
    list_indices = [set(labels[:-1]) for labels in WIDE_LISTS]
    result = []
    for choice in sorted(list_indices[0] ^ list_indices[1]):
        broken = next(labels[:-1] for labels in WIDE_LISTS if choice in labels)
        a, b = pairs[choice]
        pins = (output + 1, -a - 1, -b - 1)
        with Readings(base + outside, TOWER_GROUPS) as model:
            active = range(len(base) + len(outside))
            for index, (x, y) in enumerate(pairs):
                if index != choice:
                    model.solver.add_clause((x + 1, y + 1))
            assert model.sat(active, pins)
            labels = {}
            for index in broken:
                if index == choice:
                    continue
                x, y = pairs[index]
                labels[x] = "".join(side for side, v in zip("AB", (x, y)) if model.sat(active, (*pins, v + 1)))
            ab = tuple(model.layers[0][2][i] for i in (0, 3))
            ab_words = [word for word in product((0, 1), repeat=2) if model.sat(
                active, (*pins, *(lit if bit else -lit for bit, lit in zip(word, ab)))
            )]
            result.append({"agreeing pair A row ID": a, "labels on its list by A row ID": labels,
                           "A and B block reading words": ab_words})
    return result


def compact_part_check(base, anchors, chain, outputs, private):
    a_part, b_part = private[:2]
    triples = ((3, outputs[0], outputs[2]), (6, outputs[0], outputs[2]), (34, outputs[1], outputs[2]))
    _, _, _, larger = parts(3, all_inputs=True)
    through = base + anchors + chain
    with Readings(through, TOWER_GROUPS) as model:
        raw_reading_words = {
            str(triple): model.words(range(len(through)), (triple[0] + 1, model.layers[0][2][g], outputs[2] + 1))
            for triple, g in zip(triples, (0, 0, 3))
        }
    return {
        "calculated A and B readings in the C-only stage, substituting for their outputs": raw_reading_words,
        "compact parts and output knot": projections(base, anchors + chain + a_part + b_part + [outputs], triples),
        "compact parts without output knot": projections(base, anchors + chain + a_part + b_part, triples),
        "only the corresponding compact part": {
            **projections(base, anchors + chain + a_part, triples[:2]),
            **projections(base, anchors + chain + b_part, triples[2:]),
        },
        "compact parts without the through lists": projections(base, anchors + a_part + b_part + [outputs], triples),
        "all 27 certificates per part and output knot": projections(
            base, anchors + chain + larger[0] + larger[1] + [outputs], triples
        ),
    }


def recount(base, anchors, chain, outputs, private, label, name, with_ab, *, trial=False):
    additions = private[0] + private[1] + [outputs] if with_ab else []
    outside = anchors + chain + additions
    initial = check_gate(base + outside)
    facts, details = summarize(base, outside, outputs, with_ab, initial)
    row = {
        "written stage": {"variant": name, **facts},
        "written stage reading details": details,
        "written stage gate diagnostics": gate_counts(initial),
        "unlaid knots": initial.missing,
        "other missing words (one per complementary pair)": initial.bonds,
    }
    if trial:
        return row

    # The added knots are already implied by the intact stage. A later test
    # that deletes a tower law may still see a difference.
    closed = outside + list(initial.missing)
    final = check_gate(base + closed)
    assert not final.missing and initial.bonds == final.bonds, label
    closed_facts, closed_details = summarize(base, closed, outputs, with_ab, final)
    assert closed_details["top words"] == details["top words"], label
    row.update({
        "after laying every implied knot": closed_facts,
        "after laying reading details": closed_details,
        "after laying gate diagnostics": gate_counts(final),
    })
    prefix = Prefixes(base, closed, final)
    try:
        row["written and then appended order"] = order_check(base, closed, prefix)
        first = row["written and then appended order"]["first gate refusal"]
        assert first is not None and first["position"] <= len(outside), label
        limit = first["position"]
        assert check_gate(base + closed[:limit - 1]).passed, label
        assert not check_gate(base + closed[:limit]).passed, label
        if with_ab:
            precede = anchors + [outputs] + additions[:-1] + chain + list(initial.missing)
            row["output knot then A and B parts before through chains"] = order_check(base, precede, prefix)
        if final.passed:
            order = greedy_order(base, closed, prefix)
            row["one-distinction greedy laying order"] = order
            row["greedy order reaches the closed stage"] = len(order) == len(closed)
            row["greedy order prefix verdicts"] = order_check(base, order, prefix)
            for step in range(1, len(order) + 1):
                assert check_gate(base + order[:step]).passed, (label, step)
            row["greedy prefixes verified by the direct gate"] = len(order)
    finally:
        prefix.model.solver.delete()
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", action="store_true", help="time the smaller height-three terminal row")
    parser.add_argument("--write", action="store_true", help="write the full recount next to this script")
    args = parser.parse_args()
    if args.write and args.trial:
        parser.error("the trial prints its result only")

    base, _, outputs, private = parts(3)
    pairs = sorted({(a, b) for a, b, c in base if c in TOWER_GROUPS[2][:9]})
    anchors = [(*pair, outputs[2]) for pair in pairs]
    assert len(pairs) == 18
    published = json.loads((HERE.parent / "out" / "through.json").read_text())
    published_diagnostics = json.loads((HERE.parent / "out" / "through_closure.json").read_text())
    variants = VARIANTS[1:2] if args.trial else VARIANTS
    rows = {}
    for label, name, width, with_ab in variants:
        chain = chains(pairs[:width], COMPACT_LISTS if width == 9 else WIDE_LISTS, outputs[2])
        row = recount(base, anchors, chain, outputs, private, label, name, with_ab, trial=args.trial)
        assert row["written stage"] == next(saved for saved in published if saved["variant"] == name), label
        if label in published_diagnostics:
            assert row["written stage gate diagnostics"] == published_diagnostics[label], label
        rows[label] = row
        print(label, row["written stage gate diagnostics"], "verified", flush=True)
    if args.trial:
        return

    wide_chain = chains(pairs, WIDE_LISTS, outputs[2])
    tight = three_step_check(base, anchors, wide_chain, outputs[2])
    tight["unique agreeing pair label checks"] = forced_labels(base, anchors + wide_chain, pairs, outputs[2])
    eighteen = rows["18 pairs only"]
    assert {t for t, _ in eighteen["other missing words (one per complementary pair)"]} == set(
        tight["predicted mixed triples"]
    )
    assert set(eighteen["unlaid knots"]) == set(tight["predicted unlaid not-all-equal triples"])
    four_laws = {(13, 40, 67), (14, 41, 66), (16, 43, 64), (17, 44, 63)}
    assert set(eighteen["written stage reading details"]["needed tower laws of first crossing letter 1"]) == four_laws
    compact = compact_part_check(base, anchors, chains(pairs[:9], COMPACT_LISTS, outputs[2]), outputs, private)
    assert all(len(words) == 6 for words in compact["compact parts and output knot"].values())
    result = {
        "distinction IDs": "zero based, ordered by group and then ternary word within the tower",
        "published through rows reproduced": len(rows),
        "published closure rows reproduced as pre-laying counts": len(published_diagnostics),
        "variants": rows,
        "three-step list diagnostics": tight,
        "targeted compact-part projections": compact,
    }
    if args.write:
        (HERE / "through_counts.json").write_text(json.dumps(result, indent=2) + "\n")
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
