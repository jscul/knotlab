"""Read both product-helper rules from unordered triples, without a writer's ledger."""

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
PARENT_KIND = {"A": "B", "B": "A", "V": "H"}
for e, carrier in ((0, "B"), (1, "A")):
    g, p, q, r = (f"{kind}{e}" for kind in "GPQR")
    MEETINGS.extend(((g, "V", p), (carrier, p, q), (q, g, r), (r, "H", "V")))
    PARENT_KIND.update({p: g, q: p, r: q})
MEETING_BY_PAIR = {frozenset((x, y)): (x, y, z) for x, y, z in MEETINGS}
assert len(MEETING_BY_PAIR) == len(MEETINGS)
assert not any((i, j) == (i2, j2) and frozenset((x, y)) in MEETING_BY_PAIR
               for (x, i, j), (y, i2, j2) in combinations(SEED_ROLES, 2))


@dataclass(frozen=True)
class Producer:
    action: str
    inputs: tuple
    target: tuple


@dataclass
class Interpretation:
    a: int | str
    b: int | str
    helper: int | str | None
    seed_names: tuple
    signals: dict
    producers: dict
    unfinished: dict

    @property
    def assignment(self):
        shared = (self.a, self.b) if self.helper is None else (self.a, self.b, self.helper)
        return (*shared, *self.seed_names)


@dataclass
class Reading:
    pairs: frozenset
    assignments: tuple
    core_pair: frozenset | None = None
    error: str | None = None


def advance(tag):
    kind, i, j = tag
    di, dj = ADVANCES[kind]
    return (kind, i + di, j + dj)


def legal_target(tag, assigned):
    return tag[1] >= 0 and tag[2] >= 0 and tag not in assigned


def fixed_partner(c, interpretation):
    tag = interpretation.signals[c]
    if tag in SEED_ROLES:
        if interpretation.helper is not None:
            return interpretation.helper
        return interpretation.seed_names[(SEED_ROLES.index(tag) + 1) % 5]
    producer = interpretation.producers[c]
    if producer.action == "advance":
        return producer.inputs[0]
    parent, = (name for name in producer.inputs
               if interpretation.signals[name][0] == PARENT_KIND[tag[0]])
    return parent


def h_partner(h, name, interpretation):
    if name not in interpretation.signals:
        return False
    kind, i, j = interpretation.signals[name]
    if i != h:
        return False
    if kind in ("A", "B"):
        guide = 5 if kind == "B" else 7
        producer = interpretation.producers.get(name)
        return j == guide * h and producer is not None and producer.action == "meeting"
    return kind in ("R0", "R1") and 0 < j < (5 + 2 * int(kind[-1])) * h


def action_on_pair(x, y, interpretation):
    known = interpretation.signals
    compatible = []
    if x in known and y in known:
        kx, i, j = known[x]
        ky, i2, j2 = known[y]
        rule = MEETING_BY_PAIR.get(frozenset((kx, ky)))
        if (i, j) == (i2, j2) and rule is not None:
            first, _, out = rule
            inputs = (x, y) if kx == first else (y, x)
            compatible.append(Producer("meeting", inputs, (out, i, j)))
    for source, partner in ((x, y), (y, x)):
        if source not in known:
            continue
        kind, i, j = known[source]
        allowed = (h_partner(i, partner, interpretation) if kind == "H" and i > 0
                   else partner == fixed_partner(source, interpretation))
        if allowed:
            compatible.append(Producer("advance", (source, partner), advance((kind, i, j))))
    assert len(compatible) <= 1, (x, y, compatible)
    return compatible[0] if compatible else None


def offers(interpretation):
    by_tag = {tag: name for name, tag in interpretation.signals.items()}
    assigned = set(by_tag) | {producer.target for producer in interpretation.unfinished.values()}
    pairs = {frozenset((name, interpretation.a)) for name in interpretation.unfinished}

    def offer(inputs, action, target):
        if legal_target(target, assigned):
            assert len(set(inputs)) == 2
            assert action_on_pair(*inputs, interpretation) == Producer(action, inputs, target)
            pairs.add(frozenset(inputs))

    for c, tag in interpretation.signals.items():
        kind, i, j = tag
        if kind == "H" and i > 0:
            if legal_target(advance(tag), assigned):
                for name in interpretation.signals:
                    if h_partner(i, name, interpretation):
                        offer((c, name), "advance", advance(tag))
        else:
            offer((c, fixed_partner(c, interpretation)), "advance", advance(tag))
        for x, y, z in MEETINGS:
            if kind == x and (y, i, j) in by_tag:
                offer((c, by_tag[y, i, j]), "meeting", (z, i, j))
    return pairs


def recover(a, b, helper, seed_names, pure, incident, finish):
    signals = dict(zip(seed_names, SEED_ROLES))
    interpretation = Interpretation(a, b, helper, seed_names, signals, {}, {})
    known = set(signals)
    if helper is not None:
        known.add(helper)
    assigned = set(SEED_ROLES)
    private = set()
    consumed = set()
    finishes = 0
    ready = deque(index for index, row in enumerate(pure) if len(row & known) >= 2)
    while ready:
        index = ready.popleft()
        if index in consumed:
            continue
        row = pure[index]
        inputs = row & known
        if len(inputs) != 2:
            return None
        d, = row - inputs
        producer = action_on_pair(*inputs, interpretation)
        if producer is None or len(incident[d]) != 1 or not legal_target(producer.target, assigned):
            return None
        consumed.add(index)
        assigned.add(producer.target)
        private.add(d)
        if d not in finish:
            interpretation.unfinished[d] = producer
            continue
        r = finish[d]
        if r in known or r in private:
            return None
        known.add(r)
        signals[r] = producer.target
        interpretation.producers[r] = producer
        finishes += 1
        for follower in incident[r]:
            if follower not in consumed and len(pure[follower] & known) >= 2:
                ready.append(follower)
    if len(consumed) != len(pure) or 2 * finishes != len(finish):
        return None
    return interpretation


def read_knots(knots, seed_count=5):
    """Return the union of legal physical pairs for the chosen five- or six-knot rule."""
    if seed_count not in (5, 6):
        raise ValueError("seed count must be five or six")

    def invalid(message):
        return Reading(frozenset(), (), error=message)

    if not isinstance(knots, (tuple, list, set, frozenset)) or not knots:
        return invalid("the start has one knot")
    raw = []
    for row in knots:
        if not isinstance(row, (tuple, list, set, frozenset)) or len(row) != 3:
            return invalid("each knot requires three distinct names")
        if any(type(name) not in (int, str) for name in row) or len(set(row)) != 3:
            return invalid("each knot requires three distinct integer or string names")
        raw.append(frozenset(row))
    if len(set(raw)) != len(raw):
        return invalid("duplicate physical knot")
    pair_counts = Counter(frozenset(pair) for row in raw for pair in combinations(row, 2))
    if len(raw) == 1:
        return Reading(frozenset(pair_counts), ())
    if len(raw) < seed_count:
        pairs = [pair for pair, count in pair_counts.items() if count == len(raw)]
        return Reading(frozenset(pairs), (), pairs[0]) if len(pairs) == 1 else invalid("incompatible start")
    repeated = [pair for pair, count in pair_counts.items() if count > 1]
    if len(repeated) != 1 or pair_counts[repeated[0]] != seed_count:
        return invalid("only the common pair may repeat, exactly as many times as the declared start")
    core = repeated[0]
    ends = {name for row in raw if core <= row for name in row - core}
    suffix = [row for row in raw if not core <= row]
    attached = {name for row in suffix for name in row & core}
    if len(attached) == 2:
        return invalid("only one common distinction can be used in finishes")
    pure = [row for row in suffix if row.isdisjoint(core)]
    incident = defaultdict(list)
    helper_requirements = []
    for index, row in enumerate(pure):
        for name in row:
            incident[name].append(index)
        initial_names = row & ends
        if len(initial_names) == 3:
            return invalid("a claim must introduce a new private distinction")
        if seed_count == 6 and len(initial_names) == 2:
            helper_requirements.append(initial_names)
    helpers = ends.intersection(*helper_requirements) if seed_count == 6 else (None,)
    finish = {}
    for row in suffix:
        if row & core:
            x, y = row - core
            if x in ends or y in ends:
                return invalid("a finish cannot use an initial third name")
            finish[x], finish[y] = y, x
    interpretations = []
    pairs = set()
    for a, b in permutations(core):
        if attached and a not in attached:
            continue
        for helper in helpers:
            for seeds in permutations(ends - {helper}):
                found = recover(a, b, helper, seeds, pure, incident, finish)
                if found is not None:
                    interpretations.append(found)
                    pairs.update(offers(found))
    if not interpretations:
        return invalid("no role assignment can write these knots")
    return Reading(frozenset(pairs), tuple(interpretations), core)


def name_key(name):
    return (isinstance(name, str), name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, choices=(5, 6), default=5)
    parser.add_argument("--assignments", action="store_true")
    args = parser.parse_args()
    result = read_knots(json.load(sys.stdin), args.seeds)
    pairs = [sorted(pair, key=name_key) for pair in result.pairs]
    pairs.sort(key=lambda pair: tuple(map(name_key, pair)))
    report = {"pairs": pairs, "assignment_count": len(result.assignments), "error": result.error}
    if args.assignments:
        report["role_order"] = ["a", "b", *(["E"] if args.seeds == 6 else []), *(s[0] for s in SEED_ROLES)]
        report["assignments"] = sorted((entry.assignment for entry in result.assignments),
                                       key=lambda names: tuple(map(name_key, names)))
    print(json.dumps(report, indent=2))
