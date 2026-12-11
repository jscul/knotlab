"""Parse raw triples by removing targets with no remaining uses."""

import argparse
import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations, product

from pysat.solvers import Solver


SEEDS = (("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14))
ADVANCES = {"H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9)}
MEETINGS = {frozenset(("V", "A")): "B", frozenset(("V", "B")): "A"}
for e, kind in enumerate("BA"):
    g, p, q, r = (f"{letter}{e}" for letter in "GPQR")
    rise = 5 + 2 * e
    ADVANCES.update({g: (3, 3 * rise), p: (0, 1), q: (0, 1), r: (1, -rise)})
    for left, right, out in ((g, "V", p), (kind, p, q), (q, g, r), (r, "H", "V")):
        MEETINGS[frozenset((left, right))] = out


def edge(*values):
    return tuple(sorted(values))


def shifted(block):
    kind, i, j = block
    di, dj = ADVANCES[kind]
    return kind, i + di, j + dj


def meeting(left, right):
    if left[1:] != right[1:]:
        return None
    kind = MEETINGS.get(frozenset((left[0], right[0])))
    return (kind, *left[1:]) if kind is not None else None


def parse_shape(raw, pair, leaves):
    """Separate tails and peel completed names from the ends of dependency chains."""
    tails = {}
    starts = set()
    orientation = None
    names = set(pair) | leaves
    for triple in raw:
        attached = set(triple).intersection(pair)
        if len(attached) == 2:
            continue
        if not attached:
            starts.add(triple)
            continue
        a = attached.pop()
        mates = tuple(name for name in triple if name != a)
        if orientation not in (None, a) or any(name in leaves or name in tails for name in mates):
            return None
        orientation = a
        tails[mates[0]] = mates[1]
        tails[mates[1]] = mates[0]

    occurrences = defaultdict(set)
    for triple in starts:
        for name in triple:
            occurrences[name].add(triple)
    pending = []
    completed = []

    def remove_start(d, r):
        knot, = occurrences[d]
        for name in knot:
            occurrences[name].remove(knot)
        return (tuple(name for name in knot if name != d), d, r)

    for d in sorted(set(occurrences) - names - set(tails)):
        if len(occurrences[d]) != 1:
            return None
        pending.append(remove_start(d, None))

    while tails:
        sink = next((r for r in sorted(tails) if not occurrences[r]), None)
        if sink is None:
            return None
        d = tails.pop(sink)
        del tails[d]
        if len(occurrences[d]) != 1:
            return None
        completed.append(remove_start(d, sink))
    if any(occurrences.values()):
        return None
    return orientation, completed[::-1] + pending


def infer(raw):
    """Return the legal physical pairs and viable seed assignments from raw triples."""
    degrees = Counter(pair for triple in raw for pair in combinations(triple, 2))
    if len(raw) == 1:
        return set(degrees), {()}
    common = [pair for pair, count in degrees.items() if count > 1]
    if len(common) != 1:
        return set(), set()
    pair, = common
    if len(raw) < 6:
        return ({pair}, {()}) if degrees[pair] == len(raw) else (set(), set())
    if degrees[pair] != 6:
        return set(), set()
    leaves = {name for triple in raw if set(pair) <= set(triple) for name in triple if name not in pair}
    shape = parse_shape(raw, pair, leaves)
    if shape is None:
        return set(), set()
    a_fixed, steps = shape
    offered = set()
    hypotheses = set()
    for a in (pair if a_fixed is None else (a_fixed,)):
        for e, *encoded in permutations(sorted(leaves)):
            known = dict(zip(encoded, SEEDS))
            occupied = set(SEEDS)
            pending = []
            for inputs, d, r in steps:
                if e in inputs:
                    c, = (name for name in inputs if name != e)
                    target = shifted(known[c]) if c in known else None
                elif all(name in known for name in inputs):
                    target = meeting(*(known[name] for name in inputs))
                else:
                    target = None
                if target is None or min(target[1:]) < 0 or target in occupied:
                    break
                occupied.add(target)
                if r is None:
                    pending.append(d)
                else:
                    known[r] = target
            else:
                hypotheses.add((a, e, *encoded))
                local = defaultdict(list)
                for c, block in known.items():
                    target = shifted(block)
                    if min(target[1:]) >= 0 and target not in occupied:
                        offered.add(edge(c, e))
                    local[block[1:]].append(c)
                for carriers in local.values():
                    for c, f in combinations(carriers, 2):
                        out = meeting(known[c], known[f])
                        if out is not None and out not in occupied:
                            offered.add(edge(c, f))
                offered.update(edge(d, a) for d in pending)
    return offered, hypotheses


class Witness:
    """Known role assignments supply one small history to the independent parser."""

    def __init__(self):
        self.a, self.b, self.e = 0, 1, 2
        self.names = dict(zip(SEEDS, range(3, 8)))
        self.raw = {edge(self.a, self.b, c) for c in range(2, 8)}
        self.next_name = 8
        self.writes = {}
        self.starters = {}
        self.before_return = None
        self.after_claim = None

    def write(self, inputs):
        knot = edge(*inputs, self.next_name)
        self.raw.add(knot)
        self.next_name += 1
        return knot

    def claim(self, inputs, target):
        carriers = tuple(self.names[block] for block in inputs)
        first = self.write((*carriers, self.e) if len(inputs) == 1 else carriers)
        self.starters[self.next_name - 1] = (inputs, target)
        return first

    def finish(self, first, target):
        assert target not in self.names
        last = self.write((max(first), self.a))
        self.names[target] = max(last)
        self.writes[target] = (first, last)

    def make(self, inputs, target):
        first = self.claim(inputs, target)
        self.finish(first, target)

    def advance_to(self, current, target):
        while current != target:
            n = shifted(current)
            if n not in self.names:
                self.make((current,), n)
            current = n

    def follow(self, rounds, extra=0):
        arriving = ("A", 1, 5)
        h = ("H", 0, 0)
        guides = [("G0", 1, 5), ("G1", 2, 14)]
        products = []
        if extra:
            self.advance_to(h, ("H", extra, 0))
        for n in range(rounds):
            i = 1 << n
            e = n % 2
            j = (5 + 2 * e) * i
            v = ("V", i, j)
            self.advance_to(("V", i, 0), v)
            guide = (f"G{e}", i, j)
            self.advance_to(guides[e], guide)
            guides[e] = guide
            output = ("A" if e else "B", i, j)
            p, q, r = ((f"{kind}{e}", i, j) for kind in "PQR")
            for inputs, target in (((v, arriving), output), ((guide, v), p), ((output, p), q), ((q, guide), r)):
                self.make(inputs, target)
            products.append(output)
            reach = (r[0], 2 * i, 0)
            self.advance_to(r, reach)
            h_target = ("H", 2 * i, 0)
            self.advance_to(h, h_target)
            h = h_target
            next_pulse = ("V", 2 * i, 0)
            if n == 0:
                self.before_return = set(self.raw)
            first = self.claim((reach, h), next_pulse)
            if n == 0:
                self.after_claim = set(self.raw)
            self.finish(first, next_pulse)
            arriving = (output[0], 2 * i, (5 + 2 * (1 - e)) * 2 * i)
            if n + 1 < rounds:
                self.advance_to(output, arriving)
        return products


def check_parser(fair_steps, extra):
    witness = Witness()
    witness.follow(1, extra)
    before = infer(witness.before_return)[1]
    after = infer(witness.after_claim)[1]
    assert len(before) == 2 and len(after) == 1
    assert len(witness.before_return) == 30 + 2 * max(0, extra - 2)
    assert len(witness.after_claim) == len(witness.before_return) + 1
    assert after == {(0, 2, 3, 4, 5, 6, 7)} and after <= before

    renamed = list(range(witness.next_name))
    random.Random(12011).shuffle(renamed)
    shuffled = [edge(*(renamed[name] for name in triple)) for triple in witness.after_claim]
    random.Random(12112).shuffle(shuffled)
    offers, hypotheses = infer(witness.after_claim)
    assert infer(shuffled) == ({edge(*(renamed[name] for name in pair)) for pair in offers},
                                {tuple(renamed[name] for name in h) for h in hypotheses})
    duplicate = edge(2, 4, witness.next_name)
    false_tail = edge(0, witness.next_name, witness.next_name + 1)
    forbidden_pair = edge(5, 6, witness.next_name)
    for bad in (duplicate, false_tail, forbidden_pair):
        assert not infer(witness.after_claim | {bad})[1]

    boot = {edge(0, 1, 2)}
    assert infer(boot)[0] == {(0, 1), (0, 2), (1, 2)}
    central = {edge(0, 1, c) for c in range(2, 8)}
    early = infer(central | {edge(3, 4, 8)})[1]
    assert early and not (early & after)
    fair_records = []
    for pair in sorted(infer(boot)[0]):
        raw = boot | {edge(*pair, c) for c in range(3, 8)}
        waiting = {}
        peak = 0
        peak_pending = 0
        previous = infer(raw)[1]
        for step in range(fair_steps):
            offered, candidates = infer(raw)
            assert offered and candidates and candidates <= previous
            previous = candidates
            waiting = {pair: waiting.get(pair, step) for pair in offered}
            picked = min(waiting, key=lambda pair: (waiting[pair], pair))
            assert not any(set(picked) <= set(knot) for knot in raw)
            raw.add(edge(*picked, 8 + step))
            peak = max(peak, len(waiting))
            tails = sum(len(set(knot).intersection(pair)) == 1 for knot in raw)
            peak_pending = max(peak_pending, len(raw) - 6 - 2 * tails)
        final_offers, candidates = infer(raw)
        assert final_offers and candidates and candidates <= previous
        fair_records.append({"first_pair": pair, "remaining": len(candidates), "peak_offers": peak,
                             "peak_pending_claims": peak_pending})
    return {"roots_before_and_after_claim": [len(before), len(after)],
            "knots_before_and_after_claim": [len(witness.before_return), len(witness.after_claim)],
            "fair_prefixes": fair_records, "malformed_rejected": 3,
            "alternative_offer_rejects_early_commitment": len(early)}


def relation(raw, anchors, target):
    variables = (*anchors, target)
    with Solver(name="cadical153", bootstrap_with=[tuple(sign * (name + 1) for name in knot)
                                                    for knot in raw for sign in (1, -1)]) as solver:
        return {bits for bits in product((0, 1), repeat=3)
                if solver.solve(assumptions=[(name + 1) * (1 if value else -1)
                                             for name, value in zip(variables, bits)])}


def rival_closure(limit, cut=None, added=()):
    top = 9 * limit + 5
    made = set(SEEDS) | set(added)
    while True:
        by_index = defaultdict(list)
        candidates = set()
        for block in made:
            by_index[block[1:]].append(block)
            n = shifted(block)
            if 0 <= n[1] <= limit and 0 <= n[2] <= top:
                candidates.add(n)
        for carriers in by_index.values():
            for pair in combinations(carriers, 2):
                target = meeting(*pair)
                if target is not None and (frozenset(pair), target) != cut:
                    candidates.add(target)
        if candidates <= made:
            return made
        made.update(candidates)


def check_interventions(rounds):
    plan = Witness()
    selected = plan.follow(rounds)
    plan.advance_to(("H", 0, 0), ("H", 2, 0))
    a, b, e = plan.a, plan.b, plan.e
    first_v = ("V", 1, 0)
    first_two = (("V", 1, 1), ("V", 1, 2))
    r1, r2 = (plan.names[block] for block in first_two)
    h = plan.names[("H", 1, 0)]
    helper = edge(a, b, e)
    assert len(relation(plan.raw, (a, b), r1)) == len(relation(plan.raw, (a, b), r2)) == 6
    for cut in (helper, *plan.writes[first_two[0]]):
        assert all(len(relation(plan.raw - {cut}, (a, b), r)) == 8 for r in (r1, r2))
        assert len(relation(plan.raw - {cut}, (a, b), plan.names[first_v])) == 6
        assert len(relation(plan.raw - {cut}, (a, b), h)) == (8 if cut == helper else 6)
    measured = [selected[0], ("V", 2, 0)]
    if rounds >= 2:
        measured.append(("V", 4, 0))
    numbers = [plan.names[block] for block in measured]

    def sizes(raw):
        return [len(relation(raw, (a, b), r)) for r in numbers]

    assert sizes(plan.raw) == [6] * len(numbers)
    for knot in plan.writes[selected[0]]:
        raw = plan.raw - {knot}
        assert sizes(raw) == [8] * len(numbers)
        assert sizes(raw | {edge(a, b, numbers[0])}) == [6] * len(numbers)
        assert sizes(raw | {edge(a, b, numbers[1])}) == ([8, 6] if rounds == 1 else [8, 6, 8])
    q = ("Q0", 1, 5)
    assert sizes(plan.raw - {plan.writes[q][0]}) == [6] + [8] * (len(numbers) - 1)
    q_cut = (frozenset((("V", 1, 5), ("A", 1, 5))), selected[0])
    with_rivals = rival_closure(1 << rounds, q_cut)
    assert not any(block in with_rivals for block in measured)
    rivals_repaired = rival_closure(1 << rounds, q_cut, added=measured[1:2])
    assert [block in rivals_repaired for block in measured] == ([False, True] if rounds == 1 else [False, True, False])

    ds = set(plan.starters)
    first_d = max(plan.writes[first_two[0]][0])
    old_flip = ({b} | ds) ^ {first_d, e, r1}
    assert set(plan.writes[first_two[1]][0]) <= old_flip
    by_name = {name: block for block, name in plan.names.items()}
    for name in range(plan.next_name):
        flipped = {name}
        if name not in (a, b):
            flipped.add(a)
        if name in ds:
            incoming, target = plan.starters[name]
            chosen = next((block for block in incoming if block[0] != "V"), incoming[0])
            flipped.update((plan.names[chosen], plan.names[target]))
        base_one = {e} | set(by_name)
        ones = base_one ^ flipped
        assert all(0 < sum(v in ones for v in knot) < 3 for knot in plan.raw)
    return {"raw_knots": len(plan.raw), "private_cuts": len(plan.writes[selected[0]]),
            "measured": measured, "common_source_flips": plan.next_name,
            "helper_seed_cut_releases_both_advances_and_independent_H": True}


def check_rival_claim():
    plan = Witness()
    plan.follow(3)
    arriving_a = ("A", 2, 8)
    plan.advance_to(("A", 1, 5), arriving_a)
    born_b = ("B", 2, 8)
    plan.make((("V", 2, 8), arriving_a), born_b)
    carrier_b, carrier_p, prior_q = ((kind, 4, j) for kind, j in (("B", 26), ("P0", 26), ("Q0", 25)))
    plan.advance_to(born_b, carrier_b)
    plan.advance_to(("P0", 4, 20), carrier_p)
    plan.advance_to(("Q0", 4, 20), prior_q)
    direct = edge(plan.names[carrier_b], plan.names[carrier_p])
    advance = edge(plan.names[prior_q], plan.e)
    offered, hypotheses = infer(plan.raw)
    assert hypotheses and {direct, advance} <= offered
    claimed = plan.raw | {edge(*direct, plan.next_name)}
    assert advance not in infer(claimed)[0]
    duplicate = claimed | {edge(*advance, plan.next_name + 1)}
    assert not infer(duplicate)[1]
    return {"address": ["Q0", 4, 26], "both_initially_offered": True, "double_claim_rejected": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fair-steps", type=int, default=60)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--extra", type=int, default=25)
    args = parser.parse_args()
    result = {"shortest": check_parser(args.fair_steps, 0), "delay": check_parser(0, args.extra),
              "interventions": check_interventions(args.rounds), "rival_claim": check_rival_claim()}
    print(json.dumps(result, indent=2))
