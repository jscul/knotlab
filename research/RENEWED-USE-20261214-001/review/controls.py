"""Direct projected conjunction of the physical eight-place relations for the controls."""

from functools import cache
from itertools import product
import json
import sys

from physical import RESEARCH, closed_arms
from rebuild import TAPES

sys.path.insert(0, str(RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1"))
from literal_histories import Diagram, History, SEED


def count(d, root, names):
    names = sorted(names)
    at = {name: i for i, name in enumerate(names)}

    @cache
    def visit(node, i):
        if node <= 1:
            return node << (len(names) - i)
        n, lo, hi = d.nodes[node]
        j = at[n]
        assert j >= i
        return (visit(lo, j + 1) + visit(hi, j + 1)) << (j - i)

    return visit(root, 0)


def parity_word(d, names, s):
    lo, hi = 1, 0
    for n in sorted(names, reverse=True):
        lo, hi = d.node(n, lo, hi), d.node(n, hi, lo)
    return (lo, hi)[s]


def fiber(d, stage, split, p):
    g, v = split
    hidden = set(g) | set(v)
    missing = d.negate(stage.allowed)
    relation = d.exists(d.and_(missing, parity_word(d, hidden, p)), hidden)
    order = tuple(g) + tuple(v)
    filler = next(bits for bits in product((0, 1), repeat=len(order))
                  if sum(bits) % 2 == p and len(set(bits[:len(g)])) == 2
                  and len(set(bits[len(g):])) == 2)
    fixed = 1
    for n, val in zip(order, filler):
        fixed = d.and_(fixed, d.node(n, int(val == 0), int(val == 1)))
    assert relation == d.exists(d.and_(missing, fixed), hidden)
    return relation


def seed(d):
    return History(d.primitive(SEED), frozenset(SEED))


def cases():
    d = Diagram()
    start = seed(d)
    rows, unused = closed_arms("00")
    for r in rows:
        start = start.after(d, tuple(sorted((r.x, r.y))))
    choices = {
        "actual": ((35, 36), (81, 18), (87, 75)),
        "replace_second": ((35, 36), (27, 18), (87, 75)),
        "replace_third": ((35, 36), (81, 18), (27, 75)),
        "bypass": ((35, 41), (81, 18), (87, 75)),
        "advance_second_loss": ((35, 76), (81, 18), (87, 75)),
        "other_four_in_same_arm": ((41, 42), (81, 18), (87, 75)),
        "other_four_in_other_arm": ((59, 60), (81, 18), (87, 75)),
    }
    splits = {"actual": ((37, 38), (41, 42, 43, 44)), "bypass": ((36, 37, 38), (42, 43, 44))}
    fibers, report = {}, {}
    for label, payers in choices.items():
        stage = start
        report[label] = []
        for i, pay in enumerate(payers):
            stage = stage.after(d, tuple(sorted(pay)))
            record = {"payment": pay, "watch_6_37": d.meet(stage.allowed, (6, 37)),
                      "watch_6_19": d.meet(stage.allowed, (6, 19))}
            if label in splits:
                groups = splits[label]
                outside = stage.live.difference(*groups)
                counts = []
                for p in range(2):
                    root = fiber(d, stage, groups, p)
                    if label == "actual":
                        fibers[(i, p)] = outside, root
                    else:
                        assert (outside, root) == fibers[(i, p)]
                    counts.append(count(d, root, outside))
                record["distinct_projected_missing_words_by_hidden_parity"] = counts
            report[label].append(record)
    return report


def six():
    out = {}
    for label, r in json.loads(TAPES.read_text())["ways"].items():
        d = Diagram()
        stage = seed(d)
        for pair in r["tape"][:6]:
            stage = stage.after(d, tuple(sorted(pair)))
        out[label] = count(d, d.negate(stage.allowed), stage.live)
    return out


if __name__ == "__main__":
    print(json.dumps({"direct_physical_controls": cases(), "six_birth_missing_counts": six()}, indent=2))
