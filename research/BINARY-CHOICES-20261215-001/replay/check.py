#!/usr/bin/env python3
"""Full fifth selection and literal suffix, via parity-conditioned products."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property, lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


CORE = load("binary_choice_seed_kernels", RESEARCH / "ANCESTRAL-USE-20261215-001" / "replay" / "check.py")
AFFINE = load("binary_choice_pure_local", RESEARCH / "JOINT-FUTURES-20261215-001" / "replay" / "affine.py")
Factor = CORE.Factor
PRIOR_COMMON = ((1, 2), (3, 4), (5, 6), (7, 8))
PRIOR = {"clear": PRIOR_COMMON + ((9, 13), (10, 25), (11, 12)),
         "copy": PRIOR_COMMON + ((13, 19), (10, 25), (11, 12))}
LOCAL_PREFIX = ((1, 2), (3, 4), (5, 6), (7, 13))
LOCAL_SUFFIX = ((9, 15), (10, 11), (43, 44), (45, 46), (47, 49), (48, 55))
SUFFIX = tuple(tuple(n + 50 for n in pair) for pair in LOCAL_SUFFIX)
PROTECTED = frozenset(SUFFIX[0] + SUFFIX[1])
AREAS = {"A": range(58, 63), "B": range(64, 69), "C": range(69, 75), "D": range(75, 81)}
INTERNAL = frozenset(n for group in AREAS.values() for n in group)


def firstborn(n):
    return range(n, n + 6)


def literal_names(pair, start):
    return tuple(n + start - 1 for n in pair)


@lru_cache(maxsize=96)
def project(sizes, rows, i, j):
    length = list(sizes)
    length[i] -= 1
    length[j] -= 1
    masks = defaultdict(int)
    for row in rows:
        for a, b in product((0, 1), repeat=2):
            old = list(row)
            old[i] -= a
            old[j] -= b
            if 0 <= old[i] <= length[i] and 0 <= old[j] <= length[j]:
                masks[tuple(old)] |= 1 << (2 * a + b)
    assert all(mask.bit_count() <= 2 for mask in masks.values())
    return frozenset(r + (w,) for r, mask in masks.items()
                     for w, in CORE.initial_six(0 if mask == 6 else 1) if mask in (6, 9))


def spend(group, pair, first):
    i, j = sorted(group.roles[n] for n in pair)
    tables = {k: project(group.sizes, rows, i, j) for k, rows in group.rows.items()}
    survivors = tuple(tuple(n for n in g if n not in pair) for g in group.groups)
    return Factor(group.parity_variables, survivors + (tuple(firstborn(first)),), tables)


@lru_cache(maxsize=20000)
def relation_step(before, after, sizes, which):
    if not before or not after:
        return False
    if (sum(next(iter(before))) ^ sum(next(iter(after)))) % 2 != len(which) % 2:
        return False
    return CORE.accepts_flip(before, after, sizes, which)


class Menu:
    def __init__(self, groups, viable):
        self.groups = groups
        self.axes = {n: i for i, g in enumerate(groups) for n in g}
        self.degrees = [0] * len(groups)
        self.allowed = set()
        self.pair_count = 0
        for i, j in combinations_with_replacement(range(len(groups)), 2):
            a, b = map(len, (groups[i], groups[j]))
            multiplicity = comb(a, 2) if i == j else a * b
            if not multiplicity or not viable(i, j):
                continue
            self.pair_count += multiplicity
            self.allowed.add((i, j))
            self.degrees[i] += b - int(i == j)
            if i != j:
                self.degrees[j] += a
        self.eligible = sum(len(g) for g, d in zip(groups, self.degrees, strict=True) if d)
        assert sum(len(g) * d for g, d in zip(groups, self.degrees, strict=True)) == 2 * self.pair_count

    @cached_property
    def named_pairs(self):
        return {pair for pair in combinations(sorted(self.axes), 2) if self.offered(pair)}

    def offered(self, pair):
        return tuple(sorted(self.axes[n] for n in pair)) in self.allowed

    def probability(self, pair):
        if not self.offered(pair):
            return Fraction()
        a, b = (self.degrees[self.axes[n]] for n in pair)
        return (Fraction(1, a) + Fraction(1, b)) / self.eligible

    def row(self, pair):
        return dict(pair=pair, eligible=self.eligible, offers=self.pair_count,
                    degrees=tuple(self.degrees[self.axes[n]] for n in pair),
                    price=str(self.probability(pair)), stopped=not self.eligible)


@dataclass(frozen=True)
class State:
    factors: tuple
    variables: int

    @cached_property
    def shells(self):
        return tuple(tuple(f.table(b) for f in self.factors) for b in product((0, 1), repeat=self.variables)
                     if all(f.table(b) for f in self.factors))

    @cached_property
    def roles(self):
        return tuple((f, i) for f, t in enumerate(self.factors) for i in range(len(t.groups)))

    @cached_property
    def axes(self):
        return {n: (f, i) for f, i in self.roles for n in self.factors[f].groups[i]}

    @cached_property
    def menu(self):
        options = tuple(combinations_with_replacement(self.shells, 2))
        sizes = tuple(f.sizes for f in self.factors)

        def legal(i, j):
            one, two = self.roles[i], self.roles[j]
            changes = tuple(tuple(k for owner, k in (one, two) if owner == f)
                            for f in range(len(self.factors)))
            return any(all(relation_step(old[f], new[f], sizes[f], marks)
                           for f, marks in enumerate(changes)) for old, new in options)

        groups = sum((f.groups for f in self.factors), ())
        return Menu(groups, legal)

    def pay(self, pair, first):
        f = self.axes[pair[0]][0]
        assert f == self.axes[pair[1]][0]
        return State(self.factors[:f] + (spend(self.factors[f], pair, first),) + self.factors[f + 1:],
                     self.variables)

    def detach(self, issued):
        f, last = self.axes[issued]
        component = self.factors[f]
        assert last == len(component.groups) - 1 and component.groups[last] == tuple(firstborn(issued))
        section = {}
        for earlier, words in component.rows.items():
            for bit in (0, 1):
                exterior = frozenset(row[:-1] for row in words if row[-1] % 2 == bit)
                assert len(exterior) * len(CORE.initial_six(bit)) == sum(row[-1] % 2 == bit for row in words)
                section[earlier + (bit,)] = exterior
        tail = Factor(component.parity_variables + (self.variables,), component.groups[:-1], section)
        fresh = Factor((self.variables,), (component.groups[-1],),
                       {(b,): CORE.initial_six(b) for b in (0, 1)})
        return State(self.factors[:f] + (tail,) + self.factors[f + 1:] + (fresh,), self.variables + 1)


@lru_cache(maxsize=80)
def remove_letter(sizes, rows, axis, bit):
    out = set()
    for r in rows:
        value = r[axis] - bit
        if 0 <= value < sizes[axis]:
            out.add(r[:axis] + (value,) + r[axis + 1:])
    return frozenset(out)


def cross_fifth(state, pair):
    assert state.variables == 1 and len(state.factors) == 2
    name_outside, name_inside = sorted(pair, key=lambda n: n in INTERNAL)
    components = []
    for v, (f, name) in enumerate(zip(state.factors, (name_outside, name_inside), strict=True)):
        assert f.parity_variables == (0,)
        axis = f.roles[name]
        assert all(all(sum(row) % 2 == b for row in f.rows[b,]) for b in (0, 1))
        kept = {
            (a,): remove_letter(f.sizes, f.rows[a,], axis, 0)
            & remove_letter(f.sizes, f.rows[1 - a,], axis, 1)
            for a in (0, 1)
        }
        components.append(Factor((v,), tuple(tuple(n for n in group if n != name) for group in f.groups), kept))
    issue = Factor((0, 1), (tuple(firstborn(81)),),
                   {(a, b): CORE.initial_six(1 ^ a ^ b) for a, b in product((0, 1), repeat=2)})
    return State(tuple(components) + (issue,), 2)


def prepare(kind):
    exact, source, first, before = CORE.opening("coupled_positive")
    prices = list(before)
    for k, pair in enumerate(PRIOR[kind]):
        translated = literal_names(pair, source[0])
        exact, rec = CORE.pay(exact, translated, first + 6 * k)
        prices.append(rec)
    root = exact.freeze_issue()
    outside = tuple(f for f in root.factors if 51 not in f.roles)
    older = Factor((0,), sum((f.groups for f in outside), ()), {
        (v,): frozenset(sum(rows, ()) for b in root.sectors if b[-1] == v
                        for rows in product(*(f.table(b) for f in outside)))
        for v in (0, 1)
    })
    intake = Factor((0,), (tuple(firstborn(51)),), {(b,): CORE.initial_six(b) for b in (0, 1)})
    state = State((older, intake), 1)
    assert state.menu.named_pairs == {tuple(sorted((a, b))) for a, bs in root.menu.items() for b in bs}
    for j, pair in enumerate(LOCAL_PREFIX):
        physical = literal_names(pair, 51)
        record = state.menu.row(physical)
        assert state.menu.probability(physical)
        prices.append(dict(issued_start=57 + 6 * j, named=record["price"], **record))
        state = state.pay(physical, 57 + 6 * j)
    assert len(state.axes) == 56
    return state, prices


def group_cases(state):
    def identity(n):
        f, g = state.axes[n]
        return f, g, n if n in PROTECTED else 0

    representatives = defaultdict(list)
    for pair in combinations(sorted(state.axes), 2):
        key = tuple(sorted(map(identity, pair)))
        representatives[key].append(pair)
    return tuple(representatives.values())


def classify_pair(state, pair):
    first = state.menu.row(pair)
    named = state.menu.probability(pair)
    if not named:
        return dict(first=first, later=[], status="absent", selection="0", complete="0", suffix_weights=None)
    if state.axes[pair[0]][0] == state.axes[pair[1]][0]:
        after = state.pay(pair, 81).detach(81)
    else:
        after = cross_fifth(state, pair)
    assert after.shells
    before = []
    conditional = Fraction(1)
    departures = impossible = stops = Fraction()
    for step, later in enumerate(SUFFIX, 6):
        if not set(later) <= after.axes.keys():
            status = f"spent_{step}"
            impossible = conditional
            break
        rec = after.menu.row(later)
        before.append(rec)
        rate = after.menu.probability(later)
        if not rate:
            if rec["stopped"]:
                status = f"stopped_{step}"
                stops = conditional
            else:
                status = f"refused_{step}"
                impossible = conditional
            break
        departures += conditional * (1 - rate)
        conditional *= rate
        if step != 11:
            after = after.pay(later, 87 + 6 * (step - 6))
            assert after.shells
            if step in (6, 7):
                after = after.detach(87 + 6 * (step - 6))
    else:
        status = "success"
    finish = conditional if status == "success" else Fraction()
    assert finish + departures + impossible + stops == 1
    return dict(first=first, later=before, status=status, selection=str(named),
                complete=str(named * finish),
                suffix_weights=dict(finish=str(finish), first_departures=str(departures),
                                    impossible_prefix=str(impossible), stops=str(stops)))


def pure_marks(groups):
    out = {}
    for g in groups:
        if not set(g[0]) <= INTERNAL:
            continue
        normalized = tuple(n - 50 for n in g[0])
        first = LOCAL_PREFIX + (normalized,)
        legal = AFFINE.calculate(first)
        final = AFFINE.calculate(first + LOCAL_SUFFIX) if not set(g[0]).intersection(PROTECTED) else ((), ())
        mark = dict(pure_odd=bool(final[1]), pure_both=all(final),
                    legal=(bool(legal[0]), bool(legal[1])))
        out.update((pair, mark) for pair in g)
    assert len(out) == comb(len(INTERNAL), 2)
    assert sum(r["pure_odd"] for r in out.values()) == 121
    assert sum(r["pure_both"] for r in out.values()) == 61
    return out


class Graph:
    """The same two-stage sampling formula on a specified menu restriction."""

    def __init__(self, edges):
        self.edges = edges
        self.deg = Counter(n for pair in edges for n in pair)

    def rate(self, edge):
        if edge not in self.edges:
            return Fraction()
        return sum(Fraction(1, self.deg[n]) for n in edge) / len(self.deg)


def permanent_start(state):
    live = set(state.axes)
    parts = []
    edges = state.menu.named_pairs
    while live:
        a = min(live)
        section = {a, *(b for b in live if tuple(sorted((a, b))) in edges)}
        assert all(pair in edges for pair in combinations(sorted(section), 2))
        live -= section
        parts.append(frozenset(section))
    assert sum(comb(len(p), 2) for p in parts) == len(edges)
    return tuple(parts)


def permanent_path(parts, pair):
    p = parts
    mass = Fraction(1)
    trace = []
    for step, draw in enumerate((pair,) + SUFFIX, 5):
        a, b = draw
        same = [part for part in p if a in part and b in part]
        if not same:
            status = f"spent_{step}" if any(all(n not in part for part in p) for n in draw) else f"refused_{step}"
            return Fraction(), status, trace
        n = sum(len(part) for part in p if len(part) > 1)
        t, = same
        rate = Fraction(2, n * (len(t) - 1))
        trace.append(dict(pair=draw, eligible=n, degrees=(len(t)-1, len(t)-1), price=str(rate)))
        mass *= rate
        p = tuple(k if k != t else k.difference(draw).union(firstborn(81 + 6 * (step - 5))) for k in p)
    return mass, "success", trace


def by_origin(pair):
    role = tuple(sorted(next((label for label, group in AREAS.items() if n in group), "-") for n in pair))
    return "".join(role) if role in (("A", "B"), ("B", "C")) else "other"


def score(cases, marks, allow):
    result = defaultdict(Fraction)
    n = Counter()
    for pair in allow:
        case = cases[pair]
        s, c = Fraction(case["selection"]), Fraction(case["complete"])
        if not s:
            continue
        fields = ["all", by_origin(pair), case["status"]]
        if set(pair) <= INTERNAL:
            fields.append("internal")
        else:
            fields.append("outside_involved")
            fields.append("mixed_pair" if set(pair).intersection(INTERNAL) else "outside_pair")
        if case["status"] == "success":
            fields.append(by_origin(pair) + "_can_finish")
        fields.extend(k for k, condition in marks.get(pair, {}).items() if k.startswith("pure_") and condition)
        for label in fields:
            n[label] += 1
            result["selected/" + label] += s
            result["completed/" + label] += c
    return dict(counts=n, weights={k: str(v) for k, v in sorted(result.items())})


def evaluate(state, groups, pilot):
    outcomes = {}
    receipts = []
    baseline = permanent_start(state)
    for group in groups:
        pair = group[0]
        rec = classify_pair(state, pair)
        mass, event, trace = permanent_path(baseline, pair)
        assert Fraction(trace[0]["price"] if trace else 0) == Fraction(rec["selection"])
        assert all(state.menu.probability(p) == Fraction(rec["selection"]) for p in group)
        rec["permanent_complete"] = str(mass)
        rec["permanent_status"] = event
        rec["permanent_steps"] = trace
        rec["aliases"] = group
        receipts.append(rec)
        outcomes.update((other, rec) for other in group)
        if len(receipts) % 32 == 0:
            relation_step.cache_clear()
            remove_letter.cache_clear()
            project.cache_clear()
        if pilot and len(receipts) >= 6:
            break
    return outcomes, receipts, baseline


def finish(outcomes, marks):
    allowed = {pair for pair, r in outcomes.items() if Fraction(r["selection"])}
    assert sum(Fraction(outcomes[p]["selection"]) for p in allowed) == 1
    totals = score(outcomes, marks, allowed)
    interior = Graph({p for p in allowed if set(p) <= INTERNAL})
    total_i = Fraction(totals["weights"]["selected/internal"])
    allowed_inside = set(interior.edges)
    compare = {}
    for key in ("pure_odd", "pure_both"):
        observed = {p for p, m in marks.items() if m[key]} & allowed
        full = sum(Fraction(outcomes[p]["selection"]) for p in observed)
        alone = sum(interior.rate(p) for p in observed)
        compare[key] = dict(full=str(full), conditioned_on_internal=str(full / total_i), repriced_internal=str(alone))
    baseline = sum(Fraction(outcomes[p]["permanent_complete"]) for p in allowed)
    permit_i = sum(Fraction(outcomes[p]["selection"]) for p in allowed_inside if outcomes[p]["status"] == "success")
    complete_i = sum(Fraction(outcomes[p]["complete"]) for p in allowed_inside)
    return dict(totals=totals, selection=compare, permanent_complete=str(baseline),
                actual_internal_conditioned=dict(permit=str(permit_i / total_i), complete=str(complete_i / total_i)),
                permanent_success_count=sum(Fraction(outcomes[p]["permanent_complete"]) > 0 for p in allowed))


def matched(left, right, marks):
    replace = lambda n: 17 if n == 27 else n
    rename = lambda edge: tuple(sorted(map(replace, edge)))
    left_c = {rename(p): v for p, v in left.items()}
    assert left_c.keys() == right.keys()
    possible_left = {p for p, r in left_c.items() if Fraction(r["selection"])}
    possible_right = {p for p, r in right.items() if Fraction(r["selection"])}
    common = possible_left & possible_right
    split = {}
    for key, choices in (("shared", common), ("new", possible_right - common), ("lost", possible_left - common)):
        split[key] = dict(clear=score(left_c, marks, choices), copy=score(right, marks, choices),
                          named_pairs=len(choices))
    compare = {}
    same = Graph(common)
    for label in ("pure_odd", "pure_both"):
        marked = {p for p in common if marks.get(p, {}).get(label)}
        observed = lambda s: sum(Fraction(s[p]["selection"]) for p in marked) / sum(
            Fraction(s[p]["selection"]) for p in common)
        compare[label] = dict(clear_conditioned=str(observed(left_c)), copy_conditioned=str(observed(right)),
                              common_graph_reprice=str(sum(same.rate(p) for p in marked)))
    splits = Counter((left_c[p]["status"], right[p]["status"]) for p in common)
    return dict(menu_split=split, fixed_name_match={27: 17}, common_menu_reweight=compare,
                same_fifth_outcomes={" / ".join(k): v for k, v in sorted(splits.items())})


def run(pilot=False):
    results = {}
    outcomes = {}
    marks = None
    for mode in ("clear", "copy"):
        state, history = prepare(mode)
        groups = group_cases(state)
        if marks is None:
            marks = pure_marks(groups)
        if pilot:
            # Exercise one both-internal, one both-outside and one mixed
            # group near the front without any named input spent early.
            candidate = [p for p in groups if not set(p[0]).intersection(PROTECTED) and state.menu.offered(p[0])]
            outside = [p for p in candidate if not set(p[0]).intersection(INTERNAL)]
            inside = [p for p in candidate if set(p[0]) <= INTERNAL]
            mixed = [p for p in candidate if len(set(p[0]) & INTERNAL) == 1]
            groups = outside[:2] + inside[:2] + mixed[:2]
        outcomes[mode], rows, parts = evaluate(state, groups, pilot)
        results[mode] = dict(preparation=history, named_preparation=str(prod(Fraction(r["named"]) for r in history)),
                             opening_parts=[sorted(p) for p in parts], typed_fifths=rows)
        if not pilot:
            for pair, mark in marks.items():
                case = outcomes[mode][pair]
                assert bool(Fraction(case["selection"])) == mark["legal"][mode == "copy"]
                assert (case["status"] == "success") == mark["pure_odd" if mode == "copy" else "pure_both"]
            results[mode].update(finish(outcomes[mode], marks))
    if not pilot:
        results["comparison"] = matched(outcomes["clear"], outcomes["copy"], marks)
        results["marks"] = {",".join(map(str, p)): m for p, m in marks.items()}
    return results


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--pilot", action="store_true")
    options = args.parse_args()
    print(json.dumps(run(options.pilot), indent=2 if options.pilot else None))
