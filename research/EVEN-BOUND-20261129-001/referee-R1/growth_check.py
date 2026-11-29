"""Replay the frozen growth and check the gates from archived knots.

The growth replay uses pair multiplicities and projected allowed states. It
imports no study code. The final knots and aggregate refusal counts are
archived. The order of accepted knots and the individual proposals are rebuilt.
"""

import argparse
from collections import Counter, defaultdict, deque
import gzip
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from math import comb
from pathlib import Path
from random import Random
import resource
import sys
from time import monotonic

from knotlab.knots import check_knot
from knotlab.relations import Relation
from pysat.solvers import Glucose3


STUDY = Path(__file__).resolve().parents[1]
FIRST_KNOT = (0, 1, 2)
GROWTH_CAP = 80
REJECTION_CAP = 400
FREE_GROWTH_BIASES = (0.3, 0.6, 0.9)
DISC_RULE_INDEX = 2
FREE_GROWTH_SEED_BASE = 20261115
TARGET_COUNTS = (6, 8, 10, 12)
BITS = {width: tuple(product((0, 1), repeat=width)) for width in range(1, 6)}
WHEEL_MASK = "knots given a new knot on their pair without the closed distinction"


def read_archive(name):
    with gzip.open(STUDY / f"{name}.json.gz", "rt") as stream:
        return json.load(stream)


def ordered_pair(a, b):
    return (a, b) if a < b else (b, a)


def even_count(count):
    return count >= 6 and count % 2 == 0


def connected(adj):
    if not adj:
        return False
    root = next(iter(adj))
    seen, pending = {root}, [root]
    while pending:
        for other in adj[pending.pop()] - seen:
            seen.add(other)
            pending.append(other)
    return len(seen) == len(adj)


class Pattern:
    def __init__(self, knots):
        self.knots = tuple(tuple(sorted(knot)) for knot in knots)
        self.knot_set = set(self.knots)
        self.at = defaultdict(list)
        self.by_pair = defaultdict(list)
        for knot in self.knots:
            for v in knot:
                self.at[v].append(knot)
            for pair in combinations(knot, 2):
                self.by_pair[pair].append(knot)
        self.names = tuple(sorted(self.at))
        self.selvage = [pair for pair, uses in self.by_pair.items() if len(uses) == 1]

    def shape(self):
        shared = {knot: set() for knot in self.knots}
        for uses in self.by_pair.values():
            for first, second in combinations(uses, 2):
                shared[first].add(second)
                shared[second].add(first)
        one_group = True
        closed, open_ = [], []
        for v, knots in self.at.items():
            link = defaultdict(set)
            for knot in knots:
                a, b = (u for u in knot if u != v)
                link[a].add(b)
                link[b].add(a)
            valences = Counter(map(len, link.values()))
            cycle = set(valences) == {2}
            path = valences[1] == 2 and set(valences) <= {1, 2}
            one_group &= (cycle or path) and connected(link)
            (closed if cycle else open_).append(len(knots))
        euler = len(self.at) - len(self.by_pair) + len(self.knots)
        through_pairs = len(self.knot_set) == len(self.knots) and connected(shared)
        at_most_two = all(len(uses) <= 2 for uses in self.by_pair.values())
        return {
            "distinctions": len(self.at), "knots": len(self.knots), "euler count": euler,
            "connected through pairs": through_pairs, "pairs in at most two knots": at_most_two,
            "one group at each distinction": one_group, "counts off the selvage": sorted(closed),
            "counts on the selvage": sorted(open_), "even patch": (
                through_pairs and at_most_two and one_group and euler == 1 and all(map(even_count, closed))
            ),
        }

    def pair_steps(self):
        adjacent = defaultdict(set)
        for a, b in self.by_pair:
            adjacent[a].add(b)
            adjacent[b].add(a)
        steps = {}
        for v in self.names:
            found, pending = {v: 0}, deque([v])
            while pending:
                u = pending.popleft()
                for w in adjacent[u] - found.keys():
                    found[w] = found[u] + 1
                    pending.append(w)
            steps.update({(v, u): count for u, count in found.items() if v < u})
        return steps

    def signature(self):
        """Least code over rooted ordered knots, using depth-first traversal."""
        opposites = {
            pair: tuple(next(v for v in knot if v not in pair) for knot in uses)
            for pair, uses in self.by_pair.items() if len(uses) == 2
        }

        def rooted_code(root):
            names = {}
            seen, pending, code = set(), [root], []
            while pending:
                a, b, c = pending.pop()
                knot = tuple(sorted((a, b, c)))
                if knot in seen:
                    continue
                seen.add(knot)
                code.append(tuple(sorted(names.setdefault(v, len(names)) for v in (a, b, c))))
                for x, y, z in ((c, a, b), (b, c, a), (a, b, c)):
                    other = opposites.get(ordered_pair(x, y))
                    if other is not None:
                        w = other[1] if other[0] == z else other[0]
                        pending.append((y, x, w))
            return tuple(code)

        return min(rooted_code(root) for knot in self.knots for root in permutations(knot))


class TruthTable:
    """An integer bit set has one bit per joint assignment."""

    def __init__(self, pattern):
        universe = (1 << (1 << len(pattern.names))) - 1
        zero = {v: universe // (1 + (1 << (1 << i))) for i, v in enumerate(pattern.names)}
        one = {v: universe ^ mask for v, mask in zero.items()}
        allowed = universe
        for a, b, c in pattern.knots:
            allowed &= ~(zero[a] & zero[b] & zero[c] | one[a] & one[b] & one[c])
        self.allowed = allowed
        self.values = {v: (zero[v] & allowed, one[v] & allowed) for v in pattern.names}

    def extends(self, variables, row):
        witness = self.allowed
        for v, bit in zip(variables, row):
            witness &= self.values[v][bit]
            if not witness:
                return False
        return bool(witness)


class SatProjections:
    """A satisfying assignment can certify extension. Missing rows go to SAT."""

    def __init__(self, pattern, seed):
        self.names = pattern.names
        self.position = {v: i for i, v in enumerate(self.names, start=1)}
        clauses = []
        for knot in pattern.knots:
            clause = [self.position[v] for v in knot]
            clauses.extend((clause, [-lit for lit in clause]))
        self.solver = Glucose3(bootstrap_with=clauses)
        self.columns = {v: [0, 0] for v in self.names}
        self.state_count = 0
        self.sat_queries = 0
        self.allowed = self.solver.solve()
        if self.allowed:
            self.remember()
            rng = Random(seed)
            for _ in range(72):
                indices = rng.sample(list(self.position.values()), max(1, len(self.names) // 3))
                assumptions = [i if rng.getrandbits(1) else -i for i in indices]
                if self.solver.solve(assumptions=assumptions):
                    self.remember()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.solver.delete()

    def remember(self):
        model = self.solver.get_model()
        state = 1 << (2 * self.state_count)
        for v, i in self.position.items():
            bit = int(model[i - 1] > 0)
            self.columns[v][bit] |= state
            self.columns[v][1 - bit] |= state << 1
        self.state_count += 1

    def extends(self, variables, row):
        witness = -1
        for v, bit in zip(variables, row):
            witness &= self.columns[v][bit]
            if not witness:
                break
        if witness:
            return True
        self.sat_queries += 1
        assumptions = [self.position[v] if bit else -self.position[v] for v, bit in zip(variables, row)]
        if self.solver.solve(assumptions=assumptions):
            self.remember()
            return True
        return False


def free(reader, variables):
    # Complementing the entire state gives the other half of the projection.
    return all(reader.extends(variables, row) for row in BITS[len(variables)] if row[0] == 0)


def faithful(pattern, reader):
    return bool(reader.allowed) and all(free(reader, pair) for pair in combinations(pattern.names, 2)) and all(
        free(reader, triple) for triple in combinations(pattern.names, 3) if triple not in pattern.knot_set
    )


def bond(reader, variables):
    return bool(reader.allowed) and not free(reader, variables) and all(
        free(reader, rest) for rest in combinations(variables, len(variables) - 1)
    )


def contains_knot(pattern, variables):
    return any(triple in pattern.knot_set for triple in combinations(variables, 3))


def faithful_shortcuts(pattern, reader, steps, paired):
    """Test every four- or five-set containing one of the selected pairs."""
    discovered = set()
    examined = 0
    if len(paired) <= 2:
        for a, b in paired:
            others = [v for v in pattern.names if v not in (a, b)]
            for width in range(4, steps[a, b] + 2):
                for extension in combinations(others, width - 2):
                    variables = tuple(sorted((a, b, *extension)))
                    if contains_knot(pattern, variables):
                        continue
                    examined += 1
                    if bond(reader, variables):
                        discovered.add((a, b))
                        break
                if (a, b) in discovered:
                    break
        return discovered, examined
    for width in (4, 5):
        for variables in combinations(pattern.names, width):
            eligible = {pair for pair in combinations(variables, 2)
                        if pair in paired and steps[pair] >= width - 1 and pair not in discovered}
            if eligible and not contains_knot(pattern, variables):
                examined += 1
                if bond(reader, variables):
                    discovered.update(eligible)
    return discovered, examined


def legal_closing(pattern, parents, third):
    """A used third label needs another shared pair to keep its knots together."""
    x, y = parents
    if third in parents or tuple(sorted((x, y, third))) in pattern.knot_set:
        return None
    if third not in pattern.at:
        return []
    xt, yt = (len(pattern.by_pair.get(ordered_pair(v, third), ())) for v in parents)
    if max(xt, yt) > 1 or xt + yt == 0:
        return None
    if xt + yt == 2:
        return [len(pattern.at[v]) + 1 for v in (x, y, third)]
    v = x if xt else y
    return [len(pattern.at[v]) + 1]


def faithful_after_fresh(pattern, x, y):
    """Check a fresh label after a faithful prefix using its old triples.

    Old projections persist. Pin the fresh value to zero by complement
    symmetry. To extend an assignment on two older labels, some parent must
    take one. Old pairs are free, and old triples exclude only uniform rows
    of listed knots. An extra exclusion needs two old labels fixed to one,
    both forming an old knot with each parent separately.
    """
    with_x = {tuple(v for v in knot if v != x) for knot in pattern.at[x] if y not in knot}
    with_y = {tuple(v for v in knot if v != y) for knot in pattern.at[y] if x not in knot}
    return not (with_x & with_y)


def replay_growth(bias, seed):
    bias_offset = 100 * FREE_GROWTH_BIASES.index(bias)
    rng = Random(FREE_GROWTH_SEED_BASE + 1000 * DISC_RULE_INDEX + bias_offset + seed)
    pattern = Pattern([FIRST_KNOT])
    next_label, streak = 3, 0
    stats, closes_kept, closes_refused = Counter(), Counter(), Counter()
    while len(pattern.knots) < GROWTH_CAP and streak < REJECTION_CAP and pattern.selvage:
        streak += 1
        parents = rng.choice(sorted(pattern.selvage))
        existing = rng.random() < bias and next_label > 3
        third = rng.randrange(next_label) if existing else next_label
        stats["proposals choosing from existing labels" if existing else "proposals choosing the next label"] += 1
        stats["proposals repeating a label of the offered pair"] += third in parents
        closing = legal_closing(pattern, parents, third)
        if closing is None:
            stats["refused by the disc rule"] += 1
            continue
        if not all(map(even_count, closing)):
            stats["refused by the count rule"] += 1
            closes_refused.update(closing)
            continue
        knot = tuple(sorted((*parents, third)))
        candidate = Pattern((*pattern.knots, knot))
        next_label = max(next_label, third + 1)
        if third not in pattern.at:
            keep = faithful_after_fresh(pattern, *parents)
            stats["fresh proposals checked for faithfulness"] += 1
        else:
            with SatProjections(candidate, seed=seed + len(candidate.knots)) as reader:
                keep = faithful(candidate, reader)
            stats["closing proposals checked for faithfulness"] += 1
        if not keep:
            stats["refused by faithfulness"] += 1
            continue
        pattern = candidate
        assert pattern.shape()["even patch"], (bias, seed, knot)
        closes_kept.update(closing)
        stats["accepted knots"] += 1
        streak = 0
    with SatProjections(pattern, seed=seed) as reader:
        end_faithful = faithful(pattern, reader)
    return pattern, {
        "bias": bias, "seed": seed, "knots": len(pattern.knots), "faithful at end": end_faithful,
        "unused labels at end": next_label - len(pattern.names),
        "consecutive refusals at end": streak, "closing counts kept": dict(closes_kept),
        "closing counts in proposals refused by the count rule": dict(closes_refused),
        **dict(stats),
    }


def check_grown_equality(pattern, steps):
    """A three-step pair needs a bond of size five to attain the bound."""
    pair = (45, 52)
    assert steps[pair] == 3
    others = [v for v in pattern.names if v not in pair]
    checks = {}
    with SatProjections(pattern, seed=1045) as reader:
        for width in (3, 4, 5):
            counts = Counter({"containing sets": 0, "excluded from K2 by a listed knot": 0,
                              "checked by projection": 0, "bonds found": 0})
            for more in combinations(others, width - 2):
                variables = tuple(sorted((*pair, *more)))
                counts["containing sets"] += 1
                if width > 3 and contains_knot(pattern, variables):
                    counts["excluded from K2 by a listed knot"] += 1
                else:
                    counts["checked by projection"] += 1
                    counts["bonds found"] += bond(reader, variables)
            assert counts["containing sets"] == comb(len(others), width - 2)
            assert counts["bonds found"] == 0
            checks[width] = dict(counts)
        queries = reader.sat_queries
    return {"pair": pair, "steps apart": steps[pair], "sets by width": checks, "SAT queries beyond witnesses": queries}


def proposal_weighting_controls():
    initial = [(0, i, i + 1) for i in range(1, 6)]
    records = []
    for knots in (initial, [*initial, (2, 3, 7)]):
        pattern = Pattern(knots)
        closing = (0, 1, 6)
        proposals = []
        for remaining in closing:
            pair = tuple(v for v in closing if v != remaining)
            if pair in pattern.selvage and legal_closing(pattern, pair, remaining) == [6]:
                proposals.append((pair, remaining))
        assert len(proposals) == 2
        after = Pattern([*knots, closing])
        assert after.shape()["even patch"]
        with SatProjections(after, seed=0) as reader:
            assert faithful(after, reader)
        records.append({"knots": knots, "closing at six": closing, "proposals of that closing": proposals,
                        "existing labels": len(pattern.names), "selvage pairs": len(pattern.selvage),
                        "probability as a multiple of closing bias": f"2/{len(pattern.names) * len(pattern.selvage)}"})
    return records


def grown_gate(archived, smoke):
    expected_settings = list(product((0.6, 0.9), range(20)))
    assert [(row["bias"], row["seed"]) for row in archived] == expected_settings
    records = []
    for saved in (archived[:1] if smoke else archived):
        bias, seed = saved["bias"], saved["seed"]
        pattern, record = replay_growth(bias, seed)
        assert pattern.knot_set == {tuple(knot) for knot in saved["T"]}, (bias, seed, "knots")
        shape = pattern.shape()
        assert shape == saved["shape"] and shape["even patch"]
        assert Counter(shape["counts off the selvage"]) == Counter(record["closing counts kept"])
        for field in ("knots", "faithful at end", "refused by the count rule", "refused by faithfulness",
                      "refused by the disc rule"):
            assert record.get(field, 0) == saved[field], (bias, seed, field)
        assert record["faithful at end"]
        steps = pattern.pair_steps()
        counts = Counter(steps.values())
        record["pairs at three and four steps"] = [counts[3], counts[4]]
        assert record["pairs at three and four steps"] == saved["pairs at three and four steps"]
        if (bias, seed) == (0.6, 0):
            record["three-step pair checked through equality"] = check_grown_equality(pattern, steps)
        # One pair at each depth per run, preferring high counts at the two distinctions.
        selected = []
        for d in (3, 4):
            pair = max((pair for pair, count in steps.items() if count == d), key=lambda p: (
                sum(len(pattern.at[v]) for v in p), min(len(pattern.at[v]) for v in p), tuple(-v for v in p)
            ))
            selected.append(pair)
        with SatProjections(pattern, seed=seed + 500) as reader:
            distinct_shortcuts, examined = faithful_shortcuts(pattern, reader, steps, selected)
        recorded_shortcuts = {ordered_pair(row["x"], row["y"]) for d in ("three", "four")
                              for row in saved[f"shortcuts at {d} steps"]}
        assert distinct_shortcuts == recorded_shortcuts.intersection(selected)
        record.update({"final knots match the archive": True,
                       "largest selvage count": max(shape["counts on the selvage"]),
                       "pairs checked directly at three and four steps": selected,
                       "candidate sets checked directly": examined,
                       "shortcuts found on those pairs": sorted(distinct_shortcuts),
                       "archived shortcuts on all three- and four-step pairs": len(recorded_shortcuts)})
        records.append(record)
    by_bias = {}
    for bias in (0.6, 0.9):
        group = [record for record in records if record["bias"] == bias]
        if not group:
            continue
        kept, refused = Counter(), Counter()
        for record in group:
            kept.update(record["closing counts kept"])
            refused.update(record["closing counts in proposals refused by the count rule"])
        by_bias[bias] = {
            "runs": len(group), "runs at 80 knots": sum(row["knots"] == 80 for row in group),
            "faithful ends": sum(row["faithful at end"] for row in group),
            "pairs at three and four steps": [sum(row["pairs at three and four steps"][i] for row in group)
                                              for i in range(2)],
            "each depth checked directly on this many pairs": len(group),
            "candidate sets checked directly": sum(row["candidate sets checked directly"] for row in group),
            "shortcuts found on those pairs": sum(len(row["shortcuts found on those pairs"]) for row in group),
            "closing counts kept": dict(kept), "closing counts in count refusals": dict(refused),
            **{field: sum(row.get(field, 0) for row in group) for field in (
                "proposals choosing from existing labels", "proposals choosing the next label",
                "proposals repeating a label of the offered pair", "refused by the disc rule", "refused by the count rule",
                "refused by faithfulness", "accepted knots", "fresh proposals checked for faithfulness",
                "closing proposals checked for faithfulness"
            )},
        }
    four_knots = Pattern([(0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5)])
    assert four_knots.shape()["even patch"] and four_knots.pair_steps()[0, 5] == 3
    return {
        "by closing bias": by_bias, "runs": records,
        "same count with different proposal weight": proposal_weighting_controls(),
        "coverage control for the original filter keeping only more than four knots": {
            "even patch": four_knots.knots, "three-step pair": (0, 5),
        },
    }


def replay_seeded(seed, distinction_cap):
    rng = Random(seed)
    pattern = Pattern([FIRST_KNOT])
    focus = None
    counts = Counter()
    for _ in range(400):
        if len(pattern.knots) >= 40:
            break
        neighbors = defaultdict(list)
        for a, b in pattern.selvage:
            neighbors[a].append(b)
            neighbors[b].append(a)
        if focus not in neighbors:
            # The tie break consumes one random number per label in first-seen order.
            focus = max(neighbors, key=lambda v: (len(pattern.at[v]), -rng.random()))
            target = rng.choice(TARGET_COUNTS)
        if len(pattern.names) >= distinction_cap:
            break
        new = len(pattern.names)
        counts["iterations with an offer"] += 1
        if rng.random() < 0.15:
            a, b = rng.choice(sorted(pattern.selvage))
            knot = (a, b, new)
            counts["new distinction on a randomly chosen selvage pair"] += 1
        else:
            around = neighbors[focus]
            closing_count = len(pattern.at[focus]) + 1
            if closing_count == target and ordered_pair(*around) not in pattern.by_pair:
                knot = (focus, *around)
                focus, target = around[0], rng.choice(TARGET_COUNTS)
                counts["closings at the target"] += 1
            elif closing_count > target:
                focus = None
                counts["target abandoned without a knot"] += 1
                continue
            else:
                knot = (focus, rng.choice(around), new)
                counts["new distinction on a focused selvage pair"] += 1
        pattern = Pattern((*pattern.knots, knot))
    return pattern, counts


def seeded_sample(archived, max_census_knots, smoke):
    sizes = ((1000000, 2000, 18), (2000000, 400, 21))
    signatures, retained_seeds = set(), []
    sizes_kept, pairs, closed = Counter(), Counter(), Counter()
    groups = {}
    multiple_including_above_six = 0
    for first, count, cap in sizes:
        headline, steps = Counter(), Counter()
        for seed in range(first, first + (8 if smoke else count)):
            pattern, counts = replay_seeded(seed, cap)
            steps.update(counts)
            headline["seeds generated"] += 1
            assert len(pattern.names) == cap
            assert len(pattern.knots) > max_census_knots
            signature = pattern.signature()
            if signature in signatures:
                headline["duplicates dropped"] += 1
                continue
            signatures.add(signature)
            headline["seeds retained"] += 1
            headline.setdefault("first retained seed", seed)
            retained_seeds.append(seed)
            shape = pattern.shape()
            if not smoke:
                stored = archived[len(retained_seeds) - 1]
                assert pattern.knots == tuple(map(tuple, stored["T"])) and shape == stored["shape"], seed
            assert shape["even patch"]
            sizes_kept[len(pattern.knots)] += 1
            pairs.update(pattern.pair_steps().values())
            degrees = shape["counts off the selvage"]
            closed.update(degrees)
            multiple_including_above_six += len(degrees) >= 2 and max(degrees) > 6
        groups[first] = {"distinction cap": cap, **dict(headline), **dict(steps)}
    if not smoke:
        assert len(retained_seeds) == len(archived)
    return {
        "seed groups": groups, "seed numbers retained in reading order": retained_seeds,
        "kept patches by knot count": dict(sizes_kept), "closed distinctions by count": dict(closed),
        "with at least two closed distinctions and a closed count above six": multiple_including_above_six,
        "pairs by steps apart": dict(pairs),
    }


def unlabelled_triangulations(knots):
    """Burnside's count for the literature's polygon triangulations."""
    n = knots + 2

    def catalan(k):
        return comb(2 * k, k) // (k + 1)

    # Only the two- and three-fold rotations can fix a triangulation.
    half_turns = (n // 2) * catalan(n // 2 - 1) if n % 2 == 0 else 0
    third_turns = (2 * n // 3) * catalan(n // 3 - 1) if n % 3 == 0 else 0
    # Odd n has n single-vertex axes. For even n, half the axes fix nothing
    # and the rest have twice the same Catalan count.
    reflections = n * catalan(n // 2 - 1)
    return (catalan(n - 2) + half_turns + third_turns + reflections) // (2 * n)


def census_gates(archived, smoke):
    if smoke:
        archived = archived[:80]
    populations = Counter({1: 1})
    all_selvage = Counter({1: 1})
    violations = 0
    for row in archived:
        pattern = Pattern(row["T"])
        shape = pattern.shape()
        violations += not shape["even patch"]
        assert shape == row["shape"]
        populations[len(pattern.knots)] += 1
        if not shape["counts off the selvage"]:
            all_selvage[len(pattern.knots)] += 1
    assert violations == 0
    burnside = {knots: unlabelled_triangulations(knots) for knots in sorted(populations)}
    if not smoke:
        assert all_selvage == burnside

    # The original size-one pattern is omitted from the archive but was sampled.
    rng = Random(7)
    pool = [[FIRST_KNOT], *(row["T"] for row in archived)]
    invariance_cases = rng.sample(pool, min(12 if smoke else 300, len(pool)))
    for knots in invariance_cases:
        original = Pattern(knots)
        names = list(original.names)
        rng.shuffle(names)
        mapping = dict(zip(original.names, names))
        renamed = Pattern([tuple(mapping[v] for v in knot) for knot in reversed(knots)])
        assert original.signature() == renamed.signature()
    return {
        "(i) patches with only selvage distinctions": dict(all_selvage),
        "(i) count from Burnside's lemma": burnside,
        "(ii) relabelling and reversal cases tested with depth-first code": len(invariance_cases),
        "(iii) archived even patches screened by knot count": dict(populations),
        "(iii) violations of the even patch conditions": violations,
    }


def control_gate(summary):
    examples = summary["P4 smallest patch with one distinction off the selvage that reads short, by its count"]
    controls = {}
    for count in (3, 4, 5, 7):
        data = examples[str(count)]
        pattern = Pattern(data["T"])
        assert pattern.shape()["counts off the selvage"] == [count]
        table = TruthTable(pattern)
        witness = data["shortcuts"][0]
        variables = tuple(witness["bond"])
        pair = ordered_pair(witness["x"], witness["y"])
        distance = pattern.pair_steps()[pair]
        assert distance == witness["steps"] and len(variables) <= distance + 1 and set(pair) <= set(variables)
        names = tuple(f"v{v}" for v in variables)
        rows = [row for row in BITS[len(variables)] if table.extends(variables, row)]
        projected = Relation(names, frozenset(rows))
        verdict = check_knot(projected, names[:-1], names[-1])
        assert verdict.binding and verdict.loss_on_erasure and verdict.coexistence
        controls[count] = {
            "knots": len(pattern.knots), "allowed states": table.allowed.bit_count(),
            "shortcut pair": pair, "steps apart": distance, "bond": variables,
            "missing projection rows": [''.join(map(str, row)) for row in BITS[len(variables)] if row not in rows],
        }
    return controls


def compare_readers(archived, summary, smoke):
    pool = [(group, row["T"]) for group in ("even", "general") for row in archived[group] if len(row["T"]) >= 8]
    sample = Random(11).sample(pool, 12 if smoke else 300)
    counts, truth_by_steps, positive_by_steps = Counter(), Counter(), Counter()
    signatures = set()
    by_group = defaultdict(Counter)
    checked_by_sat = Counter()
    for group, knots in sample:
        counts["sample rows"] += 1
        by_group[group]["sample rows"] += 1
        pattern = Pattern(knots)
        signatures.add(pattern.signature())
        table = TruthTable(pattern)
        if not faithful(pattern, table):
            continue
        counts["faithful sample rows"] += 1
        by_group[group]["faithful sample rows"] += 1
        steps = pattern.pair_steps()
        eligible = {pair for pair, count in steps.items() if count in (3, 4)}
        positives, examined = faithful_shortcuts(pattern, table, steps, eligible)
        counts["candidate sets checked by truth table"] += examined
        truth_by_steps.update(steps[pair] for pair in eligible)
        positive_by_steps.update(steps[pair] for pair in positives)
        if positives or counts["faithful sample rows"] <= 10:
            with SatProjections(pattern, seed=11) as reader:
                assert faithful(pattern, reader)
                sat_positives, examined = faithful_shortcuts(pattern, reader, steps, eligible)
            assert sat_positives == positives
            checked_by_sat.update({"sample rows": 1, "pair comparisons": len(eligible),
                                   "candidate sets": examined, "shortcuts": len(positives)})
    if not smoke:
        expected = summary["gate (vi): faithful patches kept of 300 sampled; pairs compared; of them shortcuts"]
        assert [counts["faithful sample rows"], sum(truth_by_steps.values()), sum(positive_by_steps.values())] == expected
    return {
        "sampling pool rows by listing": dict(Counter(group for group, _ in pool)),
        **dict(counts), "by listing": {group: dict(counts) for group, counts in by_group.items()},
        "distinct meeting patterns in sample": len(signatures),
        "pairs compared by steps apart": dict(truth_by_steps), "shortcuts by steps apart": dict(positive_by_steps),
        "second exact reader on all positive patterns and first ten faithful rows": dict(checked_by_sat),
    }


def bracelet_key(bits):
    n = len(bits)
    return min(tuple(bits[(start + i * direction) % n] for i in range(n))
               for start in range(n) for direction in (-1, 1))


def wheels_gate(archived, smoke):
    records_by_k = defaultdict(list)
    for row in archived:
        records_by_k[row["k"]].append(row)
    result = {}
    for count in (7, 8, 9, 10, 11):
        rows = records_by_k[count]
        expected = {bracelet_key(bits) for bits in product((0, 1), repeat=count)}
        observed = {bracelet_key(row[WHEEL_MASK]) for row in rows}
        assert observed == expected and len(rows) == len(observed)
        checked, archived_positive_pairs = 0, 0
        for row in (rows[:3] if smoke else rows):
            around = [*range(1, count + 1), 1]
            pairs = list(zip(around, around[1:]))
            knots = [(0, a, b) for a, b in pairs]
            next_label = count + 1
            for flagged, (a, b) in zip(row[WHEEL_MASK], pairs):
                if flagged:
                    knots.append((a, b, next_label))
                    next_label += 1
            pattern = Pattern(knots)
            assert len(pattern.knots) == row["knots"]
            steps = pattern.pair_steps()
            assert max(steps.values()) <= 4
            with SatProjections(pattern, seed=count) as reader:
                assert faithful(pattern, reader) and row["faithful"]
                for shortcut in row["shortcuts"]:
                    pair = ordered_pair(shortcut["x"], shortcut["y"])
                    assert steps[pair] == int(shortcut["steps"])
                    assert bond(reader, tuple(shortcut["bond"]))
                    archived_positive_pairs += 1
            checked += 1
        result[count] = {"dihedral configurations": len(observed), "faithful configurations": checked,
                         "archived shortcut witnesses checked directly": archived_positive_pairs}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="run a short prefix for timing")
    smoke = parser.parse_args().smoke
    started = monotonic()
    summary = json.loads((STUDY / "summary.json").read_text())
    archive = read_archive("patches")
    grown = read_archive("grown")
    wheels = read_archive("wheels")
    timings = {}
    archive_names = ("patches.json.gz", "grown.json.gz", "wheels.json.gz", "summary.json", "gates.json")
    result = {
        "smoke only": smoke, "stage seconds": timings,
        "archive checksums SHA-256": {name: sha256((STUDY / name).read_bytes()).hexdigest() for name in archive_names},
    }
    checks = {
        "(v) frozen growth replay": lambda: grown_gate(grown, smoke),
        "frozen seeded sample replay": lambda: seeded_sample(archive["seeded"], 13, smoke),
        "(i)–(iii) census gates": lambda: census_gates(archive["even"], smoke),
        "(iv) positive controls": lambda: control_gate(summary),
        "(vi) sampled exact reader controls": lambda: compare_readers(archive, summary, smoke),
        "(vii) wheel faithfulness": lambda: wheels_gate(wheels, smoke),
    }
    for label, check in checks.items():
        beginning = monotonic()
        result[label] = check()
        timings[label] = round(monotonic() - beginning, 2)
        print(f"{label} complete in {timings[label]} s", file=sys.stderr)
    result["total seconds"] = round(monotonic() - started, 2)
    result["peak resident memory KiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
