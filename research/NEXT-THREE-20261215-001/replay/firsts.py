"""Price first physical losses through three whole-family services."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "MANY-VISITS-20261215-001/replay"))
from last import Diagram, PREFIX, checked, row, snapshot, watch_status
from replay import literal_play
from retired_guard import check_actual_parts, issue, native_lost


SEED = (*PREFIX[:6], (39, 40), (41, 42))
T, A, B = (43, 44), tuple(range(45, 51)), tuple(range(51, 57))
ROOTS = {"J": (45, 51), "P": (43, 45)}
WATCHES = {"J": (43, 47), "P": (44, 51)}


def part_sets(native):
    return sorted((tuple(sorted(part.names)) for part in native.state.parts), key=lambda part: part[0])


def roles(native, family, marks):
    for part in part_sets(native):
        if family.isdisjoint(part):
            continue
        assert set(part) <= family
        groups = defaultdict(list)
        for name in part:
            groups[(issue(name), name if name in marks else None)].append(name)
        pairs = []
        for group in groups.values():
            if len(group) > 1:
                pairs.append((tuple(group[:2]), comb(len(group), 2)))
        for one, other in combinations(groups.values(), 2):
            pairs.append((tuple(sorted((one[0], other[0]))), len(one) * len(other)))
        assert sum(n for _, n in pairs) == comb(len(part), 2)
        for pair, n in pairs:
            yield pair, n, frozenset(part)


def opening(d):
    state = snapshot(d)
    for rank, pair in enumerate(SEED, 1):
        state = checked(d, state, row(rank, pair), reverse=True)
    assert state[1].state.part_of(T[0]).names == set((*T, *A, *B))
    check_actual_parts(d, *state)
    return state


def fourteen(d, before):
    family = set((*T, *A, *B))
    count = Counter()
    raw = []
    for pair in combinations(sorted(family), 2):
        payment = row(9, pair)
        actual = checked(d, before, payment, reverse=True)
        living = family.difference(pair).union(payment.fresh)
        parts = sorted(len(part) for part in part_sets(actual[1]) if set(part) <= living)
        losses = native_lost(before[1], actual[1], payment)
        count[tuple(parts), len(losses)] += 1
        raw.append({"pair": pair, "daughter_sizes": parts, "lost_meetings": len(losses)})
    assert sum(count.values()) == 91
    return {
        "each_pair_global_price": Fraction(2, len(before[0][1]) * 13),
        "groups": [{"daughter_sizes": sizes, "lost_meetings": lost, "multiplicity": amount}
                   for (sizes, lost), amount in sorted(count.items())],
        "physical_labels": raw,
    }


def alternative_classes(fixed):
    groups = []
    for block in (T, A, B):
        loose = tuple(name for name in block if name not in fixed)
        groups.extend((name,) for name in block if name in fixed)
        if loose:
            groups.append(loose)
    for values in groups:
        if len(values) > 1:
            yield tuple(values[:2]), comb(len(values), 2)
    for a, b in combinations(groups, 2):
        yield tuple(sorted((a[0], b[0]))), len(a) * len(b)


def check_direct(d, prefix, source_pair, watch, continuation, lost, variants):
    must_pay = {name for payment in continuation for name in (payment.x, payment.y)}
    fixed = must_pay.union(source_pair, watch)
    candidates = []
    failure_counts = Counter()
    for candidate, multiple in alternative_classes(fixed):
        if candidate == source_pair:
            assert multiple == 1
            continue
        if not must_pay.isdisjoint(candidate):
            failure_counts["spends a required actual name"] += multiple
            continue
        if candidate not in variants:
            chosen = literal_play(d, *prefix[0], (row(9, candidate),))
            owns_watch = set(watch) <= chosen[1] and d.meet(chosen[0], watch)
            variants[candidate] = chosen, owns_watch
        chosen, owns_watch = variants[candidate]
        for payment in continuation:
            before = chosen
            pair = payment.x, payment.y
            assert set(pair) <= before[1]
            if not d.meet(before[0], pair):
                failure_counts["refused payment"] += multiple
                break
            chosen = literal_play(d, *before, (payment,))
        else:
            watch_reps = {}
            for a, b in lost:
                if a in chosen[1] and b in chosen[1]:
                    watch_reps.setdefault((min(issue(a), issue(b)), max(issue(a), issue(b))), (a, b))
            saving = next((w for w in watch_reps.values() if d.meet(before[0], w) and d.meet(chosen[0], w)), None)
            if saving:
                candidates.append({"pair": candidate, "multiplicity": multiple, "source_watch": owns_watch, "watch": saving})
            else:
                failure_counts["legal watch lost again or already refused"] += multiple
    weak = sum(item["multiplicity"] for item in candidates)
    assert sum(failure_counts.values()) + weak == 90
    return {"weak_count": weak,
            "strong_count": sum(item["multiplicity"] for item in candidates if item["source_watch"]),
            "witnesses": candidates, "others": failure_counts}


def price(d, prefix, name, *, pilot, links, link_pilot):
    source = row(9, ROOTS[name])
    initial = checked(d, prefix, source, reverse=True)
    family = frozenset((*T, *A, *B)).difference(ROOTS[name]).union(source.fresh)
    parts_at_start = sorted(len(p) for p in part_sets(initial[1]) if set(p) <= family)
    assert parts_at_start == ([2, 16] if name == "J" else [6, 12])
    watch = WATCHES[name]
    assert tuple(watch_status(d, stage, watch) for stage in (prefix, initial)) == ("offered", "refused")
    samples, rank_tally, rank_weight, leaf_counts = [], defaultdict(Counter), defaultdict(Counter), Counter()
    end_rank = 2 if pilot else 3
    direct_diagram, direct_prefix, variants = None, None, {}
    direct_checked = 0

    def walk(state, lineage, unhit, tape, mass, multiplicity, score):
        nonlocal direct_diagram, direct_prefix, variants, direct_checked
        depth = len(tape) + 1
        assert len(lineage) == 18 + 4 * (depth - 1)
        for serial, (pair, count, actor) in enumerate(roles(state[1], lineage, watch)):
            if pilot and depth == 1 and serial == pilot:
                break
            if links and depth == 1:
                direct_diagram = direct_prefix = None
                variants = {}
            payment = row(9 + depth, pair)
            next_state = checked(d, state, payment)
            lost = native_lost(state[1], next_state[1], payment)
            first = bool(lost) and actor <= unhit
            assert actor <= unhit or unhit.isdisjoint(actor)
            family_price = Fraction(2, len(lineage) * (len(actor) - 1))
            next_mass = mass * family_price * count
            next_count = multiplicity * count
            next_tape = (*tape, payment)
            next_lineage = lineage.difference(pair).union(payment.fresh)
            next_unhit = unhit
            if first:
                next_unhit = unhit.difference(actor)
            elif actor <= unhit:
                next_unhit = unhit.difference(pair).union(payment.fresh)
            rank_tally[depth]["all_tapes"] += next_count
            rank_tally[depth]["representatives"] += 1
            rank_weight[depth]["all_tapes"] += next_mass
            divided = sum(1 for p in part_sets(next_state[1])
                          if set(p) <= actor.difference(pair).union(payment.fresh)) > 1
            if divided and not lost:
                rank_tally[depth]["division_without_loss"] += next_count
                rank_weight[depth]["division_without_loss"] += next_mass
            if lost:
                rank_tally[depth]["any_physical_loss"] += next_count
                rank_weight[depth]["any_physical_loss"] += next_mass
            if first:
                rank_tally[depth]["first_loss"] += next_count
                rank_weight[depth]["first_loss"] += next_mass
                item = {"family_rank": depth, "tape": [(p.x, p.y) for p in next_tape], "last_actor": sorted(actor),
                        "first_loss_count": len(lost), "first_named_watch": lost[0],
                        "multiplicity": next_count, "price_with_multiplicity": next_mass}
                if links and (not link_pilot or direct_checked < link_pilot):
                    if direct_diagram is None:
                        direct_diagram = Diagram()
                        direct_prefix = opening(direct_diagram)
                    result = check_direct(direct_diagram, direct_prefix, ROOTS[name], watch, next_tape, lost, variants)
                    direct_checked += 1
                    for mode in ("weak", "strong"):
                        if result[f"{mode}_count"]:
                            rank_tally[depth][f"{mode}_linked_first_loss"] += next_count
                            rank_weight[depth][f"{mode}_linked_first_loss"] += next_mass
                    item["links"] = result
                samples.append(item)
            next_score = score + int(first)
            if depth < end_rank:
                walk(next_state, next_lineage, next_unhit, next_tape, next_mass, next_count, next_score)
            else:
                leaf_counts[next_score] += next_mass

    walk(initial, family, family, (), Fraction(1), 1, 0)
    if not pilot:
        assert all(rank_weight[i]["all_tapes"] == 1 for i in range(1, 4))
        assert sum(leaf_counts.values()) == 1
        assert sum(count * weight for count, weight in leaf_counts.items()) == sum(
            weights["first_loss"] for weights in rank_weight.values())
    return {
        "paid_source": ROOTS[name], "source_watch": watch, "initial_daughters": parts_at_start,
        "multiplicities": rank_tally, "weights": rank_weight,
        "expected_first_losses": sum(c["first_loss"] for c in rank_weight.values()),
        "expected_weak_linked_first_losses": sum(c["weak_linked_first_loss"] for c in rank_weight.values()) if links else None,
        "expected_strong_linked_first_losses": sum(c["strong_linked_first_loss"] for c in rank_weight.values()) if links else None,
        "direct_representatives_checked": direct_checked,
        "distribution_of_number": leaf_counts, "actual_first_loss_representatives": samples,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--links", action="store_true")
    parser.add_argument("--link-pilot", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    d = Diagram()
    prefix = opening(d)
    result = {"prepared_cut": fourteen(d, prefix) if not args.pilot else None}
    for kind in ROOTS:
        d = Diagram()
        result[kind] = price(d, opening(d), kind, pilot=args.pilot, links=args.links or args.link_pilot,
                             link_pilot=args.link_pilot)
    rendered = json.dumps(result, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
