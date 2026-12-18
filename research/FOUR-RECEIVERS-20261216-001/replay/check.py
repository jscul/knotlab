#!/usr/bin/env python3
"""Backward payment checks and affine membership for the four receivers."""

import argparse
from collections import Counter
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations_with_replacement, product
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = spec_from_file_location(name, RESEARCH / path)
    module = module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


BACK = load("four_receivers_menu", "FREE-EXPOSURE-20261215-001/replay/check.py")
AFFINE = load("four_receivers_affine", "JOINT-FUTURES-20261215-001/replay/affine.py")
REDUCE = load("four_receivers_rref", "SHARED-RECORDS-20261215-001/replay/check.py")
START = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12))
NAMES = ("U", "P", "Q", "R")


def positions(m):
    while m:
        bit = m & -m
        yield bit.bit_length()
        m ^= bit


def issue(i):
    return tuple(range(1, 9)) if i == 0 else tuple(range(9 + 6 * (i - 1), 9 + 6 * i))


def products(trace):
    return {k: str(prod(Fraction(r[k]) for r in trace)) for k in ("named", "origin")}


class Tape:
    def __init__(self, history=None):
        self.history = history or BACK.History()
        self.ledger = []

    def step(self, pair):
        desc = BACK.menu_price(self.history.parts, pair)
        allowed = bool(Fraction(desc["named"]))
        assert allowed == self.history.query(pair)
        names = tuple(range(self.history.first_new, self.history.first_new + 6)) if allowed else None
        desc.update(rank=len(self.history.tape) + 1, issue=names)
        self.ledger.append(desc)
        if allowed:
            self.history = self.history.extend(pair)
        return names

    def pay(self, pair):
        names = self.step(pair)
        assert names is not None, (len(self.history.tape) + 1, pair)
        return names

    def filter(self, x):
        start = len(self.ledger)
        y = self.pay(x[:2])
        z = self.pay(x[2:4])
        q = self.pay(y[:2])
        self.pay((x[4], y[2]))
        self.pay((z[0], q[0]))
        joined = {x[-1]}
        for row in self.ledger[start:]:
            joined.difference_update(row["pair"])
            joined.update(row["issue"])
        assert all(not part.intersection(joined) or part <= joined for part in self.history.parts)
        return dict(input=x, residue=sorted(joined), parts=[sorted(p) for p in self.history.parts if p <= joined],
                    prices=products(self.ledger[start:]))

    def reader(self, x):
        start = len(self.ledger)
        y = self.pay(x[:2])
        z = self.pay(x[2:4])
        self.pay((x[4], y[0]))
        trial = x[5], z[0]
        assert set(trial) <= self.history.live
        permitted = self.step(trial) is not None
        return dict(input=x, final_pair=trial, permitted=permitted, rows=self.ledger[start:],
                    price=products(self.ledger[start:]))


def prepare(mode, omit=False):
    t = Tape()
    births = [t.pay(pair) for pair in START]
    w, v, s, other = births[1:]
    wcheck = t.filter(w)
    doubles = (v[:2], v[2:4])
    crosses = tuple(zip(s[:4], other[:4], strict=True))
    orders = doubles + crosses if mode == "AB" else crosses[:2] + doubles + crosses[2:]
    children = [t.pay(p) for p in orders]
    blocks = []
    parents = dict(U=v[4:])
    for k, role in enumerate(("P", "Q", "R")):
        x, y = children[2*k:2*k+2]
        new = [t.pay(pair) for pair in zip(x[:3], y[:3], strict=True)]
        checks = []
        for j, six in enumerate(new):
            if omit and role == {"AB": "P", "CD": "Q"}[mode] and j == 0:
                checks.append(dict(skipped=True, input=six))
                continue
            checks.append(t.filter(six))
        t.pay(x[3:5])
        t.pay(y[3:5])
        parents[role] = x[5], y[5]
        blocks.append(dict(parent_groups=(x, y), crosses=new, filters=checks, survivors=parents[role]))
    final = tuple(n for pair in parents.values() for n in pair)
    assert len(set(final)) == 8 and set(final) <= t.history.live
    before = [BACK.menu_price(t.history.parts, p) for p in parents.values()]
    assert all(Fraction(r["named"]) for r in before)
    return t, parents, dict(W=wcheck, reductions=blocks, parents=parents, parents_offers=before,
                            rows=t.ledger, prices=products(t.ledger))


def collect(initial, parents, order, omitted=False):
    t = Tape(initial)
    receivers = {k: t.pay(parents[k]) for k in order}
    names = frozenset(sum(receivers.values(), ()))
    assert names in t.history.parts
    # The extra unopened cross six can keep an exterior link. In the
    # regular collection all four issues form a whole independent part.
    return t.history, receivers, dict(order=order, receivers=receivers, rows=t.ledger,
                                     independent=True, prices=products(t.ledger))


def cube_has_no_constant(req, word, block):
    loose = block
    for g, even in req:
        touched = g & block
        if even and (word & g).bit_count() % 2:
            return False
        loose &= ~touched
    for value in (0, 1):
        fixed = loose if value else 0
        if word & loose != fixed:
            continue
        if any(g & block == g and (word & g).bit_count() % 2 != value * g.bit_count() % 2
               for g, _ in req):
            continue
        return False
    return True


def witness(state):
    """Find a single exposed missing word by propagating backward cubes."""
    requests = [()] * (len(state.tape) + 1)
    for k in reversed(range(len(state.tape))):
        paid, fresh = state.tape[k]
        requests[k] = BACK.pull(requests[k + 1], paid, fresh)
    assert BACK.at_seed(requests[0])
    w = next(word for word in range(256) if word.bit_count() in (2, 4, 6)
             and cube_has_no_constant(requests[0], word, 255))
    for k, (paid, fresh) in enumerate(state.tape):
        bits = list(positions(fresh))
        legacy = w & ~paid
        desired = 1 ^ ((w & paid).bit_count() % 2)
        choices = (BACK.mask(n for n, bit in zip(bits, r, strict=True) if bit)
                   for r in product((0, 1), repeat=6) if sum(r) not in (0, 6) and sum(r) % 2 == desired)
        w = next(legacy | part for part in choices
                 if cube_has_no_constant(requests[k+1], legacy | part, fresh))
    return frozenset(positions(w))


def signatures(history, word, groups):
    """Check the chosen exterior for each full mixture at a sign tuple."""
    signature_order = ("U", "P", "Q", "R")
    union = frozenset(sum(groups.values(), ()))
    exterior = word.difference(union)
    receiver = {n for n in union}
    assert receiver.isdisjoint(exterior)
    index = word_conditions(history)
    assert admits(index, word)
    found = []
    for bits in product((0, 1), repeat=4):
        ones = exterior | {n for label, b in zip(signature_order, bits, strict=True) for n in groups[label][:2-b]}
        if admits(index, ones):
            found.append(bits)
    return found


def word_conditions(history):
    k = len(history.tape)
    one = 1 << (2*k + 1)
    hidden = ((1 << k) - 1) << (k + 1)
    expressions = {}

    def total(i):
        return (1 << i) ^ AFFINE.xor_many(expressions[n] for n in issue(i) if n in expressions)

    for j in range(k, 0, -1):
        a, b = positions(history.tape[j-1][0])
        free = 1 << (k + j)
        expressions[a] = free
        expressions[b] = free ^ one ^ total(j)
    global_parity = (1 << (k+1)) - 1 | (one if k % 2 else 0)
    assert total(0) == global_parity
    tests = []
    for i in range(k + 1):
        forms = tuple(expressions[n] for n in issue(i) if n in expressions)
        tests.append(tuple(AFFINE.eliminate_hidden(forms, value, hidden, one) for value in (0, 1)))
    return history.groups, one, global_parity, tests


def admits(index, word):
    groups, one, glob, tests = index
    weights = [sum(n in word for n in g) for g in groups]
    value = one | sum(1 << i for i, w in enumerate(weights) if w % 2)
    if (glob & value).bit_count() % 2:
        return False
    return not any(w == choice * len(g) and all((r & value).bit_count() % 2 == 0 for r in eqs[choice])
                   for w, g, eqs in zip(weights, groups, tests, strict=True) for choice in (0, 1))


def exterior_signature(history, word, receiver_names):
    groups, one, glob, tests = word_conditions(history)
    roles = {n: i for i, g in enumerate(groups) for n in g}
    base = [glob] + [1 << i for i, g in enumerate(groups) if not g]
    excluded = set()
    for p in history.parts:
        group_ids = {roles[n] for n in p}
        assert all(set(groups[i]) <= p for i in group_ids)
        parity = len(p & word) % 2
        if receiver_names == p:
            excluded.update(group_ids)
            base.extend(1 << i for i in group_ids)
        else:
            base.append(sum(1 << i for i in group_ids) | (one if parity else 0))
    static = REDUCE.bits_last(base, one)
    assert static is not None
    equations = []
    for i, g in enumerate(groups):
        if i in excluded:
            continue
        cases = []
        for bit in (0, 1):
            fixed = REDUCE.bits_last(static + ((1 << i) | (one if len(g) * bit % 2 else 0),), one)
            if fixed is None:
                cases.append("unavailable")
            else:
                possible = REDUCE.bits_last(fixed + tests[i][bit], one)
                cases.append("always_forbidden" if possible == fixed else
                             "never_forbidden" if possible is None else possible)
        equations.append(tuple(cases))
    return static, tuple(equations)


def probes(history, groups):
    data = {}
    for k in NAMES:
        t = Tape(history)
        data[k] = t.reader(groups[k])
    for k in ("P", "Q", "R"):
        t = Tape(history)
        first, second = t.reader(groups["U"]), t.reader(groups[k])
        data["U"+k] = dict(first=first, second=second, prices=products(t.ledger))
    return data


def latest_global(history):
    """Two arbitrary draws, retaining only the origin of draw one's issue."""
    n = len(history.live)
    details = []
    summed = Fraction()
    norm = Fraction()
    for part in history.parts:
        roles = [tuple(sorted(part.intersection(g))) for g in history.groups if part.intersection(g)]
        first_rate = Fraction(2, n*(len(part)-1))
        histogram = Counter()
        for left, right in combinations_with_replacement(roles, 2):
            count = comb(len(left), 2) if left == right else len(left)*len(right)
            if not count:
                continue
            pair = left[:2] if left == right else (left[0], right[0])
            after = history.extend(pair)
            first_fresh = history.first_new
            parents = set(pair)
            degree = 5
            assert after.query((first_fresh, first_fresh + 1))
            for g in roles:
                survives = tuple(x for x in g if x not in parents)
                if survives and after.query((first_fresh, survives[0])):
                    degree += len(survives)
            probability = count*first_rate
            norm += probability
            summed += probability*Fraction(30,(n+4)*degree)
            histogram[degree] += count
        details.append(dict(part=sorted(part), first_draw_price=str(first_rate), newborn_degrees=histogram))
    assert norm == 1
    return dict(population=n, second_population=n+4, exact_price=str(summed), first_types=details)


def run(pilot):
    result = {}
    states = {}
    for mode in (("AB",) if pilot else ("AB", "CD")):
        pre, parents, report = prepare(mode)
        cut, receivers, receipt = collect(pre.history, parents, NAMES)
        z = witness(cut)
        patterns = signatures(cut, z, receivers)
        want = [bits for bits in product((0, 1), repeat=4) if not sum(bits) % 2 and
                not (bits[0] and bits[1 if mode == "AB" else 2])]
        assert patterns == want
        states[mode] = cut, receivers, z
        result[mode] = dict(preparation=report, collection=receipt, signatures=patterns,
                            from_seed=products(report["rows"]+receipt["rows"]), probes=probes(cut, receivers))
        if pilot:
            continue
        alt, new_roles, evidence = collect(pre.history, parents, ("U", "Q", "R", "P"))
        t = Tape(alt)
        p_test = t.reader(new_roles["P"])
        assert p_test["permitted"]
        after = t.history
        old_remaining = frozenset(sum((new_roles[x] for x in ("U", "Q", "R")), ()))
        sizes = sorted(len(p) for p in after.parts if p.intersection(old_remaining))
        assert all(p <= old_remaining for p in after.parts if p.intersection(old_remaining))
        assert sizes == ([6, 12] if mode == "AB" else [18])
        result[mode]["AB_last"] = dict(collection=evidence, odd_reader=p_test,
                                       remaining_parts=sizes, after_read_population=len(after.live),
                                       latest_only=latest_global(after),
                                       from_seed_through_read=products(report["rows"]+evidence["rows"]+p_test["rows"]))
        erased, new_parents, erased_prepare = prepare(mode, omit=True)
        try:
            changed, new_receiver, changed_collection = collect(erased.history, new_parents, NAMES, omitted=True)
        except AssertionError:
            # This fallback is evaluated only if leaving a sign free
            # keeps another intact group connected to the receivers.
            t = Tape(erased.history)
            new_receiver = {k: t.pay(new_parents[k]) for k in NAMES}
            changed, changed_collection = t.history, dict(order=NAMES, receivers=new_receiver, independent=False,
                                                          rows=t.ledger, prices=products(t.ledger))
        older_pairs = tuple(new_receiver[k] for k in NAMES)
        z_erased = witness(changed)
        evaluation = signatures(changed, z_erased, new_receiver)
        e = Tape(changed)
        first = e.reader(new_receiver["U"])
        second = e.reader(new_receiver["P" if mode == "AB" else "Q"])
        assert first["permitted"] and second["permitted"]
        result[mode]["free_cross_sign"] = dict(preparation=erased_prepare, collection=changed_collection,
                                              at_one_exterior=evaluation, U=first, second=second,
                                              receiver_groups=older_pairs)
    if not pilot:
        a, ar, a_word = states["AB"]
        b, br, b_word = states["CD"]
        assert a.live == b.live and ar == br and a.parts == b.parts
        assert a.groups == b.groups
        # Fix all receivers at the all-even mixture. Independence lets
        # this one choice encode the entire exterior relation.
        roles = frozenset(sum(ar.values(), ()))
        common_exterior_a = a_word - roles
        common_exterior_b = b_word - roles
        equal_words = frozenset(n for group in ar.values() for n in group[:2])
        for h in (a, b):
            for z in (common_exterior_a, common_exterior_b):
                assert admits(word_conditions(h), z | equal_words)
        exterior_a = exterior_signature(a, common_exterior_a | equal_words, roles)
        exterior_b = exterior_signature(b, common_exterior_a | equal_words, roles)
        result["matched"] = dict(common_live=sorted(a.live), named_parts=[sorted(p) for p in a.parts],
                                 same_complete_exterior=exterior_a == exterior_b,
                                 shared_exterior_ones=sorted(common_exterior_a),
                                 receiver_sizes=[len(g) for g in ar.values()])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2 if args.pilot else None))
