"""Replay physical payments and count all pairs in exact permutation classes."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "KEPT-CHANGES-20261214-001/code"))
from engine import World, check_complete
from law3 import birth, meets
from stock import exact_chances, prepare, report as stock_report


def issue(number):
    first = 3 + 6 * number
    return tuple(range(first, first + 6))


def closed_prepare(bits):
    tape = []

    def pay(a, b):
        tape.append((a, b))
        return issue(len(tape))

    initial = pay(1, 2)
    roots = [pay(3+i, initial[i]) for i in range(3)]
    # descriptor = (permutable arm class, arm identity, group within arm, names).
    desc = [("outside", i, "triple", group)
            for i, group in enumerate([(6, 7, 8), initial[3:]])]
    marks = []
    for i, (bit, s) in enumerate(zip(bits, roots)):
        u = pay(s[0], s[1])
        v = pay(s[2], u[0])
        w = pay(u[1], v[0])
        fresh = pay(w[0], u[2] if bit else v[1])
        four = u[3:] if bit else u[2:]
        five = v[1:] if bit else v[2:]
        marks.append((u[3], w[1]))
        for role, names in (("guard", s[3:]), ("four", four), ("five", five),
                            ("common", w[1:]), ("fresh", fresh)):
            desc.append((str(bit), i, role, names))
    return tape, desc, (marks[0][0], marks[1][0]), (marks[0][0], marks[1][1])


def ordinary_prepare(bits):
    stock, common, rival = prepare(bits)
    desc = [(str(len(g)), i, "mixed", g) for i, g in enumerate(stock.groups)]
    return stock.tape, desc, common, rival


def world_at(tape):
    world = World()
    for i, (x, y) in enumerate(tape, 1):
        part = world.parts[world.where[x]]
        assert world.where[y] == world.where[x] and meets(part, x, y), (i, x, y)
        world.pay(x, y, issue(i))
    return world


def pair_classes(world, desc):
    coordinates = {n: (kind, arm, role) for kind, arm, role, names in desc for n in names}
    assert coordinates.keys() == world.where.keys()
    classes = {}
    n = len(world.where)
    assert all(len(part.names) >= 2 for part in world.parts.values())
    for part in world.parts.values():
        s = len(part.names)
        for x, y in combinations(part.names, 2):
            a, b = coordinates[x], coordinates[y]
            the_roles = tuple(sorted(((a[0], a[2]), (b[0], b[2]))))
            same_arm = a[:2] == b[:2]
            key = (the_roles, same_arm, s)
            if key in classes:
                classes[key][1] += 1
            else:
                classes[key] = [(x, y), 1]
    result = [(pair, Fraction(2 * count, n * (key[2] - 1)))
              for key, (pair, count) in sorted(classes.items())]
    assert sum(p for pair, p in result) == 1
    return result


def children(world, pair, fresh):
    pid = world.where[pair[0]]
    assert world.where[pair[1]] == pid
    block = world.parts[pid]
    assert meets(block, *pair)
    offspring = birth(block, *pair, fresh)
    other = [part for pid0, part in world.parts.items() if pid != pid0]
    after = World(offspring + other)
    return after, [set(part.names).difference(fresh) for part in offspring]


def refined_desc(desc, pair, fresh):
    hit = {(kind, arm): "touched" + str(i) for i, n in enumerate(pair)
           for kind, arm, role, group in desc if n in group}
    out = [(hit.get((kind, arm), kind), arm, role, tuple(x for x in group if x not in pair))
           for kind, arm, role, group in desc]
    return out + [("new", 0, "fresh", fresh)]


def measure(world, desc, pair, bnum):
    fresh = issue(bnum)
    new, surviving = children(world, pair, fresh)
    next_desc = refined_desc(desc, pair, fresh)
    first_split = len([o for o in surviving if o]) >= 2
    values = Counter()
    classes = pair_classes(new, next_desc)
    for second, mass in classes:
        _, kept = children(new, second, issue(bnum+1))
        kept = [s for s in kept if s]
        event = len(kept) >= 2
        survivor_event = any((a.intersection(fresh) and b.difference(fresh)) or
                             (b.intersection(fresh) and a.difference(fresh))
                             for a, b in combinations(kept, 2))
        one_new_payer = len(set(second).intersection(fresh)) == 1
        values["E2"] += mass * event
        values["E1_and_E2"] += mass * (first_split and event)
        values["fresh_old_E2"] += mass * bool(survivor_event)
        values["spends_fresh_E2"] += mass * (event and one_new_payer)
    values["E1"] = Fraction(first_split)
    return values, len(classes)


def census(bits, family, pilot, skip_rivals=False):
    tape, desc, common, rival = (closed_prepare if family == "closed" else ordinary_prepare)(bits)
    world = world_at(tape)
    assert len(world.parts) == 1 and all(check_complete(part) is None for part in world.parts.values())
    n = len(world.where)
    classes = pair_classes(world, desc)
    values = Counter()
    second_orbits = 0
    for i, (pair, mass) in enumerate(classes):
        if pilot and i >= pilot:
            break
        terms, count = measure(world, desc, pair, len(tape)+1)
        second_orbits += count
        for key, val in terms.items():
            values[key] += mass * val
    row = {"bits": bits, "tape": tape, "common": common, "rival": rival, "N": n,
           "pairs": comb(n, 2), "first_classes": len(classes),
           "first_processed": min(pilot or len(classes), len(classes)),
           "second_classes": second_orbits, "odds": values}
    if not pilot and not skip_rivals:
        row["controls"] = {
            label: measure(world, desc, pair, len(tape)+1)[0]
            for label, pair in (("common", common), ("rival", rival))}
    if family == "ordinary" and not pilot:
        ref = stock_report()["rows"]["".join(map(str, bits))]["values"]
        for key in values:
            assert values[key] == ref[key], (key, values[key], ref[key])
        for label, vals in row.get("controls", {}).items():
            assert vals["E1"] == ref[label+"_E1"]
            assert vals["E2"] == ref[label+"_E2"]
            assert vals["fresh_old_E2"] == ref[label+"_fresh"]
            assert vals["spends_fresh_E2"] == ref[label+"_spends_fresh"]
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("family", choices=["ordinary", "closed"])
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--bits", nargs="+", default=["".join(map(str, w)) for w in product((0, 1), repeat=3)])
    parser.add_argument("--skip-rivals", action="store_true")
    args = parser.parse_args()
    data = []
    for word in args.bits:
        start = monotonic()
        row = census(tuple(map(int, word)), args.family, args.pilot, args.skip_rivals)
        data.append(row)
        print(word, "%.3fs" % (monotonic() - start), row["first_processed"], "of",
              row["first_classes"], row["second_classes"], file=sys.stderr, flush=True)
    print(json.dumps(data, indent=2, default=str))
