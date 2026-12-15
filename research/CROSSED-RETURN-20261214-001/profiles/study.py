"""One unmarked present reached with different last-issued sixes."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(RESEARCH / "KEPT-CHANGES-20261214-001/referee-R1"),
    str(RESEARCH / "KEPT-CHANGES-20261214-001/code"),
    str(RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1"),
]
from short_tapes import Row, State, names_mask, physical_parts
import law3
from literal_histories import Diagram, SEED


class Numbering:
    def __init__(self):
        self.next_name = 9
        self.tape = []

    def row(self, a, b):
        issued = tuple(range(self.next_name, self.next_name + 6))
        self.next_name += 6
        return Row(a, b, issued, names_mask(issued))

    def pay(self, a, b):
        row = self.row(a, b)
        self.tape.append(row)
        return row.fresh


def ordinary_stock(k):
    numbering = Numbering()
    groups = [tuple(range(3, 9)), numbering.pay(1, 2)]
    for _ in range(k - 2):
        a, b, *groups = groups
        groups.extend(numbering.pay(a[j], b[j]) for j in range(3))
    assert len(groups) == k
    return numbering, groups


def scaling_plan(k):
    numbering, groups = ordinary_stock(k)
    pending, bodies, guards = [], [], []
    for i, s in enumerate(groups, 1):
        u = numbering.pay(*s[:2])
        v = numbering.pay(*s[2:4])
        full = numbering.pay(u[0], v[0])
        a, b = u[1:], v[1:]
        retained = []
        for round_index in range(1, i + 1):
            other_full = numbering.pay(a[0], b[0])
            retained.extend((a[1:], b[1:]))
            if round_index == i:
                final = numbering.row(full[0], other_full[0])
            else:
                full_output = numbering.pay(full[0], other_full[0])
            a, b = full[1:], other_full[1:]
            if round_index < i:
                full = full_output
        pending.append(final)
        bodies.append(tuple(retained + [a, b, final.fresh]))
        guards.append(s[4:])
    assert len(numbering.tape) + len(pending) == k * k + 7 * k - 5
    return tuple(numbering.tape), tuple(pending), bodies, guards, numbering.next_name


def finite_plan():
    numbering, groups = ordinary_stock(5)
    a, b, *groups = groups
    groups.extend(numbering.pay(a[j], b[j]) for j in range(2))
    four = a[2:]
    c, d, *groups = groups
    groups.append(numbering.pay(c[0], d[0]))
    five = c[1:]
    six, right, left, old_spare = groups
    pending = (numbering.row(*four[:2]), numbering.row(*five[:2]), numbering.row(*six[:2]),
               numbering.row(left[0], right[0]))
    return tuple(numbering.tape), pending, old_spare, numbering.next_name


@dataclass(frozen=True)
class Replay:
    state: State
    factors: tuple
    tape: tuple

    @classmethod
    def start(cls):
        return cls(State.seed(), (law3.seed_part(),), ())

    def pay(self, row):
        state = self.state.copy()
        row.pay(state)
        old, = (p for p in self.factors if row.x in p.varof)
        assert row.y in old.varof and law3.meets(old, row.x, row.y)
        children = tuple(law3.birth(old, row.x, row.y, row.fresh))
        parts = tuple(part for part in self.factors if part is not old) + children
        replay = Replay(state, parts, self.tape + (row,))
        assert {part.names for part in state.parts} == physical_parts(replay.tape)
        assert {part.names for part in state.parts} == {frozenset(part.names) for part in parts}
        return replay

    def play(self, payments):
        replay = self
        mass = Fraction(1)
        for row in payments:
            mass *= pair_weight(replay.state, (row.x, row.y))
            replay = replay.pay(row)
        return replay, mass

    def world_description(self, mapping=None):
        renaming = mapping or {}
        result = []
        for part in self.factors:
            factors = []
            for block in part.blocks:
                groups = [tuple(sorted(renaming.get(n, n) for n in law3.var_names(v))) for v in block.vars]
                order = sorted(range(len(groups)), key=groups.__getitem__)
                words = tuple(sorted(sum(((w >> i) & 1) << j for j, i in enumerate(order)) for w in block.words))
                factors.append((tuple(groups[i] for i in order), words))
            result.append((part.parity, tuple(sorted(factors))))
        return tuple(sorted(result))


def literal_play(diagram, allowed, live, tape):
    for row in tape:
        payers = (row.x, row.y)
        assert set(payers) <= live and diagram.meet(allowed, payers)
        allowed = diagram.exists(diagram.and_(allowed, diagram.primitive(payers + row.fresh)), set(payers))
        assert allowed and diagram.negate(allowed)
        live = live.difference(payers).union(row.fresh)
    return allowed, live


def projections(diagram, allowed, live, marker):
    hidden = live.difference(marker)
    projected_allowed = diagram.exists(allowed, set(hidden))
    projected_missing = diagram.exists(diagram.negate(allowed), set(hidden))
    words = []
    for word in range(64):
        named = sum(1 << (name - 1) for i, name in enumerate(marker) if (word >> i) & 1)
        words.append((diagram.allows(projected_allowed, named), diagram.allows(projected_missing, named)))
    assert all(a and b == (word not in (0, 63)) for word, (a, b) in enumerate(words))
    return {"allowed_words": sum(a for a, _ in words), "missing_words": sum(b for _, b in words),
            "missing_excludes_only_constants": True}


def pair_weight(state, pair):
    assert state.can_meet(*pair)
    n = sum(len(part) for part in state.parts)
    return Fraction(2, n * (len(state.part_of(pair[0])) - 1))


def new_six(next_name):
    return tuple(range(next_name, next_name + 6))


def projected_step(state, pair, fresh):
    state = state.copy()
    move = state.step(*pair, fresh)
    survivors = move.old.name_mask ^ names_mask(pair)
    separated = sum(bool(part.name_mask & survivors) for part in move.parts) > 1
    return state, separated


def common_end(tape, pending):
    """Replay one order for each last issue and compare the whole predicates."""
    initial, initial_mass = Replay.start().play(tape)
    diagram = Diagram()
    allowed, live = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), tape)
    latest_results = []
    canonical_allowed = None
    canonical_factorization = None
    end = None
    for last in range(len(pending)):
        order = tuple(i for i in range(len(pending)) if i != last) + (last,)
        paid = tuple(pending[i] for i in order)
        after, suffix_mass = initial.play(paid)
        words, names = literal_play(diagram, allowed, live, paid)
        desc = after.world_description()
        if end is None:
            end = after
            canonical_allowed = words
            canonical_factorization = desc
        assert words == canonical_allowed and desc == canonical_factorization
        assert len(after.state.parts) == 1 and len(after.state.part_of(paid[-1].fresh[0])) == len(names)
        latest_results.append({
            "payment_order": order,
            "latest_issue": paid[-1].fresh,
            "prep_probability_to_final_orders": initial_mass,
            "final_payments_probability": suffix_mass,
            "entire_named_path_probability": initial_mass * suffix_mass,
            "literal_projections": projections(diagram, words, names, paid[-1].fresh),
        })
    return end, latest_results


def older_options(state, receipt):
    part = state.part_of(receipt[0])
    return sorted(part.names.difference(receipt)) if part is not None else []


def scale_role(body, guard, marker, name):
    if name in guard:
        return "one_of_two_guard_names"
    if name in body:
        return "internal_old_partner"
    return "outside_the_guarded_participation"


def scaling_profile(replay, marker, body_groups, guard, fresh, second_fresh):
    state = replay.state
    body = set().union(*map(set, body_groups))
    old = older_options(state, marker)
    per_slot = []
    for x in marker:
        outcomes = {y: projected_step(state, (x, y), fresh)[1] for y in old}
        assert outcomes == {y: y not in body for y in old}
        per_slot.append(outcomes)
    assert all(row == per_slot[0] for row in per_slot)
    outcomes = per_slot[0]
    by_role = defaultdict(Counter)
    for q, loses in outcomes.items():
        counter = by_role[scale_role(body, guard, marker, q)]
        counter["older_partners"] += 1
        counter["losing_partners" if loses else "preserving_partners"] += 1

    # Check the older-name substitute at each body group. Any other name within
    # that issue follows by physical symmetry fixing the nominated partner.
    rivals = []
    for group in body_groups:
        if group == marker:
            continue
        rival = group[0]
        preserving = [q for q in old if q != rival and projected_step(state, (rival, q), fresh)[1] == outcomes[q]]
        assert len(preserving) == len(old) - 1
        rivals.append({"older_example": rival, "equivalent_names_in_issue": len(group),
                       "shared_partners_with_same_outcome": len(preserving)})

    guard_after, guard_loss = projected_step(state, guard, fresh)
    marked_pair_after, marked_pair_loss = projected_step(state, marker[:2], fresh)
    n = len(state.part_of(marker[0]))
    weight = pair_weight(state, (marker[0], old[0]))
    served = 6 * len(old) * weight
    no_loss = 6 * sum(not loses for loses in outcomes.values()) * weight

    # Recurrence check after all possible nonlosing first draws. A fixed old
    # name and one marked slot represent their issuing groups independently.
    successor_weights = Counter()
    per_group = []
    for group in body_groups:
        if group == marker:
            continue
        after, loss = projected_step(state, (marker[0], group[0]), fresh)
        assert not loss
        following = older_options(after, fresh)
        outcomes_after = {q: projected_step(after, (fresh[0], q), second_fresh)[1] for q in following}
        represent = 6 * len(group)
        first_mass = represent * weight
        second_weight = pair_weight(after, (fresh[0], following[0]))
        count_no_loss = sum(not z for z in outcomes_after.values())
        assert count_no_loss == len(body) - 6 + (1 if len(group) == 4 else 4)
        successor_weights["both_services_first_preserves"] += first_mass * 6 * len(following) * second_weight
        successor_weights["both_services_both_preserve"] += first_mass * 6 * count_no_loss * second_weight
        per_group.append({"first_older": group[0], "first_older_issue_size": len(group),
                          "second_preserving_partner_count_per_slot": count_no_loss})
    assert len(body) - 6 == sum(not z for z in outcomes.values())
    assert served == Fraction(6 * (n - 6), comb(n, 2))
    return {
        "marker": marker,
        "body_size_including_marker": len(body),
        "guard_pair": guard,
        "older_partners_per_slot": len(old),
        "losing_partners_per_slot": sum(outcomes.values()),
        "preserving_partners_per_slot": sum(not z for z in outcomes.values()),
        "all_six_partner_vectors_identical": True,
        "by_older_partner_role": dict(by_role),
        "service_probability": served,
        "service_and_separation_probability": served - no_loss,
        "service_and_preservation_probability": no_loss,
        "preservation_given_service": no_loss / served,
        "older_substitutes_in_same_body": rivals,
        "pay_both_guard_names": {"loss": guard_loss, "part_sizes": sorted(map(len, guard_after.parts))},
        "pay_two_marked_names": {"loss": marked_pair_loss, "part_sizes": sorted(map(len, marked_pair_after.parts))},
        "two_draw_check": {**successor_weights, "by_first_old_issue": per_group},
    }


def scaling(k):
    tape, pending, bodies, guards, next_name = scaling_plan(k)
    common, histories = common_end(tape, pending)
    next_groups = [new_six(next_name), new_six(next_name + 6)]
    rate = [scaling_profile(common, p.fresh, groups, guard, *next_groups)
            for p, groups, guard in zip(pending, bodies, guards, strict=True)]
    live = next(iter(common.state.parts)).names
    intact_sixes = [row.fresh for row in common.tape if set(row.fresh) <= live]
    assert set(intact_sixes) == {p.fresh for p in pending}
    assert len({r["service_and_preservation_probability"] for r in rate}) == k
    return {
        "births": len(common.tape), "eligible": len(live), "intact_sixes": sorted(intact_sixes),
        "unmarked_next_loss_probability": unmarked_next(common, next_groups[0]),
        "common_prefix": [(r.x, r.y, r.fresh) for r in tape],
        "commuting_payments": [(r.x, r.y, r.fresh) for r in pending],
        "histories": histories, "profiles": rate,
    }


def issuers(replay):
    owner = {name: 0 for name in SEED}
    for index, row in enumerate(replay.tape, 1):
        owner.update((name, index) for name in row.fresh)
    return owner


def prepare_old_groups(names, owner):
    groups = defaultdict(list)
    for name in sorted(names):
        groups[owner[name]].append(name)
    return tuple(groups.values())


def successive_uses(state, receipt, owner, next_name, depth=3):
    levels = [Counter(path_classes=0, service_before_first_loss=Fraction(), first_separation=Fraction(),
                      service_without_loss=Fraction()) for _ in range(depth)]

    def visit(current, marked, known, first_new, level, path):
        fresh = new_six(first_new)
        groups = prepare_old_groups(older_options(current, marked), known)
        for g in groups:
            pay = marked[0], g[0]
            mass = path * 6 * len(g) * pair_weight(current, pay)
            after, separates = projected_step(current, pay, fresh)
            row = levels[level]
            row["path_classes"] += 1
            row["service_before_first_loss"] += mass
            row["first_separation" if separates else "service_without_loss"] += mass
            if not separates and level + 1 < depth:
                issued = dict(known)
                issued.update((name, first_new) for name in fresh)
                visit(after, fresh, issued, first_new + 6, level + 1, mass)

    # Seed and birth identifiers are less than any subsequently allocated name.
    visit(state, receipt, owner, next_name, 0, Fraction(1))
    for row in levels:
        assert row["first_separation"] + row["service_without_loss"] == row["service_before_first_loss"]
        row["first_separation_given_arrival_and_service"] = (
            row["first_separation"] / row["service_before_first_loss"] if row["service_before_first_loss"] else None)
    return levels


def missing_word_count(replay):
    total = []
    for part in replay.factors:
        even, odd = 1, 0
        for block in part.blocks:
            squeezed = [(i, len(v)) for i, v in enumerate(block.vars) if isinstance(v, tuple)]
            factor_counts = [0, 0]
            for word in block.words:
                weights = []
                for i, size in squeezed:
                    bit = (word >> i) & 1
                    weights.append((1 << (size - 1)) - (bit == 0) - (bit == size % 2))
                factor_counts[word.bit_count() % 2] += prod(weights)
            a, b = factor_counts
            even, odd = even * a + odd * b, even * b + odd * a
        total.append([even, odd][part.parity])
    return prod(total)


def successor_word_counts(replay, marker, next_name):
    groups = prepare_old_groups(older_options(replay.state, marker), issuers(replay))
    mass = Counter()
    for group in groups:
        pair = (marker[0], group[0])
        fresh = new_six(next_name)
        after = replay.pay(Row(*pair, fresh, names_mask(fresh)))
        mass[missing_word_count(after)] += 6 * len(group) * pair_weight(replay.state, pair)
    return dict(sorted(mass.items()))


def unmarked_next(replay, fresh):
    owner = issuers(replay)
    chance = Fraction()
    total = Fraction()
    for part in replay.state.parts:
        groups = prepare_old_groups(part.names, owner)
        for a, b in combinations_with_replacement(groups, 2):
            number = comb(len(a), 2) if a is b else len(a) * len(b)
            if not number:
                continue
            pair = tuple(a[:2]) if a is b else (a[0], b[0])
            _, loses = projected_step(replay.state, pair, fresh)
            weight = pair_weight(replay.state, pair) * number
            total += weight
            chance += weight * loses
    assert total == 1
    return chance


def finite():
    tape, pending, spare, next_name = finite_plan()
    common, histories = common_end(tape, pending)
    owner = issuers(common)
    rates = [successive_uses(common.state, p.fresh, owner, next_name) for p in pending]
    signatures = {tuple(row["first_separation"] for row in level) for level in rates}
    assert len({r[0]["service_before_first_loss"] for r in rates}) == 1
    ordinary = pending[-1].fresh
    mapping = {a: b for a, b in zip(ordinary, spare, strict=True)}
    mapping.update({b: a for a, b in zip(ordinary, spare, strict=True)})
    assert common.world_description(mapping) == common.world_description()
    assert successive_uses(common.state, spare, owner, next_name) == rates[-1]
    output = {
        "births": len(common.tape), "eligible": len(common.state.part_of(ordinary[0])),
        "common_prefix": [(r.x, r.y, r.fresh) for r in tape],
        "commuting_payments": [(r.x, r.y, r.fresh) for r in pending],
        "histories": histories,
        "first_loss_profiles_in_order_4_5_6_cross": rates,
        "distinct_first_loss_profiles": len(signatures),
        "interchangeable_older_six_for_cross_result": spare,
        "whole_swap_and_all_profile_rates_agree": True,
        "unmarked_next_loss_probability": unmarked_next(common, new_six(next_name)),
    }
    if len(signatures) < 4:
        output["next_missing_word_count_distributions"] = [successor_word_counts(common, p.fresh, next_name)
                                                            for p in pending]
    return output


def fixed_last_plan(lengths, unique_six):
    """Make the final four literal paid pairs common across the four histories."""
    numbering, sixes = ordinary_stock(len(lengths))
    arms = []
    for s in sixes:
        u = numbering.pay(*s[:2])
        v = numbering.pay(*s[2:4])
        w = numbering.pay(u[0], v[0])
        arms.append({"a": u[1:], "b": v[1:], "full": w, "guard": s[4:], "reserve": (u[-1], v[-1]), "fours": []})

    for arm, length in zip(arms, lengths, strict=True):
        for i in range(length // 2):
            a, b, full = (arm[name] for name in ("a", "b", "full"))
            other = numbering.pay(a[0], b[0])
            arm["fours"].extend((a[1:], b[1:]))
            arm.update(a=full[1:], b=other[1:])
            if unique_six and i == length // 2 - 1:
                arm["pending_even_pair"] = (full[0], other[0])
            else:
                arm["full"] = numbering.pay(full[0], other[0])
    if unique_six:
        for arm in arms:
            arm["full"] = numbering.pay(*arm["pending_even_pair"])

    descriptions = []
    for arm, length in zip(arms, lengths, strict=True):
        close = (arm["reserve"][0], arm["full"][0]) if unique_six else arm["reserve"]
        result = numbering.pay(*close)
        remaining = [tuple(n for n in g if n not in close) for g in (*arm["fours"], arm["a"], arm["b"], arm["full"])]
        descriptions.append({"internal_crosses": length, "guard": arm["guard"], "last_pair": close, "last_issue": result,
                             "body": (*remaining, result)})
    return tuple(numbering.tape), descriptions, numbering.next_name


def body_bijection(first, second, a_arms, b_arms):
    later = {item["internal_crosses"]: item for item in b_arms}
    mapping = {n: n for part in first.state.parts for n in part.names}
    for a in a_arms:
        b = later[a["internal_crosses"]]
        mapping.update(zip(a["guard"], b["guard"], strict=True))
        x, y = (sorted(map(sorted, item["body"]), key=lambda g: (len(g), g)) for item in (a, b))
        for xs, ys in zip(x, y, strict=True):
            mapping.update(zip(xs, ys, strict=True))
    assert sorted(mapping.values()) == sorted(n for part in second.state.parts for n in part.names)
    assert first.world_description(mapping) == second.world_description()
    return mapping


def fixed_last_variation(unique_six):
    assignments = [(2, 4, 6, 8), (4, 6, 8, 2), (6, 8, 2, 4), (8, 2, 4, 6)]
    histories = []
    anchor = None
    finals = None
    diagram = Diagram()
    literal_anchor = None
    for assign in sorted(assignments, key=lambda a: a[-1]):
        rows, arms, next_name = fixed_last_plan(assign, unique_six)
        replay, path_probability = Replay.start().play(rows)
        literal_payments = [(r.x, r.y, r.fresh) for r in rows[-4:]]
        if anchor is None:
            anchor = (replay, arms)
            finals = literal_payments
            literal_anchor = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), rows)
        assert literal_payments == finals
        mapping = body_bijection(anchor[0], replay, anchor[1], arms)
        marker = rows[-1].fresh
        slot = marker[0]
        literal_allowed, literal_live = literal_anchor
        inverse = {dest: source for source, dest in mapping.items()}
        assert set(inverse.values()) == literal_live
        marker_words = projections(diagram, literal_allowed, literal_live, tuple(inverse[n] for n in marker))
        live = set(mapping.values())
        body = set().union(*map(set, arms[-1]["body"]))
        triples = {n for g in arms[-1]["body"] if len(g) == 3 for n in g}
        groups = older_options(replay.state, marker)
        for x in marker:
            observed = {q for q in groups if not projected_step(replay.state, (x, q), new_six(next_name))[1]}
            assert observed == body.difference(marker, triples)
        count = len(observed)
        assert count == 4 * assign[-1] + (11 if unique_six else 8)
        price = pair_weight(replay.state, (slot, groups[0]))
        intact = [r.fresh for r in rows[:-1] if set(r.fresh) <= live]
        in_body = [g for g in intact if set(g) <= body]
        if unique_six:
            assert not in_body
        else:
            older, = in_body
            swap = {a: b for a, b in zip(marker, older, strict=True)}
            swap.update({b: a for a, b in zip(marker, older, strict=True)})
            assert replay.world_description(swap) == replay.world_description()
        older_profiles = [{"issue": g, "older_preserving_partners": sum(
            not projected_step(replay.state, (g[0], q), new_six(next_name))[1]
            for q in older_options(replay.state, g))} for g in intact]
        if unique_six:
            assert all(c["older_preserving_partners"] != count for c in older_profiles)
        histories.append({"internal_crosses": assign, "named_path_probability": path_probability,
                          "last_issue": marker, "whole_present_map_from_first": mapping,
                          "marked_issue_projection": marker_words,
                          "marked_slot_preserving_partners": count, "service_probability": price * 6 * len(groups),
                          "service_and_preservation_probability": price * 6 * count,
                          "older_intact_sixes_in_marked_body": in_body, "older_issues_preserving_profiles": older_profiles,
                          "births": len(rows), "eligible": len(live),
                          "tape": [(r.x, r.y, r.fresh) for r in rows]})
    return {"four_common_closing_payments": finals, "histories": histories}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--panel", choices=("all", "scale", "finite", "fixed"), default="all")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {}
    if args.panel in ("all", "scale"):
        result["scaling"] = {k: scaling(k) for k in (4, 5)}
    if args.panel in ("all", "finite"):
        result["finite_tail"] = finite()
    if args.panel in ("all", "fixed"):
        result["same_literal_payments"] = {"with_interchangeable_older_issue": fixed_last_variation(False),
                                          "one_intact_issue_per_body": fixed_last_variation(True)}
    previous = json.loads((RESEARCH / "AFTER-USE-20261214-001/four/results.json").read_text())
    old_rows = previous["initial"].values()
    assert all(len(m) == 920 for m in previous["initial_W_marked_bijections_from_anchor"].values())
    service = {r["one_W_and_older_service"] for r in old_rows}
    loss = {r["one_W_and_older_separation"] for r in old_rows}
    assert len(service) == len(loss) == 1
    result["previous_matched_paid_answer"] = {
        "histories": len(previous["initial"]), "complete_marked_bijections": True,
        "older_exchangeable_issue": previous["common_older_exchangeable_six"],
        "service_probability": service.pop(), "service_and_separation_probability": loss.pop(),
    }
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as output:
            output.write(text)


if __name__ == "__main__":
    main()
