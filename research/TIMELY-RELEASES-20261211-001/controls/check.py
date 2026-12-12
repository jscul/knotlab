"""Check erased order, physical partner menus, and conditional words at releases."""

import argparse
import json
import random
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from pathlib import Path
from subprocess import run

from pysat.solvers import Solver


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram


WEIGHTS = (0, 1, 3, 5, 7, 8)
FORBIDDEN = tuple(w for w in product((0, 1), repeat=8) if sum(w) not in WEIGHTS)
EQ = frozenset(("00", "11"))
NE = frozenset(("01", "10"))


def words(n, weights=range(9)):
    return frozenset("".join(map(str, row)) for row in product((0, 1), repeat=n) if sum(row) in weights)


@cache
def knotlab(allowed):
    n = len(next(iter(allowed)))
    if n == 2:
        # The canonical CLI requires two loops and a contact. Read the three
        # allowed-state conditions directly for this two-name interface.
        return (allowed != words(2), all({w[i] for w in allowed} == {"0", "1"} for i in range(2)), bool(allowed))
    labels = tuple(f"x{i}" for i in range(n))
    forbidden = words(n) - allowed
    text = "; ".join(" ".join(f"{'~' if b == '1' else ''}{x}" for x, b in zip(labels, row))
                     for row in sorted(forbidden)) or "; ".join(f"{x} ~{x}" for x in labels)
    output = json.loads(run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", text,
                             "--loops", *labels[:-1], "--contact", labels[-1], "--json"],
                            text=True, capture_output=True, check=True).stdout)
    assert set(output["allowed"]) == allowed
    return tuple(output[key] for key in ("binding", "loss_on_erasure", "coexistence"))


def sat(rows):
    return Solver(name="cadical153", bootstrap_with=[
        [-n if b else n for n, b in zip(k, w)] for k in rows for w in FORBIDDEN
    ])


def projected(rows, shown, pins=None):
    context = tuple(n if b else -n for n, b in (pins or {}).items())
    with sat(rows) as solver:
        return frozenset("".join(map(str, row)) for row in product((0, 1), repeat=len(shown))
                         if solver.solve(assumptions=[*context, *(n if b else -n for n, b in zip(shown, row))]))


def info(allowed):
    n = len(next(iter(allowed)))
    return {"allowed": sorted(allowed), "missing": sorted(words(n) - allowed), "K1_K2_K3": knotlab(allowed),
            "canonical_cli_check": n >= 3}


class Plan:
    def __init__(self):
        self.rows = {"S": tuple(range(1, 9))}
        self.last = 8

    def add(self, label, pair):
        fresh = tuple(range(self.last + 1, self.last + 7))
        self.last += 6
        self.rows[label] = (*pair, *fresh)
        return fresh


def fixture(depth, dependent=False):
    plan = Plan()
    s = plan.rows["S"]
    u = plan.add("U", s[:2])
    x = plan.add("X1", (s[2], u[0]))
    levels = []
    start = ("U", "X1")
    partners = (*s[3:5], *u[1:3])
    for i in range(1, depth + 1):
        singles = tuple(f"L{i}.{j + 1}" for j in range(4))
        double = f"D{i}"
        if dependent:
            d = plan.add(double, x[4:])
            partners = (d[0], *partners[1:3], d[1])
        for n, b, label in zip(x, partners, singles):
            plan.add(label, (n, b))
        if not dependent:
            d = plan.add(double, x[4:])
        levels.append((start, f"X{i}", singles, double))
        if i != depth:
            start = (f"U{i + 1}", f"X{i + 1}")
            u = plan.add(start[0], d[:2])
            x = plan.add(start[1], (d[2], u[0]))
            partners = (d[3], *u[1:4])
    return plan, levels


class Replay:
    def __init__(self, root):
        self.rows = {"S": root}
        self.diagram = Diagram()
        self.state = self.diagram.weight(root, WEIGHTS)
        self.live = set(root)
        self.seen = set(root)
        self.stages = []
        self.check("S")

    def check(self, label):
        count = Counter(n for k in self.rows.values() for n in k)
        assert set(count) == self.seen
        assert self.live == {n for n, c in count.items() if c == 1} and set(count.values()) <= {1, 2}
        assert self.state not in (0, 1)
        assert all(self.diagram.hide(self.state, n) == 1 for n in self.live)
        missing = (1 << len(self.live)) - self.diagram.count(self.state, self.live)
        self.stages.append({"birth": label, "exterior_names": len(self.live), "missing_words": missing,
                            "K1_K2_K3": (True, True, True)})

    def add(self, label, row):
        pair, fresh = row[:2], row[2:]
        assert len(set(row)) == 8 and set(pair) <= self.live and set(fresh).isdisjoint(self.seen)
        dd = Diagram()
        previous = self.diagram.copy_to(self.state, dd)
        conjunction = dd.both(previous, dd.weight(row, WEIGHTS))
        result = dd.hide(dd.hide(conjunction, pair[0]), pair[1])
        assert result not in (0, 1), (label, row)
        self.diagram = Diagram()
        self.state = dd.copy_to(result, self.diagram)
        self.live = (self.live - set(pair)) | set(fresh)
        self.seen |= set(fresh)
        self.rows[label] = row
        self.check(label)

    def menus(self, focus=None):
        dd = Diagram()
        old = self.diagram.copy_to(self.state, dd)
        hole = dd.negate(old)
        wanted = self.live if focus is None else set(focus)
        output = {n: [] for n in sorted(wanted)}
        for a, b in combinations(sorted(self.live), 2):
            if a not in wanted and b not in wanted:
                continue
            legal = any(diagonal(dd, hole, (a, b), parity) != 0 for parity in (0, 1))
            if legal:
                if a in wanted:
                    output[a].append(b)
                if b in wanted:
                    output[b].append(a)
        return output


def at_pair(dd, root, pair, first, last):
    return dd.fix(dd.fix(root, pair[0], first), pair[1], last)


def diagonal(dd, root, pair, parity):
    return dd.both(at_pair(dd, root, pair, 0, parity), at_pair(dd, root, pair, 1, 1 - parity))


def context_rows(tape, pair, late):
    dd = Diagram()
    state = tape.diagram.copy_to(tape.state, dd)
    hole = dd.negate(state)
    rest = sorted(tape.live - set(pair))
    roots = {p: diagonal(dd, hole, pair, p) for p in (0, 1)}
    assert roots[1] != 0
    assert (roots[0] == 0) == late
    pins = {p: dict(zip(rest, map(int, dd.example(root, rest)))) for p, root in roots.items() if root}
    if late:
        change = rest[0]
        candidate = pins[1] | {change: 1 - pins[1][change]}
    else:
        all_pairs = dd.all(at_pair(dd, state, pair, b, c) for b, c in product((0, 1), repeat=2))
        assert all_pairs != 0
        candidate = dict(zip(rest, map(int, dd.example(all_pairs, rest))))
    pair_words = sorted(words(2))
    reads = [at_pair(dd, state, pair, *map(int, w)) for w in pair_words]
    table_sizes = {}
    for selectors in product((0, 1), repeat=4):
        selected = dd.all(r if bit else dd.negate(r) for r, bit in zip(reads, selectors))
        if selected:
            table_sizes[" ".join(w for w, bit in zip(pair_words, selectors) if bit)] = dd.count(selected, rest)
    assert sum(table_sizes.values()) == 1 << len(rest)
    if late:
        assert set(table_sizes) == {"00 11", "00 01 10 11"}
    return pins | {"possible": candidate}, table_sizes


def conditional(before, after, double, context_data):
    old = tuple(before.values())
    new = tuple(after.values())
    pair, fresh = after[double][:2], after[double][2:]
    assert projected(old, pair) == words(2)
    assert projected(new, fresh) == words(6)
    contexts, table_sizes = context_data
    records = {"pair": pair, "fresh_six": fresh, "unconditional_pair": info(words(2)),
               "unconditional_six": info(words(6)), "contexts": {}, "all_old_contexts_by_pair_table": table_sizes}
    for key, pins in contexts.items():
        a = projected(old, pair, pins)
        b = projected(new, fresh, pins)
        assert (a, b) == {0: (NE, words(6, (0, 2, 4, 6))),
                          1: (EQ, words(6, (0, 1, 3, 5, 6))),
                          "possible": (words(2), words(6))}[key]
        split_tables = []
        for original in pair:
            new_name = 1 + max(n for k in new for n in k)
            broken = tuple(new_name if n == original else n for n in after[double])
            omitted = tuple(broken if label == double else row for label, row in after.items())
            freed = projected(omitted, fresh, pins)
            assert freed == words(6)
            split_tables.append({"split": original, "allowed": len(freed), "K1_K2_K3": knotlab(freed)})
        expected = (False, True, True) if key == "possible" else (True, True, True)
        assert knotlab(a) == knotlab(b) == expected
        records["contexts"][key] = {"pinned_names": sorted(pins), "ones": sorted(n for n, x in pins.items() if x),
                                    "pair_read": info(a), "six_read": info(b), "split_identity": split_tables}
    return records


def pair_activity(tape, pair, alternative):
    menus = tape.menus()
    assert all(menus.values())
    a, b = pair
    assert a in menus[b] and b in menus[a]
    eligible = len(menus)
    ordered_law = (Fraction(1, len(menus[a])) + Fraction(1, len(menus[b]))) / eligible
    if alternative:
        u, v = alternative
        assert v in menus[u] and set(pair).isdisjoint(alternative)
        # Independently attempt the other physical write on the actual list.
        dd = Diagram()
        prev = tape.diagram.copy_to(tape.state, dd)
        new = tuple(range(max(tape.seen) + 1, max(tape.seen) + 7))
        attempt = dd.both(prev, dd.weight((*alternative, *new), WEIGHTS))
        after = dd.hide(dd.hide(attempt, u), v)
        assert after not in (0, 1)
        assert all(dd.hide(after, n) == 1 for n in (tape.live - {u, v}) | set(new))
    return {"partners": {n: menus[n] for n in pair}, "eligible_first_names": eligible,
            "unordered_offers": sum(map(len, menus.values())) // 2, "other_offer": alternative,
            "probability_under_uniform_first_name_then_partner": str(ordered_law)}


def ordered(plan, levels, early, contexts=True):
    tape = Replay(plan.rows["S"])
    data = []
    for start, maker, singles, double in levels:
        for label in start:
            tape.add(label, plan.rows[label])
        watch = plan.rows[double][:2]
        progress = []
        analysis = None
        activity = None
        order = (double, *singles) if early else (*singles, double)
        for label in order:
            row = plan.rows[label]
            if label == double:
                activity = pair_activity(tape, watch, None if early else plan.rows[singles[-1]][2:4])
                wanted = context_rows(tape, watch, late=not early) if contexts else None
                prior = tape.rows.copy()
                tape.add(label, row)
                if contexts:
                    analysis = conditional(prior, tape.rows, double, wanted)
            else:
                observed = () if early else watch
                menus = tape.menus((*row[:2], *observed))
                assert row[1] in menus[row[0]]
                progress.append({"single_birth": label, "physical_inputs": row[:2],
                                 "actual_input_partner_counts": [len(menus[x]) for x in row[:2]],
                                 "reserved_pair_partner_menus": {n: menus[n] for n in observed}})
                tape.add(label, row)
        if not early:
            assert all(len(step["reserved_pair_partner_menus"][n]) > 1 for n in watch for step in progress)
            assert activity["partners"] == {watch[0]: [watch[1]], watch[1]: [watch[0]]}
        else:
            assert all(len(v) > 1 for v in activity["partners"].values())
        data.append({"maker": maker, "double": double, "order": order, "singles": progress,
                     "double_at_write": activity, "conditional_readings": analysis})
    return tape, {"levels": data, "all_physical_prefixes": tape.stages}


def closure(first, relations):
    out = {first}
    frontier = out.copy()
    while frontier:
        fresh = {v for u, v in relations if u in frontier} - out
        out |= fresh
        frontier = fresh
    return out


def erased(physical):
    """Read seeds, directions and order tests from the unordered incidence alone."""
    rows = tuple(sorted(tuple(sorted(row)) for row in physical))
    sets = tuple(set(row) for row in rows)
    shared = tuple(tuple(len(a & b) if i != j else 0 for j, b in enumerate(sets)) for i, a in enumerate(sets))
    all_indices = range(len(rows))
    full = (1 << len(rows)) - 1

    @cache
    def can_add(older):
        return tuple(x for x in all_indices if not older >> x & 1 and
                     sum(n for i, n in enumerate(shared[x]) if older >> i & 1) == 2)

    def count_orders(requires=None):
        requires = requires or {}

        @cache
        def after(older):
            if older == full:
                return 1
            return sum(after(older | 1 << x) for x in can_add(older) if not requires.get(x, 0) & ~older)

        return [after(1 << s) if not requires.get(s, 0) else 0 for s in all_indices], after

    order_counts, ways = count_orders()
    seeds = {s for s, w in enumerate(order_counts) if w}
    observed = {1 << s for s in seeds}
    todo = list(observed)
    directions = set()
    while todo:
        already = todo.pop()
        for x in can_add(already):
            new = already | 1 << x
            if ways(new):
                directions.update((i, x) for i in all_indices if already >> i & 1 and shared[i][x])
                if new not in observed:
                    todo.append(new)
                    observed.add(new)
    assert seeds
    doubles = {(u, v) for u in all_indices for v in all_indices if shared[u][v] == 2}
    assert closure(min(seeds), doubles) == seeds
    assert all((v, u) not in directions or (u in seeds and v in seeds) for u, v in directions)
    candidates = []
    for x in sorted(set(all_indices) - seeds):
        singles = sorted(v for u, v in directions if u == x and shared[u][v] == 1)
        if len(singles) != 4:
            continue
        for d in (v for u, v in sorted(directions) if u == x and shared[u][v] == 2):
            below = sorted(closure(d, directions) & set(singles))
            singles_first = sum(count_orders({d: sum(1 << s for s in singles)})[0])
            double_first = sum(count_orders(dict.fromkeys(singles, 1 << d))[0])
            assert bool(singles_first) == (not below)
            joined = {(u, v) for u in all_indices for v in all_indices if shared[u][v]} - {(x, d), (d, x)}
            detached = closure(d, joined)
            candidates.append({"maker_row": rows[x], "single_rows": [rows[s] for s in singles],
                               "double_row": rows[d], "single_descendants_of_double": [rows[s] for s in below],
                               "accepted": not below, "orders_with_all_singles_before_double": singles_first,
                               "orders_with_double_before_all_singles": double_first,
                               "double_side_rows_after_two_name_cut": sorted(rows[v] for v in detached)})
    return {"possible_seed_rows": sorted(rows[s] for s in seeds), "orders_with_two_earlier_names": sum(order_counts),
            "prefix_sets_extending_to_an_order": len(observed), "double_candidates": candidates}


def named_erasure(plan, record, seed, expected_seeds=("S", "U")):
    rows = tuple(plan.rows.values())
    rng = random.Random(seed)
    old_names = sorted({n for row in rows for n in row})
    new_names = rng.sample(range(4000, 9000), len(old_names))
    translate = dict(zip(old_names, new_names))
    named_rows = {tuple(sorted(translate[n] for n in row)): label for label, row in plan.rows.items()}
    shuffled = [list(row) for row in named_rows]
    rng.shuffle(shuffled)
    for row in shuffled:
        rng.shuffle(row)
    renamed = erased(shuffled)

    def name_result(out, named):
        def names(sequence):
            return sorted(named[row] for row in sequence)

        candidates = []
        for data in out["double_candidates"]:
            candidates.append({"maker": named[data["maker_row"]], "double": named[data["double_row"]],
                               "singles": names(data["single_rows"]),
                               "excluded_singles": names(data["single_descendants_of_double"]),
                               "accepted": data["accepted"],
                               "orders_singles_first": data["orders_with_all_singles_before_double"],
                               "orders_double_first": data["orders_with_double_before_all_singles"],
                               "double_side": names(data["double_side_rows_after_two_name_cut"])})
        return {"seeds": names(out["possible_seed_rows"]), "compatible_orders": out["orders_with_two_earlier_names"],
                "prefix_sets": out["prefix_sets_extending_to_an_order"],
                "candidates": sorted(candidates, key=lambda x: (x["maker"], x["double"]))}

    named = name_result(record, {tuple(sorted(row)): label for label, row in plan.rows.items()})
    assert named == name_result(renamed, named_rows)
    assert named["seeds"] == sorted(expected_seeds)
    return named | {"renamed_and_shuffled_replay_agrees": True, "permutation_seed": seed}


def checks(pilot):
    plan, levels = fixture(1 if pilot else 2)
    late, late_data = ordered(plan, levels, early=False)
    early, early_data = ordered(plan, levels, early=True)
    assert late.rows == early.rows and late.live == early.live
    dd = Diagram()
    assert early.diagram.copy_to(early.state, dd) == late.diagram.copy_to(late.state, dd)
    positive = named_erasure(plan, erased(plan.rows.values()), 175)
    assert len(positive["candidates"]) == len(levels)
    for candidate in positive["candidates"]:
        assert candidate["accepted"] and candidate["orders_singles_first"] and candidate["orders_double_first"]
    if not pilot:
        first, second = (set(c["double_side"]) for c in positive["candidates"])
        assert second < first
    bad_plan, bad_levels = fixture(1, dependent=True)
    _, bad_tape = ordered(bad_plan, bad_levels, early=True, contexts=False)
    negative = named_erasure(bad_plan, erased(bad_plan.rows.values()), 227)
    candidate, = negative["candidates"]
    assert candidate["excluded_singles"] == ["L1.1", "L1.4"] and not candidate["accepted"]
    assert candidate["orders_singles_first"] == 0 and candidate["orders_double_first"] > 0
    assert len(candidate["double_side"]) == len(bad_plan.rows)
    data = {"late_order": late_data, "early_order": early_data, "positive_erased": positive,
            "same_final_physical_roster_and_allowed_exterior": True, "negative_erased": negative,
            "negative_order": bad_tape, "positive_roster": plan.rows, "negative_roster": bad_plan.rows}
    if not pilot:
        extension = Plan()
        extension.rows = plan.rows.copy()
        extension.last = plan.last
        extension.add("SeedExtension", (6, 7))
        late_data["all_physical_prefixes"] = late.stages.copy()
        late.add("SeedExtension", extension.rows["SeedExtension"])
        extended = named_erasure(extension, erased(extension.rows.values()), 311, ("S", "U", "SeedExtension"))
        assert len(extended["candidates"]) == len(positive["candidates"])
        for initial, later in zip(positive["candidates"], extended["candidates"]):
            assert all(initial[key] == later[key] for key in ("maker", "double", "accepted", "double_side"))
        data["older_seed_component_extension"] = {"added_row": extension.rows["SeedExtension"],
                                                  "added_prefix": late.stages[-1], "erased": extended}
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    options = parser.parse_args()
    print(json.dumps(checks(options.pilot), indent=2))
