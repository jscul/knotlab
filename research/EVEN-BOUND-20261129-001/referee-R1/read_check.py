"""Replay the allowed-state readings and stress the even-count bound."""

import argparse
from collections import Counter, defaultdict
from functools import cache
import gzip
from itertools import combinations, product
import json
from pathlib import Path
import random
import resource
from time import perf_counter

import networkx as nx
import numpy as np
from pysat.solvers import Solver

from knotlab.knots import check_knot
from knotlab.relations import Relation


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent


class Patch:
    def __init__(self, knots):
        self.labels = sorted({v for knot in knots for v in knot})
        self.indices = {v: i for i, v in enumerate(self.labels)}
        self.n = len(self.labels)
        self.knots = {tuple(sorted(self.indices[v] for v in knot)) for knot in knots}
        assert len(self.knots) == len(knots) and all(len(set(knot)) == 3 for knot in self.knots)
        self.holders = defaultdict(list)
        for knot in self.knots:
            for pair in combinations(knot, 2):
                self.holders[pair].append(knot)
        self.graph = nx.from_edgelist(self.holders)
        self.pairs = list(combinations(range(self.n), 2))
        steps = dict(nx.all_pairs_shortest_path_length(self.graph))
        self.steps = [[steps[x][y] for y in range(self.n)] for x in range(self.n)]
        self.diameter = max(map(max, self.steps))

    def shape(self):
        knot_graph = nx.Graph()
        knot_graph.add_nodes_from(self.knots)
        for holders in self.holders.values():
            knot_graph.add_edges_from(combinations(holders, 2))
        on, off = {}, {}
        grouped = True
        for v in range(self.n):
            link = nx.from_edgelist(tuple(x for x in knot if x != v) for knot in self.knots if v in knot)
            degrees = Counter(d for _, d in link.degree)
            count = link.number_of_edges()
            if degrees == {2: len(link)}:
                off[v] = count
            else:
                on[v] = count
                grouped &= degrees[1] == 2 and degrees[2] == len(link) - 2
            grouped &= nx.is_connected(link)
        euler = self.n - len(self.holders) + len(self.knots)
        connected = nx.is_connected(knot_graph)
        multiplicity = max(map(len, self.holders.values())) <= 2
        selvage = nx.from_edgelist(pair for pair, holders in self.holders.items() if len(holders) == 1)
        one_selvage = (
            len(selvage) > 0 and nx.is_connected(selvage) and all(degree == 2 for _, degree in selvage.degree)
        )
        even = all(count >= 6 and count % 2 == 0 for count in off.values())
        return {
            "knots": len(self.knots), "distinctions": self.n, "euler count": euler,
            "connected through pairs": connected, "pairs in at most two knots": multiplicity,
            "one group at each distinction": grouped, "one selvage": one_selvage,
            "counts off the selvage": sorted(off.values()), "counts on the selvage": sorted(on.values()),
            "patch": connected and multiplicity and grouped and euler == 1 and one_selvage,
            "even patch": connected and multiplicity and grouped and euler == 1 and even,
            "off": off,
        }

    def clauses(self):
        for knot in sorted(self.knots):
            yield tuple(v + 1 for v in knot)
            yield tuple(-v - 1 for v in knot)


@cache
def value_masks(n):
    length = 1 << n
    full = (1 << length) - 1
    columns = []
    for v in range(n):
        run = 1 << v
        one = ((1 << run) - 1) << run
        width = 2 * run
        while width < length:
            one |= one << width
            width *= 2
        columns.append((full ^ one, one))
    return tuple(columns)


def covers(masks, columns, start, current):
    if not current:
        return False
    if start == len(columns):
        return True
    zero, one = masks[columns[start]]
    return covers(masks, columns, start + 1, current & zero) and covers(
        masks, columns, start + 1, current & one
    )


class TruthTable:
    """Each bit position represents one full Boolean assignment."""

    def __init__(self, patch):
        self.masks = value_masks(patch.n)
        self.allowed = self.masks[0][0] | self.masks[0][1]
        for a, b, c in patch.knots:
            self.allowed &= (self.masks[a][1] ^ self.masks[b][1]) | (self.masks[b][1] ^ self.masks[c][1])
        if patch.n >= 12:
            raw = self.allowed.to_bytes((1 << patch.n) // 8, "little")
            rows = np.flatnonzero(np.unpackbits(np.frombuffer(raw, dtype=np.uint8), bitorder="little"))
            self.allowed = (1 << len(rows)) - 1
            packed = (np.packbits((rows >> v) & 1, bitorder="little") for v in range(patch.n))
            ones = (int.from_bytes(bits.tobytes(), "little") for bits in packed)
            self.masks = tuple((self.allowed ^ one, one) for one in ones)
        self.decision_calls = 0

    def free(self, carrier):
        # Global complementation supplies the other half of the projection.
        mask = self.allowed & self.masks[carrier[0]][0] if carrier else self.allowed
        return covers(self.masks, carrier, 1 if carrier else 0, mask)

    def extends(self, carrier, values):
        states = self.allowed
        for v, value in zip(carrier, values):
            states &= self.masks[v][value]
        return bool(states)

    def __enter__(self):
        return self

    def __exit__(self, *ignored):
        return False


class SatProjection:
    """Exact CNF projection with bit masks of verified completions as positive certificates."""

    def __init__(self, patch):
        self.solver = Solver(name="minicard", bootstrap_with=patch.clauses())
        self.n = patch.n
        self.masks = [(0, 0) for _ in range(self.n)]
        self.models = set()
        self.decision_calls = 0
        self.allowed = self.solver.solve()
        if self.allowed:
            self.remember(self.solver.get_model())
            rng = random.Random(409 + patch.n)
            variables = list(range(1, self.n + 1))
            for _ in range(160):
                rng.shuffle(variables)
                fixed = [v if rng.getrandbits(1) else -v for v in variables[:max(3, self.n // 5)]]
                self.solver.set_phases([v if rng.getrandbits(1) else -v for v in variables])
                if self.solver.solve(assumptions=fixed):
                    self.remember(self.solver.get_model())

    def remember(self, model):
        values = tuple(literal > 0 for literal in model[:self.n])
        if values[0]:
            values = tuple(not b for b in values)
        if values in self.models or len(self.models) >= 384:
            return
        bit = 1 << (2 * len(self.models))
        self.models.add(values)
        self.masks = [
            (zero | (bit << value), one | (bit << (not value)))
            for (zero, one), value in zip(self.masks, values)
        ]

    def extends(self, carrier, values):
        self.decision_calls += 1
        assumptions = [v + 1 if b else -v - 1 for v, b in zip(carrier, values)]
        extends = self.solver.solve(assumptions=assumptions)
        if extends:
            self.remember(self.solver.get_model())
        return extends

    def fill_missing(self, carrier, values, current):
        i = len(values)
        if i == len(carrier):
            return bool(current) or self.extends(carrier, values)
        zero, one = self.masks[carrier[i]]
        return self.fill_missing(carrier, values + (0,), current & zero) and self.fill_missing(
            carrier, values + (1,), current & one
        )

    def free(self, carrier):
        if not carrier:
            return self.allowed
        mask = self.masks[carrier[0]][0]
        return covers(self.masks, carrier, 1, mask) or self.fill_missing(carrier, (0,), mask)

    def __enter__(self):
        return self

    def __exit__(self, *ignored):
        self.solver.delete()


def three_classes(patch):
    def literal(node, c):
        return 3 * node + c + 1

    clauses = [[literal(v, c) for c in range(3)] for v in range(patch.n)]
    clauses += [[-literal(v, a), -literal(v, b)] for v in range(patch.n) for a, b in combinations(range(3), 2)]
    clauses += [[-literal(u, c), -literal(v, c)] for u, v in patch.holders for c in range(3)]
    clauses += [[literal(v, c)] for c, v in enumerate(min(patch.knots))]
    with Solver(name="minicard", bootstrap_with=clauses) as solver:
        if solver.solve():
            colors = [None] * patch.n
            for assignment in solver.get_model():
                if assignment > 0:
                    v, color = divmod(assignment - 1, 3)
                    colors[v] = color
            return colors
        return None


def directed_weights(patch, classes):
    directed = nx.DiGraph()
    for u, v in patch.holders:
        forward = (classes[v] - classes[u]) % 3 == 1
        directed.add_edge(u, v, weight=1 if forward else 2)
        directed.add_edge(v, u, weight=2 if forward else 1)
    return nx.floyd_warshall_numpy(directed, nodelist=range(patch.n)).astype(int).tolist()


def lemma_checks(patch, classes, weights):
    cliques = nx.enumerate_all_cliques(patch.graph)
    triples = set()
    no_four = True
    for clique in cliques:
        if len(clique) == 3:
            triples.add(tuple(sorted(clique)))
        if len(clique) == 4:
            no_four = False
            break
    steps = np.array(patch.steps)
    convex = True
    for u, v in patch.pairs:
        if steps[u, v] < 2:
            continue
        between = steps[u, :] + steps[v, :] == steps[u, v]
        between[u] = between[v] = False
        limits = np.maximum(steps[:, u], steps[:, v])
        if np.any(steps[:, between] > limits[:, None]):
            convex = False
            break
    triangle = True
    for u, v in patch.holders:
        same = steps[:, u] == steps[:, v]
        if np.any(same):
            neighbors = sorted(patch.graph[u].keys() & patch.graph[v].keys())
            triangle &= bool(np.all(np.any(steps[same][:, neighbors] == steps[same, u, None] - 1, axis=1)))
    return {
        "flag (B)": triples == patch.knots,
        "no four pairwise co-knotted (B)": no_four,
        "three classes (C)": classes is not None,
        "no level knot (5)": all(np.all((steps[:, a] != steps[:, b]) | (steps[:, b] != steps[:, c]))
                                 for a, b, c in patch.knots),
        "balls convex (cited, 5)": convex,
        "triangle condition (cited, 5)": triangle,
        "D + D = 3 steps (6)": (
            None if weights is None else all(weights[u][v] + weights[v][u] == 3 * steps[u][v] for u, v in patch.pairs)
        ),
    }


def short_cycle(carrier, weights):
    cutoff = 3 * (len(carrier) - 2)
    outgoing = {u: min(weights[u][v] for v in carrier if u != v) for u in carrier}
    budget = sum(outgoing.values())
    if budget > cutoff:
        return False
    root = carrier[0]

    def walk(tail, remaining, paid, lower_bound):
        if not remaining:
            return paid + weights[tail][root] <= cutoff
        new_bound = lower_bound - outgoing[tail]
        return any(
            paid + weights[tail][next_v] + new_bound <= cutoff
            and walk(next_v, remaining[:i] + remaining[i + 1:], paid + weights[tail][next_v], new_bound)
            for i, next_v in enumerate(remaining)
        )

    return walk(root, carrier[1:], 0, budget)


def single_deletions(carrier):
    for i in range(len(carrier)):
        yield carrier[:i] + carrier[i + 1:]


def sample_criterion(patch, projection, weights, seed):
    rng = random.Random(seed)

    @cache
    def cycle(carrier):
        return short_cycle(carrier, weights)

    counts = Counter()
    discrepancies = []
    for size in range(1, min(patch.n, 7) + 1):
        carriers = {tuple(sorted(rng.sample(range(patch.n), size))) for _ in range(48)}
        if size >= 3:
            knots = sorted(patch.knots)
            for _ in range(48):
                knot = rng.choice(knots)
                others = [v for v in range(patch.n) if v not in knot]
                carriers.add(tuple(sorted((*knot, *rng.sample(others, size - 3)))))
        counts[size] = len(carriers)
        for carrier in sorted(carriers):
            by_cycle = any(cycle(sub) for k in range(3, size + 1) for sub in combinations(carrier, k))
            constrained = not projection.free(carrier)
            if by_cycle != constrained:
                discrepancies.append({"carrier": [patch.labels[v] for v in carrier], "cycle": by_cycle,
                                      "constrained": constrained})
    return {"sets by size": counts, "disagreement count": len(discrepancies), "disagreements": discrepancies}


def control_projection(projection, carrier):
    names = tuple(str(v) for v in carrier)
    relation = Relation(names, frozenset(state for state in product((False, True), repeat=len(carrier))
                                         if projection.extends(carrier, state)))
    outcome = check_knot(relation, names[:-1], names[-1])
    return {
        "K1": outcome.binding, "K2": outcome.loss_on_erasure, "K3": outcome.coexistence,
        "allowed": ["".join(str(int(b)) for b in row) for row in sorted(relation.rows)],
    }


def scan(patch, projection, max_steps=None, extra_carriers=()):
    """Read all admissible carriers up to the chosen step count, with full K1–K3."""
    steps = patch.steps
    max_steps = min(patch.diameter, max_steps) if max_steps is not None else patch.diameter
    constrained = set()
    shortcuts = {}
    tested = Counter()
    candidates = Counter()
    pruned = Counter()
    faithful = bool(projection.allowed)

    def read_carrier(carrier, pairs):
        size = len(carrier)
        candidates[size] += 1
        parts = tuple(single_deletions(carrier))
        if size >= 4 and (any(part in constrained for part in parts)
                          or (size > 4 and any(triple in patch.knots for triple in combinations(carrier, 3)))):
            pruned[size] += 1
            return
        tested[size] += 1
        if projection.free(carrier):
            return
        constrained.add(carrier)
        if pairs and projection.allowed and all(part not in constrained and projection.free(part) for part in parts):
            for pair in pairs:
                shortcuts.setdefault(pair, carrier)

    for size in range(1, min(patch.n, max(3, max_steps + 1)) + 1):
        if size <= 3:
            for carrier in combinations(range(patch.n), size):
                pairs = [pair for pair in combinations(carrier, 2) if size - 1 <= steps[pair[0]][pair[1]] <= max_steps]
                read_carrier(carrier, pairs)
                if carrier in constrained and carrier not in patch.knots:
                    faithful = False
            continue
        local_pairs = tuple(combinations(range(size), 2))
        for carrier in combinations(range(patch.n), size):
            pairs = [(carrier[i], carrier[j]) for i, j in local_pairs
                     if size - 1 <= steps[carrier[i]][carrier[j]] <= max_steps]
            if pairs:
                read_carrier(carrier, pairs)

    larger_shortcuts = {}
    for carrier in extra_carriers:
        if (not any(triple in patch.knots for triple in combinations(carrier, 3))
                and all(part not in constrained for part in single_deletions(carrier))
                and not projection.free(carrier)
                and projection.allowed
                and all(projection.free(part) for part in single_deletions(carrier))):
            for u, v in combinations(carrier, 2):
                if steps[u][v] >= len(carrier) - 1:
                    larger_shortcuts.setdefault((u, v), carrier)

    def witnesses(found):
        return [
            {"pair": [patch.labels[v] for v in pair], "steps": steps[pair[0]][pair[1]],
             "bond": [patch.labels[v] for v in carrier]}
            for pair, carrier in sorted(found.items())
        ]

    return {
        "faithful": faithful, "states": projection.allowed.bit_count() if isinstance(projection, TruthTable) else None,
        "complete through steps apart": max_steps,
        "pairs by steps apart": dict(sorted(Counter(steps[u][v] for u, v in patch.pairs if steps[u][v] <= max_steps).items())),
        "eligible carriers by size": dict(sorted(candidates.items())),
        "read carriers by size": dict(sorted(tested.items())),
        "carriers ruled out by K2 without projection": dict(sorted(pruned.items())),
        "shortcuts": witnesses(shortcuts),
        "extra carriers sampled by size": dict(sorted(Counter(map(len, extra_carriers)).items())),
        "extra carrier shortcuts": witnesses(larger_shortcuts),
        "SAT calls for projections": projection.decision_calls,
    }


def load_archive(filename):
    with gzip.open(ARCHIVE / filename, "rt") as source:
        return json.load(source)


def wheel(count):
    return [(0, 1 + j, 1 + ((j + 1) % count)) for j in range(count)]


def add_knots_at(knots, focus, anchor, how_many):
    new_labels = []
    for _ in range(how_many):
        new = max(v for knot in knots for v in knot) + 1
        knots.append((focus, anchor, new))
        new_labels.append(new)
        anchor = new
    return new_labels


def close_distinction(knots, focus, target):
    current = Patch(knots)
    idx = current.indices[focus]
    endpoints = [next(v for v in pair if v != idx) for pair, holders in current.holders.items()
                 if idx in pair and len(holders) == 1]
    assert len(endpoints) == 2
    end_a, end_b = sorted(current.labels[v] for v in endpoints)
    count = sum(focus in knot for knot in knots)
    new_labels = add_knots_at(knots, focus, end_a, target - count - 1)
    assert new_labels
    knots.append((focus, new_labels[-1], end_b))
    return new_labels


def triple_closing_counts(counts):
    knots = wheel(counts[0])
    close_distinction(knots, 1, counts[1])
    close_distinction(knots, 2, counts[2])
    return knots


def high_selvage_counts(counts):
    knots = wheel(counts[0])
    add_knots_at(knots, 1, counts[0], counts[1] - 2)
    add_knots_at(knots, 2, 3, counts[2] - 2)
    return knots


def mixed_counts(counts):
    knots = triple_closing_counts(counts[:3])
    added = counts[3] - sum(3 in knot for knot in knots)
    add_knots_at(knots, 3, 4, added)
    return knots


def successive_closings(counts):
    knots = wheel(counts[0])
    focus = 1
    for target in counts[1:]:
        new = close_distinction(knots, focus, target)
        focus = new[len(new) // 2]
    return knots


def sample_far_carriers(patch, complete_through, seed):
    rng = random.Random(seed)
    by_steps = defaultdict(list)
    for u, v in patch.pairs:
        if patch.steps[u][v] > complete_through:
            by_steps[patch.steps[u][v]].append((u, v))
    carriers = set()
    sample_sizes = Counter()
    for steps, pairs in sorted(by_steps.items()):
        for u, v in rng.sample(pairs, min(12, len(pairs))):
            sample_sizes[steps] += 1
            remaining = tuple(w for w in range(patch.n) if w not in (u, v))
            path = tuple(w for w in nx.shortest_path(patch.graph, u, v) if w not in (u, v))
            for size in range(3, steps + 2):
                carriers.add(tuple(sorted((*rng.sample(path, size - 2), u, v))))
                for _ in range(12):
                    carriers.add(tuple(sorted((*rng.sample(remaining, size - 2), u, v))))
    return tuple(sorted(carriers, key=lambda carrier: (len(carrier), carrier))), dict(sample_sizes)


def control_readings():
    controls = [
        ("single closed count of three", [(0, 1, 2), (0, 1, 3), (0, 2, 4), (1, 2, 3)], (1, 4), (1, 3, 4)),
        ("section 6 count of four", [(0, 1, 2), (0, 1, 3), (0, 2, 4), (0, 3, 4), (1, 2, 5), (3, 4, 6)],
         (5, 6), (1, 3, 5, 6)),
        ("single closed count of five", [(0, 1, 2), (0, 1, 3), (0, 2, 4), (1, 2, 5), (0, 3, 6), (3, 6, 7), (0, 4, 6)],
         (5, 7), (0, 4, 5, 7)),
        ("section 6 count of seven", [(0, 1, 2), (0, 1, 3), (0, 2, 4), (0, 3, 6), (0, 4, 7), (0, 6, 8),
                                     (0, 7, 8), (1, 2, 5), (3, 6, 9), (4, 7, 10)],
         (9, 10), (0, 5, 8, 9, 10)),
    ]
    results = {}
    for name, knots, pair, carrier in controls:
        patch = Patch(knots)
        direct, sat = TruthTable(patch), SatProjection(patch)
        with sat:
            measurement = scan(patch, direct)
            sat_measurement = scan(patch, sat)
            report = control_projection(direct, carrier)
            negative_free = control_projection(direct, carrier[:-1]) if len(carrier) > 3 else None
        assert measurement["shortcuts"] == sat_measurement["shortcuts"]
        assert measurement["faithful"] == sat_measurement["faithful"]
        assert all(report[k] for k in ("K1", "K2", "K3"))
        if negative_free:
            assert not negative_free["K1"] and negative_free["K2"] and negative_free["K3"]
        assert set(pair) <= set(carrier) and len(carrier) <= patch.steps[pair[0]][pair[1]] + 1
        classes = three_classes(patch)
        weights = directed_weights(patch, classes) if classes is not None else None
        results[name] = {
            "knots": knots, "shape": patch.shape(), "selected pair": pair, "selected carrier": carrier,
            "steps apart": patch.steps[pair[0]][pair[1]], "selected projection": report,
            "proper carrier projection": negative_free, "reading": measurement,
            "lemmas": lemma_checks(patch, classes, weights),
        }
    for count in (4, 6, 7, 8):
        patch = Patch(wheel(count))
        measurement = scan(patch, TruthTable(patch))
        results[f"unextended count of {count}"] = {"shape": patch.shape(), "reading": measurement}
        assert not measurement["shortcuts"]

    # Read the earlier kept-ruler witness as listed in its README.
    earlier = [(3, 4, 5), (4, 5, 8), (4, 8, 12), (5, 8, 10), (8, 10, 13),
               (8, 12, 18), (8, 13, 14), (8, 14, 18), (12, 18, 25), (13, 14, 15)]
    renaming = (8, 18, 12, 14, 4, 25, 13, 5, 10, 15, 3)
    seven = results["section 6 count of seven"]
    assert {tuple(sorted(renaming[v] for v in knot)) for knot in seven["knots"]} == set(earlier)
    assert {renaming[v] for v in seven["selected pair"]} == {3, 15}
    assert {renaming[v] for v in seven["selected carrier"]} == {3, 8, 10, 15, 25}
    results["earlier count-seven witness"] = {
        "record": "research/KEPT-RULER-20261128-001/README.md",
        "knots": earlier, "renaming by section 6 distinction": renaming,
        "witness pair after renaming": sorted(renaming[v] for v in seven["selected pair"]),
        "witness carrier after renaming": sorted(renaming[v] for v in seven["selected carrier"]),
    }

    patch = Patch(controls[1][1])
    non_bond = control_projection(TruthTable(patch), (0, 1, 2, 5))
    assert non_bond["K1"] and not non_bond["K2"] and non_bond["K3"]
    results["constrained non-bond contains a native knot"] = non_bond

    count_comparison = {}
    for count, knots in ((6, wheel(6) + [(1, 2, 7), (3, 4, 8)]), (8, wheel(8))):
        patch = Patch(knots)
        projection = TruthTable(patch)
        recovered = [carrier for carrier in combinations(range(patch.n), 3) if not projection.free(carrier)]
        assert set(recovered) == patch.knots
        reading = scan(patch, projection)
        assert reading["faithful"] and not reading["shortcuts"]
        count_comparison[count] = {
            "knots": knots, "shape": patch.shape(), "counts off the selvage recovered from the relation":
                Patch(recovered).shape()["counts off the selvage"], "reading": reading,
        }
    results["same number of knots and distinctions, different counts read from the relation"] = count_comparison
    return results


def compare_frozen_sample(data, smoke):
    selection = []
    rng = random.Random(271032)
    for population in ("even", "seeded", "general"):
        by_knots = defaultdict(list)
        for record in data[population]:
            by_knots[len(record["T"])].append(record)
        for size, group in sorted(by_knots.items()):
            selection += [(population, record) for record in rng.sample(group, min(len(group), 1 if smoke else 8))]
    summary = {}
    for population, record in selection:
        totals = summary.setdefault(population, {
            "patches": 0, "patches by knots": Counter(), "pairs by steps apart": Counter(),
            "shape matches": 0, "shortcut pair lists match": 0, "shortcuts": 0,
            "archived bond witnesses directly checked": 0,
            "allowed-state counts match": 0, "faithfulness flags match": 0, "lemma flags match": Counter(),
            "disagreements": [],
        })
        patch = Patch(record["T"])
        shape = patch.shape()
        projection = TruthTable(patch)
        reading = scan(patch, projection)
        totals["patches"] += 1
        totals["patches by knots"][shape["knots"]] += 1
        totals["pairs by steps apart"].update(reading["pairs by steps apart"])
        totals["shortcuts"] += len(reading["shortcuts"])
        checks = {
            "shape matches": all(shape[name] == expected for name, expected in record["shape"].items()),
            "shortcut pair lists match": {tuple(row["pair"]) for row in reading["shortcuts"]} == {
                (row["x"], row["y"]) for row in record["shortcuts"]
            },
        }
        for row in record["shortcuts"]:
            carrier = tuple(sorted(patch.indices[v] for v in row["bond"]))
            u, v = [patch.indices[row[key]] for key in ("x", "y")]
            witness_valid = (
                u in carrier and v in carrier and len(carrier) - 1 <= row["steps"] == patch.steps[u][v]
                and projection.allowed and not projection.free(carrier)
                and all(projection.free(part) for part in single_deletions(carrier))
            )
            if witness_valid:
                totals["archived bond witnesses directly checked"] += 1
            else:
                totals["disagreements"].append({"check": "archived bond witness", "knots": record["T"], "row": row})
        if "states" in record:
            checks["allowed-state counts match"] = reading["states"] == record["states"]
            checks["faithfulness flags match"] = reading["faithful"] == record["faithful"]
            classes = three_classes(patch)
            weights = directed_weights(patch, classes) if classes is not None else None
            lemmas = lemma_checks(patch, classes, weights)
            totals["lemma flags match"].update(name for name in lemmas if lemmas[name] == record["lemmas"][name])
            checks.update({name: actual == record["lemmas"][name] for name, actual in lemmas.items()})
        for name, matched in checks.items():
            if matched and name in totals:
                totals[name] += 1
            elif not matched:
                totals["disagreements"].append({"check": name, "knots": record["T"]})
    return summary


def larger_checks(smoke):
    cases = []
    for counts in ((8, 10, 12), (12, 14, 16), (16, 18, 20), (20, 24, 28)):
        cases.append(("three pairwise co-knotted closed distinctions", counts, triple_closing_counts(counts), None))
    for counts in ((10, 15, 21), (16, 24, 33), (18, 28, 40)):
        cases.append(("two co-knotted selvage distinctions after a closing", counts, high_selvage_counts(counts), None))
    counts = (12, 14, 16, 22)
    cases.append(("three pairwise co-knotted closed distinctions with a high selvage count",
                  counts, mixed_counts(counts), None))
    for counts, through in (((8, 10, 12, 14, 16, 18), 3), ((12, 14, 16, 18, 20, 22, 24, 26, 28, 30), 2)):
        cases.append(("successive closings at co-knotted distinctions", counts, successive_closings(counts), through))
    result = []
    if smoke:
        cases = [cases[0], cases[4], cases[-3], cases[-2]]
    for i, (family, counts, knots, through) in enumerate(cases):
        t0 = perf_counter()
        patch = Patch(knots)
        shape = patch.shape()
        assert shape["patch"] and shape["even patch"]
        classes = three_classes(patch)
        weights = directed_weights(patch, classes) if classes is not None else None
        extra, pair_sample = sample_far_carriers(patch, through or patch.diameter, 12342 + i)
        with SatProjection(patch) as projection:
            reading = scan(patch, projection, through, extra)
            criterion = sample_criterion(patch, projection, weights, 8512 + i) if weights is not None else None
        off = sorted(shape["off"])
        result.append({
            "family": family, "target counts": counts, "knots": knots, "shape": shape,
            "largest steps apart": patch.diameter,
            "all pairs by steps apart": dict(sorted(Counter(patch.steps[u][v] for u, v in patch.pairs).items())),
            "co-knotted closed counts": [[shape["off"][u], shape["off"][v]]
                                         for u, v in combinations(off, 2) if patch.graph.has_edge(u, v)],
            "lemmas": lemma_checks(patch, classes, weights), "reading": reading,
            "pairs selected for additional carrier sampling by steps apart": pair_sample,
            "Proposition 3": criterion,
            "seconds": round(perf_counter() - t0, 3),
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("controls", "sample", "larger"))
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    t0 = perf_counter()
    stages = ("controls", "sample", "larger")
    if args.only:
        stages = (args.only,)
    data = load_archive("patches.json.gz") if "sample" in stages else None
    out = {
        "command": "ulimit -v 2100000\n"
                   "OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tools .venv/bin/python -B "
                   "research/EVEN-BOUND-20261129-001/referee-R1/read_check.py",
        "weighting": {
            "readings": "One per unordered pair per patch. Carriers are counted once per patch.",
            "sample": "Up to eight archive records drawn without replacement from each population and knot count, "
                      "using seed 271032 in sorted size order.",
            "criterion": "On each new construction, 48 draws at each size from one to seven. Sizes three to "
                         "seven also have 48 draws by choosing a native knot and filling remaining places uniformly. "
                         "Each distinct carrier gets one vote per patch.",
            "larger": "One per specified construction. The last two constructions use all carriers through their "
                      "reported step thresholds, then sample carrier sets at up to twelve distinct pairs at each "
                      "larger step count. For each pair and candidate size, draw one set of members along a shortest "
                      "path and twelve sets of unrestricted other members, discarding repeated sets.",
        },
    }
    functions = {"controls": control_readings, "sample": lambda: compare_frozen_sample(data, args.smoke),
                 "larger": lambda: larger_checks(args.smoke)}
    stage_times = {}
    for stage in stages:
        start = perf_counter()
        out[stage] = functions[stage]()
        stage_times[stage] = round(perf_counter() - start, 3)
        print(f"{stage}: {stage_times[stage]} s", flush=True)
    out["seconds by stage"] = stage_times
    out["total seconds"] = round(perf_counter() - t0, 3)
    out["peak memory (KiB)"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if args.only or args.smoke:
        print(json.dumps(out, indent=2))
    else:
        (HERE / "reading_counts.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
