"""Exact first draws, service of the new six, and its comparative effects."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
SOURCE = RESEARCH / "TOUCH-THE-CHANGE-20261214-001/counts"
sys.path.insert(0, str(SOURCE))
from check import Cut, cut_at, factor_description, issue, payer_classes, saved, separation, var_names, verify_mapping


RESERVE = tuple(range(27, 33))
X = tuple(range(93, 99))
Y = tuple(range(99, 105))
EVENTS = (
    "old_separation", "service", "use", "strict_use", "intact_ordinary_spare", "ordinary_comparison_no_loss",
    "older_comparison_no_loss", "use_f_spent_first", "use_f_spent_second", "use_f_other_part",
    "use_f_comparison_loses", "use_f_comparison_keeps",
)


def load_starts():
    census = saved("census/results.json")["rows"]
    prepared = {row["settings"]: Cut.from_seed(row["preparation"]) for row in census}
    witness = json.loads((SOURCE / "results.json").read_text())["witness"]
    cuts = [cut_at((name, tuple(p), tuple(q)), prepared) for name, p, q in witness["stems"]]
    mapping = {int(n): m for n, m in witness["name_bijection"].items()}
    verify_mapping(cuts[0].groups(), cuts[1].groups(), "both", mapping)
    return cuts, mapping, witness["guard_conditions"]


def named_draw_weight(cut, pair):
    assert cut.state.can_meet(*pair)
    eligible = sum(len(part) for part in cut.state.parts)
    return Fraction(2, eligible * (len(cut.state.part_of(pair[0])) - 1))


def has_all(cut, names):
    return all(cut.state.part_of(name) is not None for name in names)


def issued_factor(cut, names):
    part, = (p for p in cut.factors if names[0] in p.varof)
    assert set(names) <= set(part.names)
    blocks = [block for block in part.blocks if any(set(names) <= set(var_names(v)) for v in block.vars)]
    block, = blocks
    return part, block


def new_six_form(cut, names):
    part, factor = issued_factor(cut, names)
    if len(part.names) == 6:
        return "own_part"
    if len(factor.vars) == 1 and factor.words == frozenset((0, 1)):
        return "mixed_at_total_parity"
    return "in_a_joint_condition"


def swap_with_reserve(cut, names, reserve=RESERVE):
    if not has_all(cut, reserve):
        return "reserve_spent"
    mapping = {}
    for a, b in zip(names, reserve, strict=True):
        mapping[a], mapping[b] = b, a
    if factor_description(cut, mapping) == factor_description(cut, {}):
        return "whole_relation_exchange"
    return "exchange_unverified"


def describe_first(before, after, pair, guard):
    singles = set(guard["guard_names"])
    groups = [set(g) for g in guard["tied_mixed_groups"]]
    used = len(singles.intersection(pair))
    touches = sum(bool(set(pair).intersection(names)) for names in groups)
    retained = any(singles <= {n for v in b.vars for n in var_names(v)} and len(b.vars) > 2
                   for part in after.factors for b in part.blocks)
    if used:
        category = f"spends_{used}_guard_names"
    elif touches:
        category = "touches_groups_condition_kept" if retained else "touches_groups_condition_removed"
    elif len(before.state.part_of(pair[0])) == 2:
        category = "detached_pair"
    else:
        category = "other"
    new_form = new_six_form(after, X)
    _, new_factor = issued_factor(after, X)
    shares_guard = singles <= {n for v in new_factor.vars for n in var_names(v)}
    link = "no_joint_condition"
    if new_form == "in_a_joint_condition":
        link = "shares_existing_guard" if shares_guard else "different_condition"
    return {
        "first_kind": category,
        "guard_names_spent": used,
        "participating_groups_touched": touches,
        "both_guard_names_still_in_joint_condition": retained,
        "new_six_form": new_form,
        "new_six_condition": link,
        "new_six_reserve_exchange": swap_with_reserve(after, X),
        "new_six_part_size": len(after.state.part_of(X[0])),
    }


def old_names_by_issue(part, excluded):
    by = defaultdict(list)
    for name in sorted(part.names):
        if name not in excluded:
            by[issue(name)].append(name)
    return list(by.values())


def old_spares(cut, older, new_six):
    part, = (p for p in cut.factors if older in p.varof)
    spare = []
    for b in part.blocks:
        if len(b.vars) == 1 and b.words == frozenset((0, 1)):
            names = var_names(b.vars[0])
            if len(names) == 6 and len(set(map(issue, names))) == 1 and older not in names and set(names) != set(new_six):
                spare.append(names)
    return sorted(spare)


def compare_older(cut, newer, older, resolve):
    if not has_all(cut, RESERVE):
        reserve_status = "spent_first"
    elif older in RESERVE:
        reserve_status = "spent_second"
    elif not cut.state.can_meet(RESERVE[0], older):
        reserve_status = "other_part"
    elif resolve(tuple(sorted((RESERVE[0], older))))[0]:
        reserve_status = "comparison_loses"
    else:
        reserve_status = "comparison_keeps"

    spares = old_spares(cut, older, newer)
    ordinary = next((names for names in spares if not resolve(tuple(sorted((names[0], older))))[0]), None)
    alternative = ordinary[0] if ordinary else None
    if alternative is None:
        for names in old_names_by_issue(cut.state.part_of(older), set(newer) | {older}):
            rival = names[0]
            if not resolve(tuple(sorted((rival, older))))[0]:
                alternative = rival
                break
    return {
        "f_status": reserve_status,
        "intact_ordinary_spare": bool(spares),
        "ordinary_comparison": ordinary,
        "older_comparison": alternative,
    }


def following(cut, last=False):
    @cache
    def resolve(pair):
        after, row, move = cut.next(pair)
        return separation(move, row)[0], after

    sums = Counter({key: Fraction() for key in EVENTS})
    service = []
    eligible = sum(len(part) for part in cut.state.parts)
    total = Fraction()
    counts = Counter()
    for pair, multiplicity, size in payer_classes(cut.state, last):
        weight = Fraction(2 * multiplicity, eligible * (size - 1))
        total += weight
        counts["legal_named_pairs"] += multiplicity
        counts["checked_classes"] += 1
        separates, after = resolve(pair)
        sums["old_separation"] += weight * separates
        if len(set(pair).intersection(X)) != 1:
            continue
        older, = set(pair).difference(X)
        record = {"older": older, "pair": pair, "weight": weight, "payers": multiplicity, "part_size": size,
                  "separates": separates}
        sums["service"] += weight
        if separates:
            sums["use"] += weight
            rival = compare_older(cut, X, older, resolve)
            record.update(rival)
            sums["use_f_" + rival["f_status"]] += weight
            sums["intact_ordinary_spare"] += weight * rival["intact_ordinary_spare"]
            sums["ordinary_comparison_no_loss"] += weight * (rival["ordinary_comparison"] is not None)
            sums["older_comparison_no_loss"] += weight * (rival["older_comparison"] is not None)
            if rival["ordinary_comparison"] is not None:
                record["new_y_ordinary_exchange"] = swap_with_reserve(after, Y, rival["ordinary_comparison"])
            if rival["f_status"] == "comparison_keeps":
                sums["strict_use"] += weight
                record["new_y_reserve_exchange"] = swap_with_reserve(after, Y)
                record["new_y_form"] = new_six_form(after, Y)
        service.append(record)
    assert total == 1
    assert sum(sums[k] for k in EVENTS if k.startswith("use_f_")) == sums["use"]
    s = len(cut.state.part_of(X[0]))
    assert sums["service"] == Fraction(12 * (s - 6), eligible * (s - 1))
    resolve.cache_clear()
    return sums, service, counts


def weighted_record(target, rate, weight, first_loss):
    target["first_mass"] += weight
    target["first_separation"] += weight * first_loss
    for event, fraction in rate.items():
        target[event] += weight * fraction
        if event in ("old_separation", "service", "use", "strict_use"):
            target["first_separation_and_" + event] += weight * fraction * first_loss


def normalized(totals):
    output = dict(totals)
    for name in ("use", "strict_use"):
        output[name + "_given_service"] = totals[name] / totals["service"] if totals["service"] else None
        output[name + "_given_first"] = totals[name] / totals["first_mass"] if totals["first_mass"] else None
    if totals["first_separation"]:
        output["use_given_first_separation"] = totals["first_separation_and_use"] / totals["first_separation"]
        output["strict_use_given_first_separation"] = (
            totals["first_separation_and_strict_use"] / totals["first_separation"])
    return output


def summarize_matched_uses(left, right, inverse, weight, compared, changes):
    a = {issue(row["older"]): row for row in left}
    b = {issue(inverse[row["older"]]): row for row in right}
    for old_issue in sorted(a.keys() | b.keys()):
        case = [a.get(old_issue), b.get(old_issue)]
        available = tuple(row is not None for row in case)
        separating = tuple(bool(row and row["separates"]) for row in case)
        strict = tuple(bool(row and row.get("f_status") == "comparison_keeps") for row in case)
        if all(available):
            assert case[0]["payers"] == case[1]["payers"]
        count = next(row["payers"] for row in case if row)
        pattern = ("".join(str(int(b)) for b in flags) for flags in (available, separating, strict))
        group = compared["/".join(pattern)]
        group["path_classes"] += 1
        for side, row in zip(("left", "right"), case, strict=True):
            group[side + "_path_mass"] += weight * (row["weight"] if row else 0)
        if separating[0] != separating[1] or strict[0] != strict[1]:
            changes.append({"aligned_older_issue": old_issue, "named_second_pairs_per_first": count,
                            "left": case[0], "right": case[1]})


def named_transfer(starts, guard_data):
    result = []
    for first in ((60, 64), (35, 41)):
        row = []
        for start, guard, watched in zip(starts, guard_data, ((6, 25), (6, 19)), strict=True):
            second, reserve_pair = (82, 93), (27, 82)
            old_six, = (tuple(group) for group in guard["tied_mixed_groups"] if len(group) == 6)
            old_participating_pair = (min(old_six), 82)
            mid, first_row, first_move = start.next(first)
            assert mid.state.can_meet(*watched)
            end, second_row, second_move = mid.next(second)
            replaced, reserve_row, reserve_move = mid.next(reserve_pair)
            older_end, older_row, older_move = mid.next(old_participating_pair)
            row.append({
                "first_pair": first, "second_pair": second, "reserve_pair": reserve_pair,
                "watched_meeting": watched,
                "first_separates": separation(first_move, first_row)[0],
                "second_separates": separation(second_move, second_row)[0],
                "reserve_separates": separation(reserve_move, reserve_row)[0],
                "watch_after_second": end.state.can_meet(*watched),
                "watch_after_reserve": replaced.state.can_meet(*watched),
                "old_participating_pair": old_participating_pair,
                "old_participating_pair_separates": separation(older_move, older_row)[0],
                "watch_after_old_participant": older_end.state.can_meet(*watched),
                "new_six_old_participating_six_exchange": swap_with_reserve(mid, X, old_six),
                "first_draw_weight": named_draw_weight(start, first),
                "second_draw_weight": named_draw_weight(mid, second),
                "path_weight": named_draw_weight(start, first) * named_draw_weight(mid, second),
                "new_six_condition": describe_first(start, mid, first, guard)["new_six_condition"],
                "immediate_output_reserve_exchange": swap_with_reserve(end, Y),
            })
        result.append(row)
    assert [[r["watch_after_second"] for r in row] for row in result] == [[False, True], [True, False]]
    assert all(not r["reserve_separates"] and r["watch_after_reserve"] for row in result for r in row)
    assert all(r["old_participating_pair_separates"] and not r["watch_after_old_participant"] for row in result for r in row)
    assert all(row[i]["new_six_old_participating_six_exchange"] == "whole_relation_exchange"
               for i, row in enumerate(result))
    return result


def run(pilot=None, last=False):
    starts, mapping, guard_data = load_starts()
    inverse = {b: a for a, b in mapping.items()}
    totals = [Counter(), Counter()]
    categories = [defaultdict(Counter), defaultdict(Counter)]
    compared = defaultdict(Counter)
    first_partition = Counter()
    strict_y = [defaultdict(Counter), defaultdict(Counter)]
    ordinary_y = [defaultdict(Counter), defaultdict(Counter)]
    checked_counts = [Counter(), Counter()]
    unresolved_y_examples = []
    first_rows = []

    first_classes = list(payer_classes(starts[0].state, last))
    if pilot is not None:
        priority = ((25, 60), (25, 35), (35, 64), (60, 64), (35, 36))
        first_classes.sort(key=lambda row: priority.index(row[0]) if row[0] in priority else len(priority))
    for pair, count, size in first_classes[:pilot]:
        pairs = [pair, tuple(sorted(mapping[n] for n in pair))]
        weight = named_draw_weight(starts[0], pair) * count
        assert weight == named_draw_weight(starts[1], pairs[1]) * count
        service = []
        losses = []
        records = []

        for side, (start, payers, guard) in enumerate(zip(starts, pairs, guard_data, strict=True)):
            child, row, move = start.next(payers)
            loss = separation(move, row)[0]
            losses.append(loss)
            meta = describe_first(start, child, payers, guard)
            rate, rows, second_counts = following(child, last)
            checked_counts[side]["first_named_pairs"] += count
            checked_counts[side]["second_draw_classes"] += second_counts["checked_classes"]
            checked_counts[side]["named_two_draw_paths"] += count * second_counts["legal_named_pairs"]
            for key in ("first_kind", "new_six_form", "new_six_condition", "new_six_reserve_exchange"):
                weighted_record(categories[side][key + "/" + meta[key]], rate, weight, loss)
            weighted_record(totals[side], rate, weight, loss)
            for use in rows:
                if use.get("ordinary_comparison") is not None:
                    kind = use["new_y_ordinary_exchange"]
                    ordinary_y[side][kind]["path_classes"] += 1
                    ordinary_y[side][kind]["path_mass"] += weight * use["weight"]
                if use.get("f_status") != "comparison_keeps":
                    continue
                kind = use["new_y_reserve_exchange"]
                strict_y[side][kind]["path_classes"] += 1
                strict_y[side][kind]["path_mass"] += weight * use["weight"]
                if kind != "whole_relation_exchange":
                    unresolved_y_examples.append({"side": side, "first": payers, "second": use["pair"],
                                                  "example_kind": use["new_y_form"]})
            service.append(rows)
            records.append({"first_pair": payers, "separates": loss, **meta, "next_draw": rate})

        changed = []
        summarize_matched_uses(*service, inverse, weight, compared, changed)
        first_partition[size, *losses] += count
        first_rows.append({"first_named_pairs": count, "first_class_weight": weight, "sides": records,
                           "changed_service_pairs": changed})

    if pilot is None:
        assert [s["first_mass"] for s in totals] == [1, 1]
        assert [s["first_separation"] for s in totals] == [Fraction(583, 976), Fraction(607, 976)]
    for side in range(2):
        assert sum(v["path_mass"] for v in strict_y[side].values()) == totals[side]["strict_use"]
        assert sum(v["path_mass"] for v in ordinary_y[side].values()) == totals[side]["ordinary_comparison_no_loss"]
    return {
        "complete": pilot is None,
        "first_classes": len(first_rows),
        "checked_counts": checked_counts,
        "overall": [normalized(row) for row in totals],
        "first_categories": [{name: normalized(row) for name, row in cats.items()} for cats in categories],
        "first_matched_loss_counts": {f"{s}/{int(a)}/{int(b)}": n for (s, a, b), n in sorted(first_partition.items())},
        "matched_second_by_availability_separation_strict": compared,
        "strict_second_output_exchange": strict_y,
        "ordinary_substitute_second_output_exchange": ordinary_y,
        "strict_output_cases_without_exchange_proof": unresolved_y_examples,
        "named_transfer_and_first_rival": named_transfer(starts, guard_data),
        "first_rows": first_rows,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-first", type=int)
    parser.add_argument("--last-representatives", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(run(args.pilot_first, args.last_representatives), indent=2, default=str) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        with args.output.open("x") as output:
            output.write(result)


if __name__ == "__main__":
    main()
