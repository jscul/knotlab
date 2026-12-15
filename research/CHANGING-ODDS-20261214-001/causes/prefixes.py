"""Exact prospective probabilities at matched cuts of the four joined histories."""

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/code"))
from law3 import birth, meets, origin, seed_part, six


LABELS = ("AA", "AB", "BA", "BB")
TAPES = RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1/joined_short.json"


def matching(label):
    return {a: b for way, left, right in zip(label, (12, 18), (21, 33))
            if way == "B" for a, b in ((left, right), (right, left))}


def step(parts, pair, fresh):
    old = next(p for p in parts if pair[0] in p.varof)
    assert pair[1] in old.varof and meets(old, *pair), pair
    children = tuple(birth(old, *pair, fresh))
    return tuple(p for p in parts if p is not old) + children, children


def states_after(n):
    tapes = json.loads(TAPES.read_text())["ways"]
    panel = {}
    for label in LABELS:
        parts = (seed_part(),)
        for i, pair in enumerate(tapes[label]["tape"][:n], 1):
            parts, _ = step(parts, pair, six(i))
        panel[label] = parts
    return panel


def menu(parts, rename):
    return sorted(tuple(sorted(rename.get(x, x) for x in p.names)) for p in parts)


def classify(children, fresh, mark=()):
    """Loss of any two old survivors, and of a marked and an unmarked survivor."""
    old = [set(p.names).difference(fresh) for p in children]
    loss = sum(bool(names) for names in old) >= 2
    split_mark = any(first & mark and second - mark
                     for i, first in enumerate(old) for j, second in enumerate(old)
                     if i != j) if mark else False
    assert not split_mark or loss
    return int(loss), int(split_mark)


def pairs(groups):
    for a, b in combinations_with_replacement(groups, 2):
        if a is b:
            if len(a) >= 2:
                yield (a[0], a[1]), comb(len(a), 2)
        else:
            yield (a[0], b[0]), len(a) * len(b)


def available(parts):
    return sum(len(p.names) for p in parts if len(p.names) > 1)


def single_rows(parts):
    n = available(parts)
    for p in parts:
        by_origin = defaultdict(list)
        for x in sorted(p.names):
            by_origin[origin(x)].append(x)
        for pair, multiplicity in pairs(list(by_origin.values())):
            mass = Fraction(2 * multiplicity, n * (len(p.names) - 1))
            yield p, pair, multiplicity, mass


def second(parts, n, mark):
    sums = [Fraction(), Fraction(), Fraction()]
    total = Fraction()
    new = six(n + 2)
    for part, pair, _, mass in single_rows(parts):
        assert meets(part, *pair), pair
        old, fresh = classify(birth(part, *pair, new), new, mark)
        sums[0] += mass * old
        sums[1] += mass * fresh
        sums[2] += mass * old * (len(mark.intersection(pair)) == 1)
        total += mass
    assert total == 1
    return sums


def census(n, panel, include_next=False):
    result = {}
    for key, parts in panel.items():
        mass_old, total = Fraction(), Fraction()
        pair_count, case_count = 0, 0
        for part, pair, multiplicity, mass in single_rows(parts):
            fresh = six(n + 1)
            assert meets(part, *pair), pair
            old, _ = classify(birth(part, *pair, fresh), fresh)
            mass_old += mass * old
            pair_count += multiplicity
            case_count += 1
            total += mass
        assert total == 1
        result[key] = {"old_loss": str(mass_old), "pairs": pair_count,
                       "pair_classes": case_count, "parts": [len(p) for p in menu(parts, {})]}
    common = all(menu(panel[key], matching(key)) == menu(panel["AA"], {}) for key in LABELS)
    d = delta(Fraction(result[key]["old_loss"]) for key in LABELS)
    out = {"births_so_far": n, "same_complete_named_menu": common,
           "mixed_difference": str(d), "rows": result}
    if include_next:
        assert common
        out.update(two_step(n, panel))
    return out


def delta(values):
    aa, ab, ba, bb = values
    return aa - ab - ba + bb


def two_step(n, panel):
    """Align classes before branching, extending the fixed correspondence to the fresh six."""
    renames = {key: matching(key) for key in LABELS}
    fresh = six(n + 1)
    mark = frozenset(fresh)
    records = []
    sums = {key: defaultdict(Fraction) for key in LABELS}
    for part in menu(panel["AA"], {}):
        classes = defaultdict(list)
        for x in part:
            signature = tuple(origin(renames[key].get(x, x)) for key in LABELS)
            classes[signature].append(x)
        for pair, count in pairs(list(classes.values())):
            mass = Fraction(2 * count, available(panel["AA"]) * (len(part) - 1))
            observations = {}
            for key in LABELS:
                physical_pair = tuple(renames[key].get(x, x) for x in pair)
                new_parts, children = step(panel[key], physical_pair, fresh)
                first, _ = classify(children, fresh)
                q_old, q_new, q_used = second(new_parts, n, mark)
                obs = {"E1": first, "E2": q_old, "fresh_old": q_new,
                       "E2_spends_one_first_receipt": q_used,
                       "E1_E2": first * q_old, "E1_fresh_old": first * q_new}
                for event, val in obs.items():
                    sums[key][event] += mass * val
                sums[key]["total"] += mass
                observations[key] = {k: str(v) for k, v in obs.items()}
            records.append({"pair": pair, "multiplicity": count, "mass": str(mass),
                            "conditional": observations})
    assert all(sums[key]["total"] == 1 for key in LABELS)
    return {"two_draw": {k: {e: str(q) for e, q in sums[k].items()} for k in LABELS},
            "two_draw_mixed": {e: str(delta(sums[k][e] for k in LABELS))
                               for e in sums["AA"]}, "first_draw_classes": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cuts", nargs="+", type=int)
    parser.add_argument("--next", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rows = [census(n, states_after(n), args.next) for n in args.cuts]
    data = json.dumps(rows, indent=2) + "\n"
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
