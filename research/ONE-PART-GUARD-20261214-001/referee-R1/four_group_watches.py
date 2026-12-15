"""Read one physical witness for every direct loss in the 100 four-six draws."""
import argparse
import json
import random
from collections import defaultdict
from itertools import combinations
from time import monotonic

from count_audit import HERE, State, sections


def read_events(limit):
    rng = random.Random(11)
    rows, pay, entering = sections.opening()
    left, right, second, third = sections.prepare(pay, entering, "prepare", True)
    base = State.seed()
    for row in rows:
        base.step(*row.pair, row.output)
    x, y = second[0], third[0]
    receipt = sections.CHECK.R.step("X", (x, y), 9 + 6 * len(rows))
    first = base.copy()
    first.step(x, y, receipt.output)
    p0 = set(sorted(base.part_of(x).names))
    assert p0 == set().union(left, right, second, third)
    events = []
    for draw in range(1, 101):
        with_x, without_x = first.copy(), base.copy()
        family = (p0 - {x, y}) | set(receipt.output)
        other = []
        active = True
        for birth in range(1, 41):
            a = rng.choice([v for v in family if v in with_x._owners])
            part = sorted(with_x.part_of(a).names)
            b = a
            while b == a:
                b = rng.choice(part)
            row = sections.CHECK.R.step("family", (a, b), receipt.output[0] + 6 * birth)
            factual = with_x.step(a, b, row.output)
            family |= set(row.output)
            if a in receipt.output or b in receipt.output:
                active = False
            if not active:
                continue
            without_x.step(a, b, row.output)
            other.append(row)
            if len(factual.parts) == 1:
                continue
            groups = defaultdict(list)
            for m in set(part) - {a, b}:
                groups[with_x.part_of(m)].append(m)
            if len(groups) < 2:
                continue
            alternatives = [(p, q) for one, two in combinations(groups.values(), 2)
                            for p in one for q in two if without_x.can_meet(p, q)]
            if not alternatives:
                continue
            retained = [(one[0], two[0]) for one, two in combinations(groups.values(), 2)]
            witness = next((pair for pair in retained if pair in alternatives), min(alternatives))
            review = {}
            for label, source in (("actual", [*rows, receipt]), ("omitted", rows)):
                before = sections.CHECK.MissingQuery(source + other[:-1])
                after = sections.CHECK.MissingQuery(source + other)
                review[label] = [before.offered(witness), after.offered(witness)]
                assert before.offered(row.pair)
                if label == "omitted":
                    shortcut = [after.offered(pair) if set(pair) <= after.live else None
                                for pair in retained]
                    assert any(shortcut) == (witness in retained)
            assert review == {"actual": [True, False], "omitted": [True, True]}
            events.append({"trial": draw, "family_birth": birth, "paid": row.pair,
                           "watch": witness, "literal": review, "representatives": retained,
                           "representatives_meet_after_omission": shortcut})
            if len(events) == limit:
                return events
    return events


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    opts = parser.parse_args()
    start = monotonic()
    events = read_events(1 if opts.pilot else 0)
    print(len(events), "literal witnesses in", round(monotonic() - start, 3), "seconds")
    if not opts.pilot:
        assert len(events) == 17
        assert sum(not any(e["representatives_meet_after_omission"]) for e in events) == 9
        (HERE / "four_group_watches.json").write_text(json.dumps(events, indent=1) + "\n")
