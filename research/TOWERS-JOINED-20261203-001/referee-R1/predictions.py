"""Independent finite checks of the 27-tower interleaved holding.

All knot variables below are positive, one-based integers. In the upper
construction A, B, C use 1–9, 10–18, 19–27 respectively, and O is 28.
Reported slot and deletion indices start at zero. Run with --pilot first.
"""

import argparse
import json
from itertools import combinations, islice, product
from math import comb
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from pysat.solvers import Solver


def four_words(i):
    a, b = divmod(i, 3)
    return [19 + 3 * ((a + x) % 3) + (b + y) % 3
            for x, y in product(range(2), repeat=2)]


def laws():
    """Two successive choices of one of the six laws in its recorded order."""
    letters = [(i, (i + shift) % 3) for shift in (0, 1) for i in range(3)]
    return [(1 + 3 * i + j, 10 + 3 * i + j, 19 + 3 * u + v)
            for (i, u), (j, v) in product(letters, repeat=2)]


def steps(pairs, first_member):
    knots = []
    for i, (p, q) in enumerate(zip(pairs, pairs[1:] + pairs[:1])):
        member = (i + first_member) % 2
        knots.append((p[member], q[member], 28))
    return knots


def upper_parts(kind, role_mask=0):
    rows = [(1 + i, 10 + i) for i in range(9)]
    parts = {"upper laws": laws(), "upper tower-pair anchors": [(*r, 28) for r in rows]}
    if kind == "written":
        rows = [row[::-1] if role_mask & (1 << i) else row for i, row in enumerate(rows)]
        first = [rows[i] for i in (0, 1, 4, 5, 6)]
        second = [rows[i] for i in (0, 2, 3, 7, 8)]
    else:
        # The shared fresh pair, then one fresh pair after each of the nine
        # tower pairs, then four more on the shorter list.
        covers = [0, *range(9), 2, 3, 7, 8]
        fresh = [(29 + 2 * i, 30 + 2 * i) for i in range(len(covers))]
        first = [fresh[0]]
        for i, row in enumerate(rows):
            ordered = row[::-1] if kind == "interleaved" and i % 2 == 0 else row
            first.extend((ordered, fresh[1 + i]))
        second = [fresh[0], *fresh[10:]]
        parts["upper fresh-pair input knots"] = [
            (*pair, v) for pair, i in zip(fresh, covers) for v in four_words(i)
        ]
        parts["upper fresh-pair anchors"] = [(*pair, 28) for pair in fresh]
    parts["upper long list"] = steps(first, 0)
    parts["upper short list"] = steps(second, 1)
    return parts


def flatten(parts):
    return [knot for batch in parts.values() for knot in batch]


def clauses(knots):
    return [row for t in knots for row in (list(t), [-v for v in t])]


def projected_gate(knots, triple_limit=None):
    names = sorted({v for knot in knots for v in knot})
    listed = {tuple(sorted(knot)) for knot in knots}
    assert len(listed) == len(knots) and all(len(set(t)) == 3 for t in listed)
    wrong_pairs = []
    wrong_triples = []
    start = perf_counter()
    count = 0
    with Solver(bootstrap_with=clauses(knots)) as sat:
        nonempty = sat.solve()
        for a, b in combinations(names, 2):
            for other in (b, -b):
                if not sat.solve(assumptions=[a, other]):
                    wrong_pairs.append([a, other])
        # Every state and its complement obey exactly the same knots.
        for t in islice(combinations(names, 3), triple_limit):
            a, b, c = t
            count += 1
            for y, z in product((1, -1), repeat=2):
                expected = t not in listed or y != 1 or z != 1
                pins = [a, y * b, z * c]
                if sat.solve(assumptions=pins) != expected:
                    wrong_triples.append(pins)
    return {"nonempty": nonempty, "distinctions": len(names), "knots": len(knots),
            "pairs read": comb(len(names), 2), "triples read": count,
            "all triples": comb(len(names), 3),
            "missing pair words": wrong_pairs, "triple word discrepancies": wrong_triples,
            "passed": (None if count < comb(len(names), 3) and not (wrong_pairs or wrong_triples)
                       else nonempty and not (wrong_pairs or wrong_triples)),
            "seconds": round(perf_counter() - start, 4)}


def prebirths(base, additions):
    """Find any future named knot already implied just before it is written.

    On a faithful endpoint, no prefix can have an unlisted missing triple
    word or a tied pair. For a listed knot, all its mixed words survive at
    all prefixes. Its constant word becomes impossible monotonically. Hence
    the earlier immediate predecessor is a sufficient test for each knot.
    """
    redundant = []
    with Solver(bootstrap_with=clauses(base)) as sat:
        for j, knot in enumerate(additions, 1):
            if not sat.solve(assumptions=list(knot)):
                redundant.append(j)
            for cl in clauses([knot]):
                sat.add_clause(cl)
    return {"births examined": len(additions), "already implied before birth": redundant}


def support(parts, known=(), paired=()):
    old = set(known)
    pairs = set(paired)
    record = {}
    for name, batch in parts.items():
        pair_allowed = []
        one_allowed = []
        for i, knot in enumerate(batch, 1):
            kp = set(combinations(sorted(knot), 2))
            if pairs & kp:
                pair_allowed.append(i)
            if old.intersection(knot):
                one_allowed.append(i)
            pairs.update(kp)
            old.update(knot)
        record[name] = {"births": len(batch), "sharing an earlier pair": len(pair_allowed),
                        "sharing at least one earlier distinction": len(one_allowed),
                        "one-based births without earlier pair":
                        [i for i in range(1, len(batch) + 1) if i not in pair_allowed]}
    return record


class Readings:
    """Queries with one explicitly disabled knot, or the indicated subset."""

    def __init__(self, knots):
        largest = max(max(knot) for knot in knots)
        self.selectors = list(range(largest + 1, largest + 1 + len(knots)))
        self.next_id = self.selectors[-1] + 1
        self.cnf = [[-s, *cl] for s, knot in zip(self.selectors, knots)
                    for cl in clauses([knot])]
        self.known = {}

    def majority(self, group):
        g = tuple(group)
        if len(g) == 1:
            return g[0]
        if g not in self.known:
            size, remainder = divmod(len(g), 3)
            assert size and not remainder
            sons = [self.majority(g[start:start + size])
                    for start in range(0, len(g), size)]
            o = self.next_id
            self.next_id += 1
            for a, b in combinations(sons, 2):
                self.cnf.extend(([-a, -b, o], [a, b, -o]))
            self.known[g] = o
        return self.known[g]

    def upper(self, readings):
        return [self.majority(readings[start:start + 9]) for start in (0, 9, 18)]

    def active(self, omit=None):
        selected = self.selectors.copy()
        if omit is not None:
            selected[omit] *= -1
        return selected


def breaks(sat, active, top, output):
    # The simultaneous value exchange gives the opposite witnesses.
    return (sat.solve(assumptions=[*active, *top]),
            sat.solve(assumptions=[*active, output, -top[2]]))


def lower_interface():
    parts = upper_parts("written")
    all_knots = flatten(parts)
    reader = Readings(all_knots)
    ctop = reader.majority(range(19, 28))
    with Solver(bootstrap_with=reader.cnf) as sat:
        off_if_deleted = [i for i in range(len(all_knots))
                          if sat.solve(assumptions=[*reader.active(i), 28, -ctop])]
        before = [sat.solve(assumptions=[*reader.active(), 28, s * ctop])
                  for s in (1, -1)]
    gate = projected_gate(all_knots)
    prefix = prebirths(laws(), all_knots[36:])
    p = {p for t in laws() for p in combinations(sorted(t), 2)}
    return {"output = reading possible": before[0], "output unequal to reading possible": before[1],
            "deletion indices allowing output unequal to reading": off_if_deleted,
            "gate on one lower tower": gate, "lower holding prefixes": prefix,
            "lower holding birth support": support(dict(list(parts.items())[1:]), range(1, 28), p)}


def interfaces(parts, all_deletions=True):
    knots = flatten(parts)
    reader = Readings(knots)
    inputs = list(range(1, 28))
    intact = reader.upper(inputs)
    changed = [reader.upper([(-v if v == i else v) for v in inputs]) for i in inputs]
    result = {}
    with Solver(bootstrap_with=reader.cnf) as sat:
        active = reader.active()
        result["intact violations (all top readings 1, O=1 and C top=0)"] = breaks(
            sat, active, intact, 28)
        flips = [breaks(sat, active, top, 28) for top in changed]
        result["slots whose reading can decide the upper top"] = [
            j for j, (top, _) in enumerate(flips) if top]
        result["slots whose reading can decide O equals upper C top"] = [
            j for j, (_, linked) in enumerate(flips) if linked]
        if all_deletions:
            start = 0
            removed = {}
            for label, batch in parts.items():
                changes = [breaks(sat, reader.active(i), intact, 28)
                           for i in range(start, start + len(batch))]
                removed[label] = {
                    "count": len(batch),
                    "upper top needs": [j for j, (top, _) in enumerate(changes) if top],
                    "O equals upper C top needs": [j for j, (_, linked) in enumerate(changes) if linked]}
                start += len(batch)
            result["upper deletion indices within each part"] = removed
    return result


def full_stage(parts):
    one = flatten(upper_parts("written"))
    per_tower = len(one)
    knots = []
    for slot in range(27):
        knots.extend(tuple(28 * slot + v for v in knot) for knot in one)
    count_lower = len(knots)
    outs = [28 * j for j in range(1, 28)]
    def join(v):
        return outs[v - 1] if v < 28 else outs[-1] + v - 27
    for batch in parts.values():
        knots.extend(tuple(join(v) for v in knot) for knot in batch)
    reader = Readings(knots)
    readings = [reader.majority([28 * slot + v for v in range(19, 28)]) for slot in range(27)]
    return reader, reader.upper(readings), join(28), count_lower, per_tower


def literal_check(parts, pilot):
    reader, top, output, lower_count, width = full_stage(parts)
    with Solver(bootstrap_with=reader.cnf) as sat:
        intact = breaks(sat, reader.active(), top, output)
        words = ["".join(str(x) for x in word) for word in product((0, 1), repeat=3)
                 if sat.solve(assumptions=[*reader.active(), *(
                     v if bit else -v for v, bit in zip(top, word))])]
        through_upper = lower_count + len(parts["upper laws"])
        enable = [s if i < through_upper else -s for i, s in enumerate(reader.selectors)]
        without_holding = breaks(sat, enable, top, output)
        by_part = {}
        def row(indices, sample):
            checked = sample if pilot else list(indices)
            start = perf_counter()
            flags = [breaks(sat, reader.active(i), top, output) for i in checked]
            return {"total": len(indices), "deletions read": len(checked),
                    "upper top needs": sum(u for u, _ in flags),
                    "O equals upper C top needs": sum(c for _, c in flags),
                    "seconds": round(perf_counter() - start, 4)}, flags
        lower_rows = {}
        for name, a, b in (("tower laws", 0, 36), ("lower holding", 36, width)):
            indices = [slot * width + i for slot in range(27) for i in range(a, b)]
            # Include one deletion of each local type in every group of slots.
            sample = [slot * width + i for slot in (0, 12, 25)
                      for i in sorted({a, (a + b) // 2, b - 1})]
            rec, flags = row(indices, sample)
            by_part[name] = rec
            if not pilot:
                lower_rows[name] = [
                    [sum(u for u, _ in flags[i:i+b-a]), sum(c for _, c in flags[i:i+b-a])]
                    for i in range(0, len(flags), b-a)]
        at = lower_count
        for name, batch in parts.items():
            indices = list(range(at, at + len(batch)))
            by_part[name], _ = row(indices, [indices[0], indices[-1]])
            at += len(batch)
    return {"intact violations (all top readings 1, O=1 and C top=0)": intact,
            "intact upper top words": words,
            "without entire upper holding, same two violations": without_holding,
            "per part": by_part,
            "per lower slot (upper top needs, O equals upper C top needs)": lower_rows}


def role_orders(masks):
    histogram = {}
    best = -1
    rows = []
    best_with_all_upper = -1
    best_with_all_upper_masks = []
    for mask in masks:
        parts = upper_parts("written", mask)
        info = interfaces(parts, all_deletions=True)
        pivotal = info["slots whose reading can decide the upper top"]
        upper_need = len(info["upper deletion indices within each part"]["upper laws"]["upper top needs"])
        if upper_need == 36 and len(pivotal) >= best_with_all_upper:
            if len(pivotal) > best_with_all_upper:
                best_with_all_upper = len(pivotal)
                best_with_all_upper_masks.clear()
            best_with_all_upper_masks.append(mask)
        ab = sum(i < 18 for i in pivotal)
        histogram[ab] = histogram.get(ab, 0) + 1
        if ab >= best:
            if ab > best:
                best = ab
                rows.clear()
            rows.append({"mask": mask, "spare A/B slots": [i for i in range(18) if i not in pivotal],
                         "spare C slots": [i for i in range(18, 27) if i not in pivotal],
                         "upper laws needed at upper top": upper_need})
    return {"bit i exchanges A and B on both lists for pair i": True,
            "masks examined": sum(histogram.values()), "pivotal A/B slots, number of orders": histogram,
            "most pivotal slots among orders retaining all 36 upper laws": best_with_all_upper,
            "orders attaining that constrained maximum": best_with_all_upper_masks,
            "maximizing orders": rows}


def pilot_assay(parts):
    upper = flatten(parts)
    gate = projected_gate(upper, 1000)
    prefix = prebirths([], upper)
    literal = literal_check(parts, True)
    start = perf_counter()
    role_orders([0, 481])
    two_seconds = perf_counter() - start
    short = projected_gate(flatten(upper_parts("written", 2)))
    estimates = {k: round(r["seconds"] * r["total"] / r["deletions read"], 4)
                 for k, r in literal["per part"].items()}
    return {"interleaved gate pilot": gate, "upper prebirths": prefix,
            "full-stage deletion pilot": literal, "two role orders seconds": round(two_seconds, 4),
            "one written role order gate seconds": short["seconds"],
            "scaled seconds": {
                "each full 56-distinction gate": round(gate["seconds"] * gate["all triples"] / 1000, 4),
                "full literal deletions by part": estimates,
                "all 512 written role orders, pivots and deletions": round(two_seconds * 256, 4),
                "gates on the maximizing orders, worst case of 512": round(short["seconds"] * 512, 4)}}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pilot", action="store_true")
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    parts = upper_parts("interleaved")
    upper = flatten(parts)
    started = perf_counter()
    pilot = pilot_assay(parts)
    if args.pilot:
        result = pilot
    else:
        gate = projected_gate(upper)
        prefix = prebirths([], upper)
        numeric = literal_check(parts, False)
        lower = lower_interface()
        patterns = {k: interfaces(upper_parts(k), all_deletions=k != "written")
                    for k in ("written", "fresh pairs, fixed roles", "interleaved")}
        fixed = flatten(upper_parts("fresh pairs, fixed roles"))
        patterns["fresh pairs, fixed roles"]["upper gate"] = projected_gate(fixed)
        patterns["fresh pairs, fixed roles"]["upper prefixes"] = prebirths([], fixed)
        role_census = role_orders(range(512))
        role_failures = []
        for row in role_census["maximizing orders"]:
            k = flatten(upper_parts("written", row["mask"]))
            terminal = projected_gate(k)
            checked_prefixes = prebirths([], k)
            if not terminal["passed"] or checked_prefixes["already implied before birth"]:
                role_failures.append({"mask": row["mask"], "terminal gate": terminal,
                                      "prefix checks": checked_prefixes})
        role_census["gate checks of maximizing orders"] = {
            "orders": len(role_census["maximizing orders"]), "pairs per order": comb(28, 2),
            "triples per order": comb(28, 3), "upper prefixes per order": 55, "failures": role_failures}
        data = patterns["interleaved"]
        for role, a, b in (("tower laws", 0, 36), ("lower holding", 36, 55)):
            local = sum(a <= i < b for i in lower["deletion indices allowing output unequal to reading"])
            for column, label in (
                    (0, "slots whose reading can decide the upper top"),
                    (1, "slots whose reading can decide O equals upper C top")):
                expected = [local if j in data[label] else 0 for j in range(27)]
                observed = [r[column] for r in numeric[
                    "per lower slot (upper top needs, O equals upper C top needs)"][role]]
                assert observed == expected, (role, label, observed, expected)
        for label, evidence in data["upper deletion indices within each part"].items():
            observed = numeric["per part"][label]
            for k in ("upper top needs", "O equals upper C top needs"):
                assert observed[k] == len(evidence[k]), (label, k)
        result = {
            "construction": "27 separately held P6-squared towers, P6-squared upper laws, "
                            "interleaved holding of the upper C top",
            "upper holding births by part": {k: len(v) for k, v in list(parts.items())[1:]},
            "source for the lists": "The two lists of the preceding search for a height-three "
                                    "crossing restricted to the nine upper tower pairs.",
            "order": "36 upper laws in two-letter order, nine upper tower-pair anchors, "
                     "four C input knots per fresh pair, one output anchor per fresh pair, "
                     "then the 19-step and five-step lists.",
            "gluing at one output": "Every lower module shares only its output with the upper "
                                    "construction. Any upper state lifts since each output is open. "
                                    "For a mixed triple with two members in a lower module, choose "
                                    "a completion of that pair, fixing its output. Any external "
                                    "distinction is free at that output. For a private member "
                                    "alone in its module, it is free at a fixed output. The same "
                                    "arguments preserve all lower and upper projections.",
            "upper gate": gate, "upper prefixes after lower holdings": prefix,
            "lower tower interface": lower,
            "upper birth support": support(parts, range(1, 28)),
            "literal whole-stage deletion checks": numeric,
            "single-slot substitution checks": patterns,
            "reverse any of the nine pairs on the original two lists": role_census,
            "pilot at the same configuration": pilot,
            "method": "All literal deletions test the full 27-tower system. Independently, "
                      "one lower deletion can only add the two opposite (output, reading) words. "
                      "Test those two possibilities by exchanging just that input to the upper "
                      "majority readings. Complementation reduces each violation to one SAT call."}
    result["seconds"] = round(perf_counter() - started, 4)
    result["peak resident KiB"] = getrusage(RUSAGE_SELF).ru_maxrss
    body = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(body)
    else:
        print(body, end="")


if __name__ == "__main__":
    main()
