"""Independent incidence reconstruction at each complete physical prefix."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
PREVIOUS = RESEARCH / "RENEWED-USE-20261214-001"
sys.path.insert(0, str(PREVIOUS / "review"))
from physical import classes, closed_arms, origin, physical_parts, row


@lru_cache(2048)
def parts(tape):
    return tuple(physical_parts(tape))


def where(tape, name):
    return next((part for part in parts(tape) if name in part), None)


def offered(tape, pair):
    part = where(tape, pair[0])
    if part is None or where(tape, pair[1]) is None:
        return "spent"
    return "yes" if pair[1] in part else "refused"


def pay(tape, pair):
    assert offered(tape, pair) == "yes"
    return tape + (row(len(tape), tuple(sorted(pair))),)


def loss(before, after, payer):
    old = where(before, payer)
    return sum(bool(old & part) for part in parts(after)) >= 2


def groups(tape, markers):
    for part in parts(tape):
        bins = defaultdict(list)
        for x in sorted(part):
            bins[(origin(x), x if x in markers else 0)].append(x)
        for a, b in combinations_with_replacement(bins.values(), 2):
            if a is b:
                if len(a) > 1:
                    yield (a[0], a[1]), comb(len(a), 2), len(part)
            else:
                yield (a[0], b[0]), len(a) * len(b), len(part)


def outcome(tape, insertion, final, watch, reserve, changed):
    can_insert = offered(tape, insertion)
    if can_insert != "yes":
        return "insertion_" + can_insert
    mid = pay(tape, insertion)
    can_final = offered(mid, final)
    if can_final != "yes":
        return "final_" + can_final
    watch_now = offered(mid, watch)
    if watch_now != "yes":
        return "watch_was_" + watch_now
    end = pay(mid, final)
    watch_then = offered(end, watch)
    if changed:
        return "restored" if watch_then == "yes" else "watch_lost_again"
    if watch_then != "refused":
        return "watch_survives"
    q, = set(final).difference(range(87, 93))
    rival = (min(reserve), q)
    if offered(mid, rival) != "yes":
        return "older_rival_refused"
    if loss(mid, pay(mid, rival), q):
        return "older_rival_separates"
    return "new_loss"


def str_counter(d):
    return {k: str(v) for k, v in sorted(d.items())}


def inspect(bits, record, ins_limit=None):
    start, reserve = closed_arms(bits)
    first, second, final = [tuple(item["pair"]) for item in record["draws"]]
    watch = tuple(record["bypass"]["watch"])
    z, = set(second).difference(range(81, 87))
    other_second = (min(reserve), z)
    one = pay(start, first)
    two = pay(one, second)
    changed = pay(one, other_second)
    assert loss(one, two, second[0]) and not loss(one, changed, other_second[0])
    mid = where(start, first[0])
    issuer = origin(first[0])
    assert issuer == origin(first[1])
    four = frozenset(x for x in mid if origin(x) == issuer)
    t_pair = four.difference(first)
    assert t_pair in parts(two)
    first_issuer = 5 if issuer in (5, 6) else 9
    others = sorted((g for g in classes(mid)
                     if origin(g[0]) in range(first_issuer, first_issuer + 4)
                     and origin(g[0]) != issuer), key=len)
    assert list(map(len, others)) == [4, 5, 6]
    alternatives = {}
    for d in others:
        alt1 = pay(start, (first[0], d[0]))
        alt2 = pay(alt1, second)
        assert len(parts(alt1)) == 1 and not loss(alt1, alt2, second[0])
        altered = pay(alt1, other_second)
        alternatives[len(d)] = (d, alt2, altered)
    marks = set(final + watch).union([min(reserve), *(d[0] for d in others)])
    n3 = record["number_of_paths"]
    assert n3 == (record["draws"][0]["multiplicity"] * record["draws"][1]["multiplicity"]
                  * record["draws"][2]["multiplicity"])
    prefix = Fraction(n3, comb(56, 2) * comb(60, 2))
    mass, control_mass, shapes = Counter(), Counter(), Counter()
    total_i = Fraction()
    true_risks, true_insertions = [], 0
    cases = list(groups(two, marks))
    for index, (ins, multi, serving) in enumerate(cases):
        if ins_limit is not None and index >= ins_limit:
            break
        wt = Fraction(2 * multi, 64 * (serving - 1))
        total_i += wt
        three = pay(two, ins)
        if offered(three, final) != "yes":
            continue
        size = len(where(three, final[0]))
        path_mass = prefix * wt * Fraction(2, 68 * (size - 1))
        mass["matching_four_named_payers"] += path_mass
        if reserve.intersection(ins):
            mass["spent_reserve"] += path_mass
            continue
        actual = outcome(two, ins, final, watch, reserve, False)
        mass["actual_" + actual] += path_mass
        if actual != "new_loss":
            continue
        check = outcome(changed, ins, final, watch, reserve, True)
        mass["changed_second_" + check] += path_mass
        if check != "restored":
            continue
        mass["success"] += path_mass
        true_insertions += multi
        if frozenset(ins) == t_pair:
            mass["success_after_T"] += path_mass
        shapes[(serving, size)] += path_mass
        succeeds = []
        for length, (d, alt2, altered) in alternatives.items():
            if outcome(alt2, ins, final, watch, reserve, False) == "new_loss" and outcome(
                    altered, ins, final, watch, reserve, True) == "restored":
                succeeds.append(length)
        assert any(not set(ins).intersection(d) and len(d) in succeeds for d in others)
        control_mass[tuple(succeeds)] += path_mass
        choice = next(v for v in succeeds if not set(ins).intersection(alternatives[v][0]))
        alt2 = alternatives[choice][1]
        alt3 = pay(alt2, ins)
        alt_serving = len(where(alt2, ins[0]))
        alt_last = len(where(alt3, final[0]))
        ratio = Fraction((serving - 1) * (size - 1), (alt_serving - 1) * (alt_last - 1))
        true_risks.append(ratio)
    if ins_limit is None:
        assert total_i == 1
    return {"payers": [first, second, final], "watch": watch, "n3": n3,
            "first_payer_kept_in_alternatives": first[0], "alternative_partners": [g[0] for g in others],
            "insertion_classes": len(cases), "successful_named_insertions_per_stem": true_insertions,
            "mass": str_counter(mass),
            "working_first_alternatives_by_target_group_size": {str(k): str(v) for k, v in sorted(control_mass.items())},
            "successful_served_sizes": {str(k): str(v) for k, v in sorted(shapes.items())},
            "shortcut_to_actual_named_tape_weight_range": [str(min(true_risks)), str(max(true_risks))] if true_risks else []}


def main(limit, horizons):
    bank = json.loads((PREVIOUS / "census/results.json").read_text())["rows"]
    report = {}
    for setting in bank:
        word = setting["settings"]
        stems = []
        for rec in setting["paths"][:limit]:
            stems.append(inspect(word, rec, horizons))
        acc = Counter()
        for entry in stems:
            acc.update({k: Fraction(v) for k, v in entry["mass"].items()})
        for key in ("success", "success_after_T"):
            acc.setdefault(key, Fraction())
        report[word] = {"total_mass": str_counter(acc), "stems": stems}
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--stems", type=int)
    p.add_argument("--insertions", type=int)
    args = p.parse_args()
    print(json.dumps(main(args.stems, args.insertions), indent=2))
