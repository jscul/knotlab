"""Exact physical measurements on two matched aging schedules."""

import argparse
import importlib.util
import json
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod
from pathlib import Path


HERE = Path(__file__).resolve().parent
COUNTS = HERE.parents[1] / "TWO-COUNTS-20261212-001"
HALF = Fraction(1, 2)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SPEND = load("matched_spending", HERE.parent / "spending/check.py")
R = SPEND.R
T = load("physical_incidence_counts", COUNTS / "tree/trees.py")


class Tape:
    def __init__(self, roster):
        self.tree = T.SEED
        self.owners = dict.fromkeys(roster[0], 0)
        for row in roster[1:]:
            self.pay(row[:2], row[2:])

    def pay(self, inputs, output, test=False):
        sources = tuple(self.owners[n] for n in inputs)
        if test:
            assert Oracle(self.tree).entry(*sources)[0] < HALF, inputs
        assert len(set(inputs)) == 2 and not set(output) & set(self.owners)
        holder = len(self.tree[0])
        self.tree = T.birth(self.tree, *sources)
        for n in inputs:
            del self.owners[n]
        self.owners.update(dict.fromkeys(output, holder))

    def expand(self, families, start):
        next_families = []
        for family in families:
            children = []
            for parent in family:
                assert set(parent) <= self.owners.keys() and len({self.owners[n] for n in parent}) == 1
                for inputs in SPEND.pairs(parent):
                    child = R.fresh(start)
                    self.pay(inputs, child)
                    children.append(child)
                    start += 6
            next_families.append(children)
        assert set().union(*(set(g) for family in next_families for g in family)) == self.owners.keys()
        return next_families, start


class Oracle:
    """Use the physical tree's local integer counts on a specified path."""

    def __init__(self, tree):
        self.sizes, _ = tree
        self.graph = T.adj(tree)
        self.n = len(self.sizes)
        self.messages = {}
        self.parents = [None] * len(self.graph)
        self.depths = [0] * len(self.graph)
        queue = [0]
        for v in queue:
            for w in self.graph[v]:
                if w != self.parents[v]:
                    self.parents[w] = v
                    self.depths[w] = self.depths[v] + 1
                    queue.append(w)
        assert len(queue) == len(self.graph)
        self.mass = None

    def path(self, a, b):
        left, right = [], []
        while a != b:
            if self.depths[a] >= self.depths[b]:
                left.append(a)
                a = self.parents[a]
            else:
                right.append(b)
                b = self.parents[b]
        return left + [a] + right[::-1]

    def ports(self, v, excluded=(), spent=0):
        loose = self.sizes[v] if v < self.n else 0
        assert spent <= loose
        sides = (T.ONE,) * (loose - spent) + tuple(self.message(w, v) for w in self.graph[v] if w not in excluded)
        return tuple(sorted(sides))

    def local(self, v, sides, moving):
        knot = v < self.n
        arity = len(self.graph[v]) + (self.sizes[v] if knot else 0)
        return T.local(knot, arity, sides, moving)

    def message(self, v, parent):
        key = v, parent
        if key not in self.messages:
            sides = self.ports(v, (parent,))
            self.messages[key] = self.local(v, sides, (sum(s[2] for s in sides) % 2,))
        return self.messages[key]

    def entry(self, a, b):
        path = self.path(a, b)
        whole, flips = T.I, T.I
        for prev, v, nxt in zip([None] + path, path, path[1:] + [None]):
            sides = self.ports(v, (prev, nxt), int(prev is None) + int(nxt is None))
            changes = tuple(1 if w is None else self.message(w, v)[2] for w in (prev, nxt))
            n, m = self.local(v, sides, changes)
            whole, flips = T.multiply(whole, n), T.multiply(flips, m)
        p, q, q2, p2 = whole
        e, o, o2, e2 = flips
        assert (p, q, e, o) == (p2, q2, e2, o2) and 0 <= e <= p and 0 <= o <= q
        mass = p + q
        assert mass > 0
        if self.mass is None:
            self.mass = 2*mass
        assert self.mass == 2*mass
        return Fraction(q-o, mass), Fraction(q, mass), Fraction(e+o, mass)


def beginnings():
    ordinary, _ = R.opening()
    _, roots, plan = SPEND.full_replacement(ordinary, R.ROOT, {0: None})
    actual = []
    for choice in ("X", "Y"):
        last, _ = R.write(roots[choice][1], R.step("opening spare", (13, 14), 2400))
        actual.append(last)
    cleanup = [b.output for b in roots["X"][2]]
    groups = [plan.v, plan.w, *cleanup, *(R.fresh(n) for n in (15, 21, 27, 33, 2400))]
    universe = set().union(*map(set, groups))
    assert len(groups) == 20 and len(universe) == 120 and all(s.live == universe for s in actual)
    tapes = [Tape(state.roster) for state in actual]
    assert all(dict(t.owners) == dict(tapes[0].owners) for t in tapes)
    # Independent direct check on all root-group pairs against the full Boolean relation.
    for state, tape in zip(actual, tapes):
        measured, _ = R.FIRST.measurements(state)
        oracle = Oracle(tape.tree)
        witnesses = [g[:2] for g in groups] + [(a[0], b[0]) for a, b in combinations(groups, 2)]
        assert all(oracle.entry(tape.owners[a], tape.owners[b])[:2] == measured.value(a, b) for a, b in witnesses)
    return tapes, groups, cleanup[1]


def classes(families, age):
    """Represent all within-six, same-root, and different-root pairs by physical symmetries."""
    m = 3 ** age
    for family in families:
        assert len(family) == m
        yield family[0][:2], m * comb(6, 2)
        for depth in range(age):
            stride = 3 ** (age - depth - 1)
            yield (family[0][0], family[stride][0]), 3 ** depth * 3 * stride ** 2 * 36
    for a, b in combinations(families, 2):
        yield (a[0][0], b[0][0]), m*m*36


def full_comparison(tapes, families, age):
    oracles = [Oracle(tape.tree) for tape in tapes]
    maximum = [Fraction(0), Fraction(0)]
    examples = [None, None]
    covered = 0
    counts = {bits: [0, 0] for bits in (1, 2, 4, 8)}
    tested = 0
    for names, multiplicity in classes(families, age):
        a, b = [oracle.entry(*(tape.owners[n] for n in names)) for oracle, tape in zip(oracles, tapes)]
        covered += multiplicity
        tested += 1
        for i in range(2):
            gap = abs(a[i] - b[i])
            if gap > maximum[i]:
                maximum[i] = gap
                examples[i] = {"names": names, "values": [a[i], b[i]]}
            for k, tally in counts.items():
                if round(a[i]*(2**k)) != round(b[i]*(2**k)):
                    tally[i] += multiplicity
    live = len(tapes[0].owners)
    assert covered == comb(live, 2)
    bound = HALF*Fraction(47, 48) ** (2*(age-1))
    assert max(maximum) <= bound
    return {"age": age, "available_names": live, "named_pair_entries": covered, "representatives": tested,
            "largest_d_and_u_gaps": maximum, "largest_gap_examples": examples, "proved_bound": bound,
            "different_d_and_u_entries_under_nearest_dyadic_rounding": counts,
            "permissions": permissions(tapes, oracles, families, age)}


def permission(tape, tree, first, second):
    chosen = tuple(tape.owners[n] for n in first)
    actual = T.birth(tree, *chosen)
    return Oracle(actual).entry(*(tape.owners[n] for n in second))


def permissions(tapes, oracles, families, age):
    w = families[1]
    stride = 3 ** (age - 1)
    a, b, c = w[0], w[stride], w[2*stride]
    cross = families[0][0][0], a[0]
    first, second = (a[0], b[0]), (b[1], c[0])
    assert len(set(first + second)) == 4
    reports = []
    for yes, tape, oracle in zip((False, True), tapes, oracles):
        change, i, j = (oracle.entry(*(tape.owners[n] for n in p))[0] for p in (cross, first, second))
        assert (change < HALF) == yes and i < HALF and j < HALF
        first_then_second = permission(tape, tape.tree, first, second)[0]
        second_then_first = permission(tape, tape.tree, second, first)[0]
        assert (first_then_second < HALF) == (second_then_first < HALF) == yes
        reports.append({"d_of_V_W_cross": change, "d_of_two_W_pairs": [i, j],
                        "d_of_second_pair_after_first_in_each_order": [first_then_second, second_then_first]})
    return {"V_W_cross": cross, "W_proposals": (first, second), "after_X_then_Y": reports}


def local_fillings(through):
    word_lists = [{w for w in product((0, 1), repeat=6) if sum(w) % 2 == p and 0 < sum(w) < 6}
                  for p in (0, 1)]
    tables = [{w for w in product((0, 1), repeat=3) if sum(w) % 2 == 1-q and w != (1, 1, 1)} for q in (0, 1)]
    tallies = tuple(map(len, word_lists))
    one_flip = sum((1-w[0], *w[1:]) in word_lists[1] for w in word_lists[0])
    assert (*tallies, one_flip) == (30, 32, 30)
    evidence = []
    for j in range(1, through + 1):
        e, o = tallies
        mass = {row: prod(tallies[i] for i in row) for table in tables for row in table}
        full = tuple(sum(mass[row] for row in table) for table in tables)
        flips = sum(one_flip * tallies[b] * tallies[c] for a, b, c in tables[0] if (1-a, b, c) in tables[1])
        assert full == (3*e**2*o, e**3 + 3*e*o**2) and flips == one_flip * (e**2 + 2*e*o)
        differences = [Fraction(sum(mass[row] for row in table if row[0] == 1), n) for table, n in zip(tables, full)]
        assert 0 < differences[1] - differences[0] < Fraction(1, 3)
        factor = Fraction(flips*e, full[0]*one_flip)
        assert factor <= Fraction(47, 48)
        evidence.append({"age": j, "even_odd_one_flip_counts": (*full, flips),
                         "one_child_odd_by_parent_parity": differences, "flip_fraction_multiplier": factor})
        tallies, one_flip = full, flips
    return evidence


def add_top(a, b):
    if a is None or a[0] < b[0]:
        return b
    if a[0] == b[0]:
        return a[0], a[1] + b[1]
    return a


def limiting_odds(tape, groups):
    """Independent leading counts of old parity vectors weighted by z once per odd group."""
    sizes, _ = tape.tree
    graph = T.adj(tape.tree)
    holders = {tape.owners[group[0]]: group for group in groups}
    assert all(s in (0, 6) for s in sizes) and len(holders) == sizes.count(6)
    assert all(len(graph[h]) == 1 for h in holders)
    cache = {}

    def message(v, parent):
        key = v, parent
        if key in cache:
            return cache[key]
        if v in holders:
            return (0, 1), (1, 1)
        options = {(0, False): (0, 1)}
        for child in graph[v]:
            if child == parent:
                continue
            step = {}
            for bit, term in enumerate(message(child, v)):
                if term is None:
                    continue
                for (parity, used), (degree, count) in options.items():
                    state = parity ^ bit, used or bool(bit)
                    step[state] = add_top(step.get(state), (degree + term[0], count * term[1]))
            options = step
        knot = v < len(sizes)
        target = 0 if knot else (len(graph[v])-1) % 2
        values = [None, None]
        for bit in (0, 1):
            for (parity, used), term in options.items():
                if parity ^ bit == target and (not knot or used or bit):
                    values[bit] = add_top(values[bit], term)
        cache[key] = tuple(values)
        return cache[key]

    results = {}
    for v, g in holders.items():
        even, odd = message(graph[v][0], v)
        if odd is not None:
            odd = (odd[0]+1, odd[1])
        degree = max(term[0] for term in (even, odd) if term is not None)
        numerator = odd[1] if odd is not None and degree == odd[0] else 0
        denominator = sum(term[1] for term in (even, odd) if term is not None and degree == term[0])
        results[g[0]] = {"even_leading_degree_and_count": even, "odd_leading_degree_and_count": odd,
                         "limit_odd": Fraction(numerator, denominator)}
    return results


def extra_round(tapes, roots, continuing, index):
    plan = R.make_plan(continuing, index)
    cleanup = SPEND.local_future(plan, "X", 3000 + 100*index)
    writes = (*plan.prep, plan.rival["X"], *plan.common, *cleanup)
    assert len(writes) == 21
    for tape in tapes:
        for birth in writes:
            tape.pay(birth.pair, birth.output, test=True)
    roots = [g for g in roots if g != continuing] + [plan.v, plan.w, *(b.output for b in cleanup)]
    assert set().union(*map(set, roots)) == tapes[0].owners.keys() == tapes[1].owners.keys()
    return roots, plan.v


def sign_report(tapes, groups, mark):
    a, b = [limiting_odds(tape, groups) for tape in tapes]
    assert a.keys() == b.keys()
    signs = [0, 0, 0, 0]
    disagree = []
    for g in groups:
        i = g[0]
        p, q = a[i]["limit_odd"], b[i]["limit_odd"]
        j = (p > HALF) - (p < HALF)
        k = (q > HALF) - (q < HALF)
        if j == k:
            signs[j+1] += 1
        else:
            signs[3] += 1
            disagree.append(i)
    return {"continued_group": mark, "limit_odd": [x[mark[0]]["limit_odd"] for x in (a, b)],
            "below_equal_above_on_both_and_disagree": signs, "disagreeing_groups_by_first_name": disagree,
            "all_exact_leading_counts": [[x[i] for x in (a, b)] + [i] for i in sorted(a)]}


def run(through, with_extra=False):
    tapes, groups, t = beginnings()
    frozen = [tape.tree for tape in tapes]
    reserve = [dict(tape.owners) for tape in tapes]
    families = [[g] for g in groups]
    start = 10000
    readings = []
    for n in range(1, through + 1):
        (one, after), (two, same) = [tape.expand(families, start) for tape in tapes]
        assert one == two and after == same
        if n == 1:
            # Cross-check the path evaluator against the full B437 holder table at the pilot size.
            for tape in tapes:
                table, mass = T.measure(tape.tree)
                oracle = Oracle(tape.tree)
                assert all(oracle.entry(*key)[:2] == tuple(Fraction(*f) for f in value[:2]) for key, value in table.items())
                assert oracle.mass == mass
        readings.append(full_comparison(tapes, one, n))
        families, start = one, after
    result = {"base": readings, "starting_group_names_in_fixed_order": groups,
              "local_counts_from_mixed_six_and_three_child_rows": local_fillings(through)}
    if with_extra:
        for tape, code, names in zip(tapes, frozen, reserve):
            tape.tree, tape.owners = code, names
        marks = t
        limits = {}
        for index in range(1, 5):
            groups, marks = extra_round(tapes, groups, marks, index)
            if index in (3, 4):
                limits[index] = sign_report(tapes, groups, marks)
        assert limits[3]["limit_odd"] == [Fraction(20, 37), Fraction(20, 77)]
        assert limits[4]["limit_odd"] == [Fraction(20, 41), Fraction(20, 81)]
        assert limits[4]["below_equal_above_on_both_and_disagree"][3] == 0
        (a, last), (b, same) = [tape.expand([[g] for g in groups], 10000) for tape in tapes]
        assert a == b and last == same
        result["extra"] = {"extra_choices_per_branch": 4, "number_of_older_groups": len(groups),
                           "limits_after_three_and_four": limits, "age_one": full_comparison(tapes, a, 1)}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--extra", action="store_true")
    parser.add_argument("--through", type=int, choices=(1, 2, 3), default=3)
    args = parser.parse_args()
    print(json.dumps(run(1 if args.pilot else args.through, args.extra), indent=2, default=str))
