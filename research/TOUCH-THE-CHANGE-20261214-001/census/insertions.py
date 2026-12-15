"""Exact one-draw insertions into the 36 recorded successful histories."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
EARLIER = HERE.parents[1] / "RENEWED-USE-20261214-001/census"
sys.path.insert(0, str(EARLIER))
from count import can_meet, draw_classes, entrance, issue, loss_count, pay


F = frozenset(range(27, 33))
W, Y, NEW_I, NEW_LAST = (issue(number) for number in range(13, 17))


@dataclass(frozen=True)
class Reference:
    index: int
    first: tuple
    second: tuple
    last: tuple
    watch: tuple
    second_rival: tuple
    last_rival: tuple
    group: str
    first_count: int
    second_count: int
    last_count: int
    stem_weight: Fraction

    @classmethod
    def read(cls, index, row):
        first, second, last = row["draws"]
        new = cls(index, tuple(first["pair"]), tuple(second["pair"]), tuple(last["pair"]),
                  tuple(row["bypass"]["watch"]), tuple(row["second_rival"]), tuple(row["third_rival"]),
                  first["roles"][0], first["multiplicity"], second["multiplicity"], last["multiplicity"],
                  Fraction(first["weight"]) * Fraction(second["weight"]))
        assert new.orbit_size == row["number_of_paths"]
        assert new.stem_weight * Fraction(last["weight"]) == Fraction(row["class_weight"])
        assert set(new.last).isdisjoint(new.watch)
        assert set(new.second) - set(W) == set(new.second_rival) - {27}
        assert set(new.last) - set(Y) == set(new.last_rival) - {27}
        return new

    @property
    def orbit_size(self):
        return self.first_count * self.second_count * self.last_count

    @property
    def named_stem_weight(self):
        return self.stem_weight / (self.first_count * self.second_count)


def pair_state(world, pair):
    if not set(pair) <= world.where.keys():
        return "missing"
    return "offered" if can_meet(world, pair) else "refused"


def named_weight(world, pair):
    assert can_meet(world, pair)
    size = len(world.parts[world.where[pair[0]]].names)
    return Fraction(2, len(world.where) * (size - 1))


def after_pay(world, pair, fresh):
    new, kept = pay(world, pair, fresh)
    return new, loss_count(kept)


def mark_groups(groups, watched):
    return ({label: tuple(n for n in names if n not in watched) for label, names in groups.items()}
            | {f"fixed {n}": (n,) for n in sorted(watched)})


def actual_test(after_i, rival, last, watch):
    if not F <= after_i.where.keys():
        return "reserve_spent", {}
    before = pair_state(after_i, watch)
    if before != "offered":
        return ("watch_spent" if before == "missing" else "watch_already_refused"), {}
    after_last, last_losses = after_pay(after_i, last, NEW_LAST)
    if can_meet(after_last, watch):
        return "watch_still_offered", {"last_losses": last_losses}
    older = pair_state(after_i, rival)
    if older != "offered":
        return "older_" + older, {"last_losses": last_losses}
    _, older_losses = after_pay(after_i, rival, NEW_LAST)
    return ("older_separates" if older_losses else "qualifies"), {"last_losses": last_losses,
                                                                "older_losses": older_losses}


def changed_test(after_second, intervening, last, watch):
    before_i = pair_state(after_second, watch)
    status = pair_state(after_second, intervening)
    detail = {"watch_after_second": before_i}
    if status != "offered":
        return detail | {"answer": "intervening_" + status}
    after_i, i_losses = after_pay(after_second, intervening, NEW_I)
    before_last = pair_state(after_i, watch)
    detail |= {"watch_before_last": before_last, "intervening_losses": i_losses}
    status = pair_state(after_i, last)
    if status != "offered":
        return detail | {"answer": "last_" + status}
    after_last, last_losses = after_pay(after_i, last, NEW_LAST)
    answer = pair_state(after_last, watch)
    if before_last == "missing":
        result = "watch_missing"
    elif before_last == "refused":
        result = "watch_lost_on_I" if before_i == "offered" else "watch_already_refused_after_second"
    else:
        result = "watch_kept" if answer == "offered" else "watch_lost_on_last"
    return detail | {"answer": result, "watch_after_last": answer, "last_losses": last_losses}


def shortcut_search(initial, ref, groups):
    source = set(groups[ref.group])
    arm = ref.group.rsplit(" ", 1)[0]
    others = [(label, names) for label, names in groups.items()
              if label != ref.group and label.rsplit(" ", 1)[0] == arm and len(names) >= 4]
    assert len(others) == 3

    @lru_cache(maxsize=192)
    def entrance_after(pair):
        before_second, _ = after_pay(initial, pair, W)
        if len(before_second.parts) != 1:
            return "first_divides", None, None
        if not can_meet(before_second, ref.second):
            return "second_unavailable", None, None
        after_second, second_losses = after_pay(before_second, ref.second, Y)
        if second_losses:
            return "second_separates", None, None
        return "at_second", before_second, after_second

    def run(intervening):
        protected = F.union(ref.second, ref.last, ref.watch, intervening)
        available = sorted(initial.where.keys() - protected)
        permitted = set(available)
        groups_by_priority = sorted(others, key=lambda g: (len(g[1]) != 4, bool(set(g[1]) & set(intervening))))
        planned = [tuple(sorted((a, b))) for _, names in groups_by_priority
                   for a, b in product(ref.first, names) if a in permitted and b in permitted]
        possible = list(dict.fromkeys((*planned, *combinations(available, 2))))
        trials = Counter()
        for pair in possible:
            if set(pair) == set(ref.first):
                continue
            status, before_second, after_second = entrance_after(pair)
            if status != "at_second":
                trials[status] += 1
                continue
            status = pair_state(after_second, intervening)
            if status != "offered":
                trials["intervening_" + status] += 1
                continue
            after_i, i_losses = after_pay(after_second, intervening, NEW_I)
            status = pair_state(after_i, ref.last)
            if status != "offered":
                trials["last_" + status] += 1
                continue
            status, details = actual_test(after_i, ref.last_rival, ref.last, ref.watch)
            if status != "qualifies":
                trials[status] += 1
                continue
            trials["qualifies"] += 1
            if can_meet(before_second, ref.second_rival):
                replaced, older_losses = after_pay(before_second, ref.second_rival, Y)
                replacement = changed_test(replaced, intervening, ref.last, ref.watch)
                replacement["second_losses"] = older_losses
            else:
                replacement = {"answer": "older_second_" + pair_state(before_second, ref.second_rival)}
            weight = (named_weight(initial, pair) * named_weight(before_second, ref.second)
                      * named_weight(after_second, intervening) * named_weight(after_i, ref.last))
            group, group_names = next(((label, names) for label, names in groups_by_priority
                                       if set(pair) & source and set(pair) & set(names)), (None, ()))
            return {"first": pair, "first_other_group": group, "first_other_group_size": len(group_names),
                    "first_other_group_names": group_names, "trials": dict(trials),
                    "named_weight": weight, "serving_counts_on_I_and_last":
                        (len(after_second.parts[after_second.where[intervening[0]]].names),
                         len(after_i.parts[after_i.where[ref.last[0]]].names)),
                    "changed_second": replacement, "intervening_losses": i_losses, **details}
        return {"first": None, "trials": dict(trials), "admissible_first_pairs_examined": sum(trials.values())}

    return run


def reference_check(initial, groups, ref, concrete=False):
    first, first_losses = after_pay(initial, ref.first, W)
    actual, second_losses = after_pay(first, ref.second, Y)
    bypass, older_second_losses = after_pay(first, ref.second_rival, Y)
    source = set(groups[ref.group])
    detached = source - set(ref.first)
    assert len(first.parts) == 1 and first_losses == 0 and second_losses == 112 and not older_second_losses
    assert sorted(len(p.names) for p in actual.parts.values()) == [2, 62]
    assert can_meet(actual, ref.watch) and can_meet(bypass, ref.watch)
    fixed = set(ref.first + ref.second + ref.last + ref.watch + (27,))
    roles = {**groups, "W": W, "Y": Y}
    if concrete:
        roles = {str(n): (n,) for n in actual.where}
    draws = draw_classes(actual, mark_groups(roles, fixed))
    get_shortcut = shortcut_search(initial, ref, groups)
    class_factor = ref.stem_weight * ref.last_count
    prefix_status = Counter()
    masses = Counter()
    actual_failures = Counter()
    changed = Counter()
    changed_after_actual_passes = Counter()
    alternative_changed = Counter()
    touched = Counter()
    passes = []
    examples = {}
    for draw in draws:
        intervening = draw.pair
        after_i, i_losses = after_pay(actual, intervening, NEW_I)
        status = pair_state(after_i, ref.last)
        prefix_status[status] += draw.weight
        if status != "offered":
            examples.setdefault("actual_last_" + status, {"I": intervening, "I_class_count": draw.multiplicity})
            continue
        last_weight = named_weight(after_i, ref.last)
        mass = class_factor * draw.weight * last_weight
        masses["specified_last_actual_legal"] += mass
        status, details = actual_test(after_i, ref.last_rival, ref.last, ref.watch)
        actual_failures[status] += mass
        replacement = changed_test(bypass, intervening, ref.last, ref.watch)
        changed[replacement["answer"]] += mass
        if status != "qualifies":
            examples.setdefault(status, {"I": intervening, "I_class_count": draw.multiplicity,
                                         "class_mass": mass, "changed_second": replacement})
            continue
        masses["actual_watched_use"] += mass
        changed_after_actual_passes[replacement["answer"]] += mass
        if replacement["answer"] != "watch_kept":
            examples.setdefault("actual_passes_changed_" + replacement["answer"],
                                {"I": intervening, "I_class_count": draw.multiplicity, "class_mass": mass,
                                 "changed_second": replacement, **details})
            continue
        masses["linked_use"] += mass
        shortcut = get_shortcut(intervening)
        if shortcut["first"]:
            masses["linked_use_has_shortcut"] += mass
            alternative_changed[shortcut["changed_second"]["answer"]] += mass
            if shortcut["changed_second"]["answer"] == "watch_kept":
                masses["shortcut_also_linked"] += mass
        else:
            masses["linked_use_no_shortcut"] += mass
        paid = set(intervening)
        kind = "detached_pair" if paid == detached else "touches_Y" if paid & set(Y) else "other"
        touched[kind] += mass
        passes.append({"I": intervening, "I_class_count": draw.multiplicity, "full_class_count":
                           ref.orbit_size * draw.multiplicity, "class_mass": mass,
                       "I_and_last_serving_counts": (draw.serving_names, len(after_i.parts[after_i.where[ref.last[0]]].names)),
                       "named_weight": ref.named_stem_weight * (draw.weight / draw.multiplicity) * last_weight,
                       "I_kind": kind, "intervening_losses": i_losses, "changed_second": replacement,
                       "shortcut": shortcut, **details})
    assert sum(prefix_status.values()) == 1
    assert sum(actual_failures.values()) == sum(changed.values()) == masses["specified_last_actual_legal"]
    assert sum(changed_after_actual_passes.values()) == masses["actual_watched_use"]
    assert sum(touched.values()) == sum(row["class_mass"] for row in passes) == masses["linked_use"]
    assert sum(alternative_changed.values()) == masses["linked_use_has_shortcut"]
    return {"reference": ref.index, "first": ref.first, "second": ref.second, "last": ref.last,
            "second_rival": ref.second_rival, "last_rival": ref.last_rival, "watch": ref.watch,
            "number_of_base_histories": ref.orbit_size, "class_counts_before_I":
                (ref.first_count, ref.second_count, ref.last_count), "stem_weight": ref.stem_weight,
            "I_classes": len(draws), "I_prefix_mass_conditional_on_marking": dict(prefix_status),
            "mass": dict(masses), "actual_final_status": dict(actual_failures),
            "changed_second_status_on_recorded_legal": dict(changed),
            "changed_second_status_when_actual_passes": dict(changed_after_actual_passes),
            "shortcut_changed_second_status": dict(alternative_changed), "linked_mass_by_I_kind": dict(touched),
            "linked_I_classes": len(passes),
            **({} if concrete else {"linked_classes": passes, "failure_examples": examples})}


def setting_census(row, limit, concrete):
    setting = row["settings"]
    _, initial, groups, reserve = entrance(setting)
    assert set(reserve) == F
    refs = [Reference.read(i, path) for i, path in enumerate(row["paths"], 1)]
    if limit:
        refs = refs[:limit]
    stem_weights = {}
    last_classes = set()
    for ref in refs:
        stem = (ref.first, ref.second)
        assert stem_weights.setdefault(stem, ref.stem_weight) == ref.stem_weight
        last_role, = [role for role, names in groups.items() if (set(names) & set(ref.last))]
        assert len(set(ref.last) & set(Y)) == 1 and ref.last_count == len(Y) * len(groups[last_role])
        assert (stem, last_role) not in last_classes, "duplicate final class"
        last_classes.add((stem, last_role))
    results = [reference_check(initial, groups, ref, concrete) for ref in refs]
    combined = {}
    for key in ("mass", "actual_final_status", "changed_second_status_on_recorded_legal",
                "changed_second_status_when_actual_passes", "shortcut_changed_second_status", "linked_mass_by_I_kind"):
        aggregate = Counter()
        for result in results:
            aggregate.update(result[key])
        combined[key] = dict(aggregate)
    mass = combined["mass"]
    for key in ("specified_last_actual_legal", "actual_watched_use", "linked_use", "linked_use_has_shortcut",
                "shortcut_also_linked", "linked_use_no_shortcut"):
        mass.setdefault(key, Fraction(0))
    bank_mass = sum(stem_weights.values(), Fraction(0))
    assert bank_mass >= mass["specified_last_actual_legal"]
    if not limit:
        mass["outside_bank_first_two"] = 1 - bank_mass
        mass["bank_stem_with_unrecorded_last"] = bank_mass - mass["specified_last_actual_legal"]
        assert (mass["outside_bank_first_two"] + mass["bank_stem_with_unrecorded_last"]
                + sum(combined["actual_final_status"].values())) == 1
    return {"settings": setting, "nominal_stems": len(stem_weights), "stem_mass": bank_mass,
            "I_classes": sum(row["I_classes"] for row in results),
            "linked_I_classes": sum(row["linked_I_classes"] for row in results),
            **combined, "references": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bits", nargs="+", default=("00", "01", "10", "11"))
    parser.add_argument("--pilot", type=int, default=0, help="Limit marked reference histories per setting")
    parser.add_argument("--concrete", action="store_true", help="Enumerate each physical intervening pair")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rows = json.loads((EARLIER / "results.json").read_text())["rows"]
    results = []
    for row in rows:
        if row["settings"] not in args.bits:
            continue
        start = perf_counter()
        result = setting_census(row, args.pilot, args.concrete)
        results.append(result)
        print(row["settings"], result["I_classes"], result["linked_I_classes"], result["mass"]["linked_use"],
              result["mass"]["linked_use_no_shortcut"], f"{perf_counter() - start:.3f} s",
              file=sys.stderr, flush=True)
    if args.output:
        args.output.write_text(json.dumps({"pilot": args.pilot, "concrete": args.concrete, "rows": results},
                                          indent=2, default=str) + "\n")
