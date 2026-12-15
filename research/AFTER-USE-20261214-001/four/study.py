"""Exact marked and named continuations after the same paid parity."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys
from unittest.mock import patch


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "CHANGING-ODDS-20261214-001/transport"))
import verify as transport

sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/referee-R1"))
from short_tapes import Row, State, names_mask, physical_parts


LAW = transport.LAW
RAW = transport.RAW
MASK = transport.MASK
RAW_CHOICES = {"000": "110000", "011": "000101", "101": "010001", "110": "010100"}
CUT = 228
STORED_RECEIPTS = ((87, 88), (124, 125), (161, 162))


def certified_prefix(label):
    captured = []
    inspect = MASK.inspect

    def observe(tape, options):
        if not captured:
            captured.append(tuple(tape[:CUT]))
        return inspect(tape, options)

    x = tuple(map(int, RAW_CHOICES[label]))
    with patch.object(MASK, "inspect", observe):
        report = MASK.example(x, (1, 0, 0))
    tape, = captured
    assert report["cut"] == CUT and len(tape) == CUT
    assert report["b"] == 0 and sum(x) == 2 and "".join(map(str, report["t"])) == label
    assert tuple(tape[-1].pair) == tuple(report["paid"])
    c_groups = tuple(tuple(tape[i - 1].output for i in pair) for pair in STORED_RECEIPTS)
    for i, (zero, one) in enumerate(c_groups):
        # Delivery of the active report consumes exactly the first slot.
        active = (zero, one)[int(label[i])]
        delivery_birth = STORED_RECEIPTS[i][0] + 5
        assert active[0] in tape[delivery_birth - 1].pair
    return tape, report, c_groups


@dataclass(frozen=True)
class Stage:
    state: State
    factors: tuple
    tape: tuple

    @classmethod
    def start(cls, tape):
        state = State.seed()
        factors = [LAW.seed_part()]
        for step in tape:
            state.step(*step.pair, step.output)
            factors = transport.write(factors, step)
        stage = cls(state, tuple(factors), tape)
        stage.check()
        return stage

    def check(self):
        rows = tuple(Row(*step.pair, step.output, names_mask(step.output)) for step in self.tape)
        active = {part.names for part in self.state.parts}
        assert active == physical_parts(rows) == {frozenset(part.names) for part in self.factors}

    def pay(self, pair, fresh):
        state, move = fast_birth(self.state, pair, fresh)
        row = RAW.Birth(pair, fresh)
        out = Stage(state, tuple(transport.write(self.factors, row)), self.tape + (row,))
        out.check()
        return out, old_loss(move, pair)

    def issuers(self):
        owner = {name: 0 for name in range(1, 9)}
        for birth, row in enumerate(self.tape, 1):
            owner.update((name, birth) for name in row.output)
        return owner

    def available(self):
        return set().union(*(part.names for part in self.state.parts))


def fast_birth(state, pair, fresh):
    after = state.copy()
    return after, after.step(*pair, fresh)


def old_loss(move, pair):
    names = move.old.name_mask ^ names_mask(pair)
    return sum(bool(names & part.name_mask) for part in move.parts) >= 2


def pair_weight(state, pair):
    if not state.can_meet(*pair):
        return Fraction()
    n = sum(len(part) for part in state.parts)
    return Fraction(2, n * (len(state.part_of(pair[0])) - 1))


def fresh_names(first, step):
    start = first + (step - 1) * 6
    return tuple(range(start, start + 6))


def scheduled(stage, pairs, first):
    result = []
    probability = Fraction(1)
    for i, pair in enumerate(pairs, 1):
        weight = pair_weight(stage.state, pair)
        assert weight, (len(stage.tape), pair)
        stage, loss = stage.pay(pair, fresh_names(first, i))
        probability *= weight
        result.append({"pair": pair, "weight": weight, "separates": loss})
    return stage, result, probability


def marked_bijection(first, second, left_marks, right_marks):
    def block_kind(block, marks):
        groups = tuple(LAW.var_names(v) for v in block.vars)
        marker_counts = tuple(len(set(g) & marks) for g in groups)
        return transport.block_kind(block), marker_counts

    def part_kind(part, marks):
        return part.parity, tuple(sorted(block_kind(block, marks) for block in part.blocks))

    left_marks, right_marks = set(left_marks), set(right_marks)
    parts = [sorted(stage.factors, key=lambda part: (part_kind(part, marks), part.names))
             for stage, marks in ((first, left_marks), (second, right_marks))]
    if [part_kind(p, left_marks) for p in parts[0]] != [part_kind(p, right_marks) for p in parts[1]]:
        return None

    mapping = {}
    for ap, bp in zip(*parts, strict=True):
        left = sorted(ap.blocks, key=lambda b: (block_kind(b, left_marks), transport.block_order(b)))
        right = sorted(bp.blocks, key=lambda b: (block_kind(b, right_marks), transport.block_order(b)))
        for a, b in zip(left, right, strict=True):
            for u, v in zip(a.vars, b.vars, strict=True):
                source = sorted(LAW.var_names(u), key=lambda name: (name not in left_marks, name))
                target = sorted(LAW.var_names(v), key=lambda name: (name not in right_marks, name))
                mapping.update(zip(source, target, strict=True))
    assert set(mapping) == first.available() and set(mapping.values()) == second.available()
    assert {mapping[n] for n in left_marks} == right_marks
    assert transport.description(first.factors, mapping) == transport.description(second.factors)
    return mapping


def swap(stage, a, b):
    rename = {name: name for name in stage.available()}
    for x, y in zip(a, b, strict=True):
        rename[x], rename[y] = y, x
    return transport.description(stage.factors, rename) == transport.description(stage.factors)


def intact_spares(stage, marked, excluded):
    part, = (p for p in stage.factors if marked[0] in p.varof)
    owner = stage.issuers()
    choices = []
    for b in part.blocks:
        if len(b.vars) != 1 or b.words != frozenset((0, 1)):
            continue
        names = tuple(sorted(LAW.var_names(b.vars[0])))
        if len(names) != 6 or len({owner[n] for n in names}) != 1 or set(names).intersection(excluded):
            continue
        if swap(stage, marked, names):
            choices.append(names)
    return sorted(choices)


def older_groups(part, issuer, marked):
    groups = defaultdict(list)
    marked = set(marked)
    for name in sorted(part.names):
        if name not in marked:
            groups[issuer[name]].append(name)
    return list(groups.values())


def one_marked_draw(state, issuer, marked, fresh, pilot=None):
    part = state.part_of(marked[0])
    assert set(marked) <= part.names
    groups = older_groups(part, issuer, marked)
    service = Fraction()
    separation = Fraction()
    for group in groups[:pilot]:
        pair = (marked[0], group[0])
        mass = len(marked) * len(group) * pair_weight(state, pair)
        _, move = fast_birth(state, pair, fresh)
        service += mass
        separation += mass * old_loss(move, pair)
    if pilot is None and groups:
        assert service == len(marked) * (len(part) - len(marked)) * pair_weight(state, (marked[0], groups[0][0]))
    return service, separation


def marked_rates(stage, x, fresh, next_fresh, pilot=None):
    issuer = stage.issuers()
    part = stage.state.part_of(x[0])
    groups = older_groups(part, issuer, x)
    if pilot is not None:
        groups.sort(key=lambda g: (len(g) == 3, -len(g), g))
    sums = Counter({name: Fraction() for name in (
        "first_service", "first_service_and_separation", "first_service_with_no_separation",
        "first_service_no_separation_then_second_service", "first_service_no_separation_then_second_use",
    )})
    partner_rows = []
    for group in groups[:pilot]:
        pair = (x[0], group[0])
        named_weight = pair_weight(stage.state, pair)
        mass = len(x) * len(group) * named_weight
        after, move = fast_birth(stage.state, pair, fresh)
        loss = old_loss(move, pair)
        sums["first_service"] += mass
        sums["first_service_and_separation"] += mass * loss
        branch = {"older_group": group, "each_pair_weight": named_weight, "mass": mass, "first_loss": loss,
                  "next_receipt_part_size": len(after.part_of(fresh[0]))}
        if not loss:
            service, use = one_marked_draw(after, issuer, fresh, next_fresh)
            sums["first_service_with_no_separation"] += mass
            sums["first_service_no_separation_then_second_service"] += mass * service
            sums["first_service_no_separation_then_second_use"] += mass * use
            branch.update({"next_service": service, "next_use": use})
        partner_rows.append(branch)
    if pilot is None:
        size = len(part)
        n = len(stage.available())
        assert sums["first_service"] == Fraction(2 * len(x) * (size - len(x)), n * (size - 1))
        exact, = (p for p in stage.factors if x[0] in p.varof)
        if all(len(b.vars) == 1 and b.words == frozenset((0, 1)) for b in exact.blocks):
            represented = {frozenset(LAW.var_names(b.vars[0])) for b in exact.blocks}
            assert represented == {frozenset(g) for g in (*groups, x)}
            triples = sum(len(g) == 3 for g in groups)
            fours = sum(len(g) == 4 for g in groups)
            w1 = Fraction(2, n * (size - 1))
            w2 = Fraction(2, (n + 4) * (size + 3))
            assert sums["first_service_and_separation"] == 18 * triples * w1
            assert sums["first_service_no_separation_then_second_use"] == (
                108 * w1 * w2 * ((size - 6 - 3 * triples) * triples + 4 * fours))
    return {
        "probabilities": dict(sums), "marked_part_size": len(part), "receiver_classes": len(partner_rows),
        "first_loss_given_service": sums["first_service_and_separation"] / sums["first_service"]
        if sums["first_service"] else None,
        "second_loss_given_first_no_loss_and_both_served": (
            sums["first_service_no_separation_then_second_use"] /
            sums["first_service_no_separation_then_second_service"]
            if sums["first_service_no_separation_then_second_service"] else None),
        "older_partner_details": partner_rows,
    }


def summarize_parts(stage, marked):
    by_size = Counter(map(len, stage.state.parts))
    issuer = stage.issuers()
    part = stage.state.part_of(marked[0])
    groups = Counter(map(len, older_groups(part, issuer, ())))
    exact, = (p for p in stage.factors if marked[0] in p.varof)
    operational = Counter(len(LAW.var_names(v)) for b in exact.blocks for v in b.vars)
    ordinary = all(len(b.vars) == 1 and b.words == frozenset((0, 1)) for b in exact.blocks)
    return {"eligible": len(stage.available()), "part_counts_by_size": dict(sorted(by_size.items())),
            "legal_pairs": sum(comb(n, 2) * k for n, k in by_size.items()), "marked_part_size": len(part),
            "marked_part_issuing_groups_by_size": dict(sorted(groups.items())),
            "marked_part_operational_groups_by_size": dict(sorted(operational.items())),
            "marked_part_has_only_mixing_and_total_parity": ordinary}


def any_loss(stage, fresh):
    issuer = stage.issuers()
    n = len(stage.available())
    chance = Fraction()
    counts = Counter()
    actual_weight = Fraction()
    for part in stage.state.parts:
        unit = Fraction(2, n * (len(part) - 1))
        groups = older_groups(part, issuer, ())
        for a, b in combinations_with_replacement(groups, 2):
            number = comb(len(a), 2) if a is b else len(a) * len(b)
            if not number:
                continue
            pair = tuple(a[:2]) if a is b else (a[0], b[0])
            _, move = fast_birth(stage.state, pair, fresh)
            loss = old_loss(move, pair)
            chance += unit * number * loss
            actual_weight += unit * number
            counts["classes"] += 1
            counts["named_pairs"] += number
            counts["separating_pairs"] += number * loss
    assert actual_weight == 1
    return {"probability": chance, **counts}


def watch_question(stage, w, watch, nominees, older, fresh):
    watch_offered = all(n in stage.available() for n in watch) and stage.state.can_meet(*watch)
    total_service = Fraction()
    score = Fraction()
    record = []
    for nominee in nominees:
        pair = (w[0], nominee)
        weight = pair_weight(stage.state, pair)
        named = {"nominee": nominee, "one_pair_weight": weight, "service_weight": len(w) * weight}
        if weight:
            assert not set(pair).intersection(watch)
            after, loss = stage.pay(pair, fresh)
            watched = watch_offered and not after.state.can_meet(*watch)
            assert not watched or loss
            total_service += len(w) * weight
            score += len(w) * weight * watched
            named.update({"watch_lost": watched, "any_old_loss": loss})
        if older is not None:
            rival = (older[0], nominee)
            named["older_pair_weight"] = pair_weight(stage.state, rival)
            if named["older_pair_weight"]:
                assert not set(rival).intersection(watch)
                after, loss = stage.pay(rival, fresh)
                named["watch_lost_with_older_pair"] = watch_offered and not after.state.can_meet(*watch)
                named["older_pair_any_old_loss"] = loss
        record.append(named)
    return {"watch": watch, "watch_initially_offered": watch_offered, "named_draws": record,
            "nominee_service_chance": total_service, "watched_loss_chance": score,
            "watched_loss_given_service": score / total_service if total_service else None}


def named_plan(c):
    first, second = c[:2]
    pairs = tuple((pair[0][j], pair[1][j]) for pair in (first, second) for j in (1, 2))
    watch = first[0][3], second[0][3]
    nominees = first[0][4], second[0][4], second[0][5]
    return pairs, watch, nominees


def spending_plan(c, w):
    return (w[0], c[0][0][1]), (w[1], c[0][0][2]), (w[2], c[1][0][1])


def prefix_weights(tape):
    state = State.seed()
    weights = []
    for row in tape:
        weights.append(pair_weight(state, row.pair))
        state.step(*row.pair, row.output)
    probability = Fraction(1)
    for value in weights:
        probability *= value
    return {"paid_pair_weight": weights[-1], "whole_prefix_probability": probability}


def fixed_transport(ordinary, substituted, w, reserve):
    mapping = {name: name for name in ordinary.available()}
    for a, b in zip(w, reserve, strict=True):
        if a in mapping:
            mapping[a] = b
        if b in mapping:
            mapping[b] = a
    assert set(mapping.values()) == substituted.available()
    return transport.description(ordinary.factors, mapping) == transport.description(substituted.factors)


def matches_with_marker(panels, marked):
    return [{"histories": (a, b), "marked_bijection": marked_bijection(panels[a], panels[b], marked, marked)}
            for a, b in combinations(panels, 2)]


def extra_payments(panels, labels, groups, w, first):
    result = {label: [] for label in labels}
    extras = {label: ((w[3], groups[label][1][0][2]), (w[4], w[5])) for label in labels}
    for step in range(2):
        prices = {label: pair_weight(panels[label].state, extras[label][step]) for label in labels}
        if not all(prices.values()):
            return {"steps": result, "earliest_refusal": step + 1,
                    "offers": {label: bool(weight) for label, weight in prices.items()}}
        fresh = fresh_names(first, 4 + step)
        for label in labels:
            pair = extras[label][step]
            panels[label], loss = panels[label].pay(pair, fresh)
            result[label].append({"pair": pair, "weight": prices[label], "separates": loss,
                                  "remaining_W": sorted(set(w).intersection(panels[label].available())),
                                  "new_six_summary": summarize_parts(panels[label], fresh)})
    return {"steps": result, "earliest_refusal": None,
            "matches_with_X_after_all_W_spent": matches_with_marker(panels, fresh_names(first, 3))}


def run(labels, pilot=None, include_unmarked=True):
    proofs = {label: certified_prefix(label) for label in labels}
    stages = {label: Stage.start(data[0]) for label, data in proofs.items()}
    groups = {label: data[2] for label, data in proofs.items()}
    w = proofs[labels[0]][0][-1].output
    raw_first = max(n for data in proofs.values() for row in data[0] for n in row.output) + 1
    assert all(data[0][-1].output == w for data in proofs.values())
    assert all(data[1]["paid"] == proofs[labels[0]][1]["paid"] for data in proofs.values())
    assert all(groups[label] == groups[labels[0]] for label in labels)
    excluded = set(w).union(*(set(g) for pair in groups[labels[0]] for g in pair))
    spares = {label: intact_spares(stage, w, excluded) for label, stage in stages.items()}
    common = set.intersection(*(set(values) for values in spares.values()))
    older = min(common) if common else None
    anchor = labels[0]
    equivalences = {label: marked_bijection(stages[anchor], stages[label], w, w) for label in labels}
    raw = {label: transport.raw_compare(stages[anchor].tape, stages[label].tape, matching)
           for label, matching in equivalences.items() if label != anchor and matching is not None}

    initial = {}
    named = {}
    named_after = {}
    spent = {}
    prepared = {}
    for label in labels:
        stage = stages[label]
        tape, report, c = proofs[label]
        s, use = one_marked_draw(stage.state, stage.issuers(), w, fresh_names(raw_first, 1))
        initial[label] = {"report": report, "stored_receivers": c, **prefix_weights(tape),
                          "whole_cut": summarize_parts(stage, w), "older_exchangeable_sixes": len(spares[label]),
                          "one_W_and_older_service": s, "one_W_and_older_separation": use}

        pairs, watch, nominees = named_plan(c)
        after, actions, price = scheduled(stage, pairs, raw_first)
        named_after[label] = after
        query = watch_question(after, w, watch, nominees, older, fresh_names(raw_first, 5))
        named[label] = {"shortening_payments": actions, "shortening_path_weight": price,
                        "physical_marks": query, "watched_loss_including_shortening": price * query["watched_loss_chance"]}
        m = equivalences[label]
        if m is not None:
            a_pairs, a_watch, a_nominees = named_plan(groups[anchor])
            translated = tuple(tuple(m[n] for n in pair) for pair in a_pairs)
            target, target_actions, target_price = scheduled(stage, translated, raw_first)
            target_old = tuple(m[n] for n in older) if older else None
            target_query = watch_question(target, w, tuple(m[n] for n in a_watch), tuple(m[n] for n in a_nominees),
                                          target_old, fresh_names(raw_first, 5))
            named[label]["marks_and_payments_transported_from_anchor"] = {
                "shortening_payments": target_actions, "shortening_path_weight": target_price, **target_query,
            }

        p = spending_plan(c, w)
        after, actions, price = scheduled(stage, p, raw_first)
        prepared[label] = after
        x = fresh_names(raw_first, 3)
        measured = marked_rates(after, x, fresh_names(raw_first, 4), fresh_names(raw_first, 5), pilot)
        spent[label] = {"payments": actions, "preparation_weight": price, "current": summarize_parts(after, x),
                        **measured, "weighted_by_preparation": {k: price * v for k, v in measured["probabilities"].items()}}
        if include_unmarked and pilot is None:
            spent[label]["any_next_separation"] = any_loss(after, fresh_names(raw_first, 4))
        if older is not None:
            other, _, other_price = scheduled(stage, spending_plan(c, older), raw_first)
            assert price == other_price and fixed_transport(after, other, w, older)
            spent[label]["different_intact_six_control"] = {"older_six": older, "preparation_weight": other_price,
                                                          "complete_predicate_agrees_under_exchange": True}

    if equivalences[anchor] is not None:
        expected = named[anchor]["marks_and_payments_transported_from_anchor"]["watched_loss_chance"]
        assert all(row["marks_and_payments_transported_from_anchor"]["watched_loss_chance"] == expected
                   for row in named.values() if "marks_and_payments_transported_from_anchor" in row)

    for label, target in named_after.items():
        m = marked_bijection(named_after[anchor], target, w, w)
        if m is not None:
            _, a_watch, a_nominees = named_plan(groups[anchor])
            query = watch_question(target, w, tuple(m[n] for n in a_watch), tuple(m[n] for n in a_nominees),
                                   tuple(m[n] for n in older) if older else None, fresh_names(raw_first, 5))
            assert query["watched_loss_chance"] == named[anchor]["physical_marks"]["watched_loss_chance"]
            named[label]["after_actual_shortening_bijection"] = m
            named[label]["marks_transported_on_the_already_shortened_stage"] = query

    return {"cut": CUT, "marked_W": w, "first_new_name": raw_first, "common_older_exchangeable_six": older,
            "initial": initial, "initial_W_marked_bijections_from_anchor": equivalences,
            "physical_constant_exception_check": raw, "named_question": named, "unlabelled_preparation": spent,
            "after_three_W_spends_marked_comparisons": matches_with_marker(prepared, fresh_names(raw_first, 3)),
            "more_W_spending": extra_payments(prepared.copy(), labels, groups, w, raw_first), "pilot": pilot}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=RAW_CHOICES, action="append")
    parser.add_argument("--pilot-partners", type=int)
    parser.add_argument("--skip-any-loss", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    sys.setrecursionlimit(12000)
    result = run(args.case or tuple(RAW_CHOICES), args.pilot_partners, not args.skip_any_loss)
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as out:
            out.write(text)


if __name__ == "__main__":
    main()
