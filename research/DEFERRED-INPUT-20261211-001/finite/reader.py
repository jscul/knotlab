"""Recover legal pairs from the unordered not-all-equal triples alone."""

import argparse
import json
import sys
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import combinations, permutations


SEED_ROLES = (("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14))
ADVANCES = {"H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9),
            "G0": (3, 15), "G1": (3, 21), "P0": (0, 1), "P1": (0, 1),
            "Q0": (0, 1), "Q1": (0, 1), "R0": (1, -5), "R1": (1, -7)}
MEETINGS = [("V", "A", "B"), ("V", "B", "A")]
for e, carrier in ((0, "B"), (1, "A")):
    g, p, q, r = (f"{kind}{e}" for kind in "GPQR")
    MEETINGS.extend(((g, "V", p), (carrier, p, q), (q, g, r), (r, "H", "V")))
MEETING_OUTPUT = {frozenset((x, y)): z for x, y, z in MEETINGS}
assert len(MEETING_OUTPUT) == len(MEETINGS)
assert not any((i, j) == (i2, j2) and frozenset((x, y)) in MEETING_OUTPUT
               for (x, i, j), (y, i2, j2) in combinations(SEED_ROLES, 2))


def advance(tag):
    kind, i, j = tag
    di, dj = ADVANCES[kind]
    return (kind, i + di, j + dj)


def tag_for_pair(x, y, helper, signal):
    if helper in (x, y):
        return advance(signal[y if x == helper else x])
    kx, i, j = signal[x]
    ky, i2, j2 = signal[y]
    if (i, j) == (i2, j2):
        out = MEETING_OUTPUT.get(frozenset((kx, ky)))
        if out is not None:
            return (out, i, j)
    return None


def legal_target(target, assigned):
    return target is not None and target[1] >= 0 and target[2] >= 0 and target not in assigned


@dataclass
class Interpretation:
    a: int | str
    b: int | str
    helper: int | str
    seed_names: tuple
    signals: dict
    unfinished: dict

    @property
    def assignment(self):
        return (self.a, self.b, self.helper, *self.seed_names)


@dataclass
class Reading:
    pairs: frozenset
    assignments: tuple
    core_pair: frozenset | None = None
    error: str | None = None


def offers(a, helper, signal, unfinished):
    by_tag = {tag: name for name, tag in signal.items()}
    assigned = set(by_tag) | set(unfinished.values())
    pairs = {frozenset((d, a)) for d in unfinished}
    for name, (kind, i, j) in signal.items():
        if legal_target(advance((kind, i, j)), assigned):
            pairs.add(frozenset((helper, name)))
        for x, y, z in MEETINGS:
            if kind == x and (y, i, j) in by_tag and legal_target((z, i, j), assigned):
                pairs.add(frozenset((name, by_tag[y, i, j])))
    return pairs


def recover(a, b, helper, seed_names, pure, incident, finish):
    """Saturate a fixed role assignment. Every consumed row is then forced."""
    signal = dict(zip(seed_names, SEED_ROLES))
    known = {helper, *signal}
    assigned = set(SEED_ROLES)
    private = set()
    pending = {}
    consumed = set()
    finishes = 0
    ready = deque(index for index, row in enumerate(pure) if len(known.intersection(row)) >= 2)
    while ready:
        index = ready.popleft()
        if index in consumed:
            continue
        old = known.intersection(pure[index])
        if len(old) != 2:
            return None
        x, y = old
        d, = set(pure[index]) - old
        target = tag_for_pair(x, y, helper, signal)
        if len(incident[d]) != 1 or not legal_target(target, assigned):
            return None
        consumed.add(index)
        assigned.add(target)
        private.add(d)
        if d not in finish:
            pending[d] = target
            continue
        r = finish[d]
        if r in known or r in private:
            return None
        known.add(r)
        signal[r] = target
        finishes += 1
        for follower in incident[r]:
            if follower not in consumed and len(known.intersection(pure[follower])) >= 2:
                ready.append(follower)
    if len(consumed) != len(pure) or 2 * finishes != len(finish):
        return None
    return Interpretation(a, b, helper, seed_names, signal, pending)


def read_knots(knots):
    """Input is one sequence of unordered triples of distinct integer or string names."""
    def invalid(message):
        return Reading(frozenset(), (), error=message)

    if not isinstance(knots, (tuple, list, set, frozenset)) or not knots:
        return invalid("the start has one knot")
    raw = []
    for row in knots:
        if not isinstance(row, (tuple, list, set, frozenset)) or len(row) != 3:
            return invalid("each knot must have three distinct names")
        if any(type(name) not in (int, str) for name in row) or len(set(row)) != 3:
            return invalid("each knot must have three distinct integer or string names")
        raw.append(frozenset(row))
    if len(set(raw)) != len(raw):
        return invalid("duplicate physical knot")

    pair_counts = Counter(frozenset(pair) for row in raw for pair in combinations(row, 2))
    if len(raw) == 1:
        return Reading(frozenset(pair_counts), ())
    if len(raw) < 6:
        common = [pair for pair, count in pair_counts.items() if count == len(raw)]
        if len(common) == 1:
            return Reading(frozenset(common), (), common[0])
        return invalid("all initial knots must use one common pair")

    repeated = [pair for pair, count in pair_counts.items() if count > 1]
    if len(repeated) != 1 or pair_counts[repeated[0]] != 6:
        return invalid("the common pair must occur six times and every other pair at most once")
    core = repeated[0]
    ends = set()
    suffix = []
    for row in raw:
        if core <= row:
            ends.update(row - core)
        else:
            suffix.append(row)
    attached = {name for row in suffix for name in row & core}
    if len(attached) == 2:
        return invalid("only one common distinction can occur in a finish")
    pure = [row for row in suffix if row.isdisjoint(core)]
    incident = defaultdict(list)
    seed_pairs = []
    for index, row in enumerate(pure):
        for name in row:
            incident[name].append(index)
        from_seeds = row & ends
        if len(from_seeds) == 3:
            return invalid("a claim must introduce a fresh private distinction")
        if len(from_seeds) == 2:
            seed_pairs.append(from_seeds)
    # None of the five fixed seed roles can meet another seed role. A claim
    # with two core ends must therefore use the advance helper as one input.
    helpers = ends.intersection(*seed_pairs) if seed_pairs else ends
    finish = {}
    for row in suffix:
        if row & core:
            x, y = row - core
            if x in ends or y in ends:
                return invalid("a finish cannot use an initial third name")
            finish[x] = y
            finish[y] = x
    assignments = []
    pairs = set()
    for a, b in permutations(core):
        if attached and a not in attached:
            continue
        for helper in helpers:
            for seed_names in permutations(ends - {helper}):
                interpretation = recover(a, b, helper, seed_names, pure, incident, finish)
                if interpretation is not None:
                    assignments.append(interpretation)
                    pairs.update(offers(a, helper, interpretation.signals, interpretation.unfinished))
    if not assignments:
        return invalid("no assignment can reach the current knots")
    return Reading(frozenset(pairs), tuple(assignments), core)


def name_key(name):
    return (isinstance(name, str), name)


def description(reading, includes_assignments=False):
    ordered_pairs = [sorted(pair, key=name_key) for pair in reading.pairs]
    ordered_pairs.sort(key=lambda pair: tuple(map(name_key, pair)))
    report = {"pairs": ordered_pairs, "assignment_count": len(reading.assignments), "error": reading.error}
    if includes_assignments:
        report["assignment_order"] = ["a", "b", "e", *(tag[0] for tag in SEED_ROLES)]
        report["assignments"] = sorted((entry.assignment for entry in reading.assignments),
                                       key=lambda names: tuple(map(name_key, names)))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assignments", action="store_true", help="include each surviving initial role map")
    args = parser.parse_args()
    result = read_knots(json.load(sys.stdin))
    print(json.dumps(description(result, args.assignments), indent=2))
