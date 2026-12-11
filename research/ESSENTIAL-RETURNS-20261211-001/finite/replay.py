"""Replay the local completion tables and a small grown medium from its actual seeds."""

import argparse
import json
import random
from itertools import count, product
from typing import NamedTuple

from pysat.solvers import Solver


WORDS = tuple(product((0, 1), repeat=3))
MIXED = WORDS[1:-1]
CONSTANT = (WORDS[0], WORDS[-1])
ADVANCES = {"H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9),
            "G0": (3, 15), "G1": (3, 21), "P0": (0, 1), "P1": (0, 1),
            "Q0": (0, 1), "Q1": (0, 1), "R0": (1, -5), "R1": (1, -7)}
MEETINGS = [("V", "A", "B"), ("V", "B", "A")]
for e, carrier in ((0, "B"), (1, "A")):
    g, p, q, r = (f"{kind}{e}" for kind in "GPQR")
    MEETINGS.extend(((g, "V", p), (carrier, p, q), (q, g, r), (r, "H", "V")))
SEEDS = (("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14))


class Occurrence(NamedTuple):
    inputs: tuple
    output: tuple


def meeting(kinds, i, j):
    a, b, c = ((k, i, j) for k in kinds)
    return Occurrence((a, b), c)


def advance(block):
    kind, i, j = block
    di, dj = ADVANCES[kind]
    return Occurrence((block,), (kind, i + di, j + dj))


def link(source, target):
    return [target[:k] + source[k:k + 1] + target[k + 1:] for k in range(3)]


def mixed(word):
    return len(set(word)) == 2


def paths(length):
    step = {(x, y) for x, y in product(WORDS, repeat=2) if all(map(mixed, link(x, y)))}
    result = {(x, x) for x in WORDS}
    for _ in range(length):
        result = {(x, z) for x, y in result for z in WORDS if (y, z) in step}
    return result


def literal_meeting_table(length, cut=None):
    """Enumerate private words. A cut can release both constant words or just one."""
    def available(knot, word):
        return mixed(word) or (cut is not None and cut[0] == knot and cut[1] in (None, word))

    private = []
    for p, q, r, q2, r2, p2 in product((0, 1), repeat=6):
        if available("k1", (p2, q, r2)) and available("k2", (p2, q2, r)):
            private.append(((p, q, r), (p, q2, r2), (p2, q2, r2)))
    into = paths(length)
    out = paths(1)
    return {(i, j, o) for i, j, o in product(WORDS, repeat=3)
            if any((i, x) in into and (j, y) in into and (z, o) in out
                   for x, y, z in private)}


def local_tables():
    legacy_adv = paths(2)
    legacy_meet = literal_meeting_table(1)
    mixed_pairs = set(product(MIXED, repeat=2))
    mixed_triples = set(product(MIXED, repeat=3))
    rejected = {pair for pair in product(WORDS, repeat=2)
                if not any((*pair, output) in legacy_meet for output in WORDS)}
    witnesses = {((0, 1, 1), (1, 0, 0)), ((1, 0, 0), (0, 1, 1))}
    assert rejected == witnesses
    rejected_adv = mixed_pairs - legacy_adv
    assert rejected_adv == {(x, tuple(1 - v for v in x)) for x in MIXED}
    assert {x for x, _ in legacy_adv} == set(WORDS)
    assert {x for x, y in legacy_adv if y in MIXED} == set(WORDS)
    assert {(a, b) for a, b, o in legacy_meet if o in MIXED} == set(product(WORDS, repeat=2)) - rejected
    assert len(legacy_meet & mixed_triples) == 168

    padded_adv = paths(4)
    assert paths(3) >= mixed_pairs
    assert padded_adv == {(a, o) for a, o in product(WORDS, repeat=2) if o in MIXED or a == o}
    padded_meet = literal_meeting_table(3)
    assert padded_meet == {(a, b, o) for a, b, o in product(WORDS, repeat=3)
                          if o in MIXED or a == CONSTANT[1 - o[0]] or b == o}
    for knot in ("k1", "k2"):
        assert len(literal_meeting_table(3, cut=(knot, None))) == 512
        for released in CONSTANT:
            table = literal_meeting_table(3, cut=(knot, released))
            extra = {(a, b, CONSTANT[1 - released[0]]) for a, b in product(WORDS, repeat=2)}
            assert table == padded_meet | extra

    # The legacy aliases below eliminate an actual old solution even with a supplied target.
    v, a, b = (0, 1, 1), (0, 0, 1), (1, 0, 0)
    assert (v, a, b) in legacy_meet and (v, b, a) not in legacy_meet
    return {
        "legacy_advance_reuse_mixed": [len(legacy_adv & mixed_pairs), 36],
        "legacy_advance_fresh_any_input": [len({a for a, _ in legacy_adv}), 8],
        "legacy_meeting_reuse_mixed": [len(legacy_meet & mixed_triples), 216],
        "legacy_meeting_fresh_any_inputs": [64 - len(rejected), 64],
        "legacy_meeting_fresh_mixed_inputs": [36 - len(rejected), 36],
        "legacy_meeting_fresh_rejections": [["".join(map(str, word)) for word in pair]
                                           for pair in sorted(rejected)],
        "padded_advance_reuse_mixed": [len(padded_adv & mixed_pairs), 36],
        "padded_meeting_reuse_mixed": [len(padded_meet & mixed_triples), 216],
        "padded_advance_any_words": [len(padded_adv), 64],
        "padded_meeting_any_words": [len(padded_meet), 512],
        "padded_meeting_after_either_full_cut": [512, 512],
    }


class Medium:
    def __init__(self, seeds):
        self.names = count(1)
        self.blocks = {block: self.new_triple() for block in seeds}
        self.seed_knots = tuple(self.blocks.values())
        self.knots = {}
        self.k2 = {}

    def new_triple(self):
        return tuple(next(self.names) for _ in range(3))

    def write(self, action, padded=True):
        if action.output not in self.blocks:
            self.blocks[action.output] = self.new_triple()
        output = self.blocks[action.output]
        inputs = [self.blocks[key] for key in action.inputs]

        def chain(source, target, n):
            blocks = [source] + [self.new_triple() for _ in range(n - 1)] + [target]
            return [knot for a, b in zip(blocks, blocks[1:]) for knot in link(a, b)]

        if len(inputs) == 1:
            rows = chain(inputs[0], output, 4 if padded else 2)
        else:
            p, q, r = self.new_triple()
            p2, q2, r2 = self.new_triple()
            x, y, z = (p, q, r), (p, q2, r2), (p2, q2, r2)
            k1, k2 = (p2, q, r2), (p2, q2, r)
            rows = chain(inputs[0], x, 3 if padded else 1)
            rows += chain(inputs[1], y, 3 if padded else 1) + link(z, output) + [k1, k2]
            self.k2[action] = k2
        self.knots[action] = rows

    def solver(self, cuts=(), repairs=(), one_polarity=None, omit=None):
        deleted = {self.k2[cut] for cut in cuts}
        rows = [*self.seed_knots, *(k for group in self.knots.values() for k in group),
                *(self.blocks[repair] for repair in repairs)]
        solver = Solver(name="cadical195")
        for row in rows:
            if row == omit or (row in deleted and one_polarity is None):
                continue
            if row not in deleted or one_polarity != 0:
                solver.add_clause(row)
            if row not in deleted or one_polarity != 1:
                solver.add_clause([-name for name in row])
        return solver


def pins(block, word):
    return [name if bit else -name for name, bit in zip(block, word)]


def possible(medium, assumptions, **options):
    with medium.solver(**options) as solver:
        return solver.solve(assumptions=[bit for block, word in assumptions.items()
                                        for bit in pins(medium.blocks[block], word)])


def seed_witnesses():
    a, v, b = ("A", 1, 5), ("V", 1, 5), ("B", 1, 5)
    forward = meeting(("V", "A", "B"), 1, 5)
    reverse = meeting(("V", "B", "A"), 1, 5)
    results = {}
    for padded in (False, True):
        prior = Medium(SEEDS)
        for j in range(5):
            prior.write(advance(("V", 1, j)), padded=padded)
        fresh_witness = {v: (0, 1, 1), a: (1, 0, 0)}
        assert possible(prior, fresh_witness)
        prior.write(forward, padded=padded)
        assert possible(prior, fresh_witness) is padded
        reverse_witness = {v: (0, 1, 1), a: (0, 0, 1), b: (1, 0, 0)}
        assert possible(prior, reverse_witness)
        prior.write(reverse, padded=padded)
        assert possible(prior, reverse_witness) is padded
        results["padded" if padded else "legacy"] = {
            "old_words_survive_fresh_product": padded,
            "old_words_survive_reused_reverse": padded,
        }
    return results


def omitted_knot_witnesses():
    cases = (advance(("H", 0, 0)), meeting(("V", "A", "B"), 1, 5))
    results = {}
    for padded in (False, True):
        counts = {"fresh": [], "reused": []}
        for reused in (False, True):
            for action in cases:
                old_blocks = (*action.inputs, action.output) if reused else action.inputs
                sample = Medium(old_blocks)
                sample.write(action, padded=padded)
                for row in sample.knots[action]:
                    with sample.solver(omit=row) as solver:
                        assert solver.solve(assumptions=pins(row, (0, 0, 0))), (action, row)
                counts["reused" if reused else "fresh"].append(len(sample.knots[action]))
        results["padded" if padded else "legacy"] = counts
    return results


def single_input_controls():
    v, a, b = ("V", 1, 0), ("A", 1, 0), ("B", 1, 0)
    action = meeting(("V", "A", "B"), 1, 0)
    sample = Medium(SEEDS)
    sample.blocks[a] = sample.new_triple()
    sample.write(action)
    assert possible(sample, {v: (0, 1, 1), a: (0, 0, 0), b: (0, 0, 0)})
    assert word_counts(sample, [b]) == [8]
    sample.write(Occurrence((v,), a))  # A synthetic copy of mixedness, absent from the rules.
    assert word_counts(sample, [b]) == [6]
    return {"free_input_target_words": 8, "copied_input_target_words": 6}


def fixed_rules(imax, jmax):
    rules = []
    for i, j in product(range(imax + 1), range(jmax + 1)):
        for kind, (di, dj) in ADVANCES.items():
            if 0 <= i + di <= imax and 0 <= j + dj <= jmax:
                rules.append(Occurrence(((kind, i, j),), (kind, i + di, j + dj)))
        for a, b, c in MEETINGS:
            rules.append(Occurrence(((a, i, j), (b, i, j)), (c, i, j)))
    return rules


def closure(rules, cuts=(), repairs=()):
    cuts = set(cuts)
    made = set(SEEDS) | set(repairs)
    while True:
        more = {action.output for action in rules if action not in cuts and made.issuperset(action.inputs)}
        if more <= made:
            return made
        made.update(more)


def from_seeds(imax, jmax, order, reuse=True, delayed=None):
    medium = Medium(SEEDS)
    queued = set()
    pending = []
    rng = random.Random(20261211)

    def offer(action):
        _, i, j = action.output
        if action not in queued and 0 <= i <= imax and 0 <= j <= jmax:
            if all(key in medium.blocks for key in action.inputs):
                queued.add(action)
                pending.append(action)

    def supplied(block):
        offer(advance(block))
        kind, i, j = block
        for kinds in MEETINGS:
            if kind in kinds[:2]:
                offer(meeting(kinds, i, j))

    for seed in SEEDS:
        supplied(seed)
    while pending:
        position = rng.randrange(len(pending)) if order == "shuffled" else {"fifo": 0, "lifo": -1}[order]
        action = pending.pop(position)
        if action == delayed and action.output not in medium.blocks:
            # A finite postponement specific to the fresh-target control.
            assert pending, "expected another way to publish the delayed target"
            pending.insert(0 if order == "lifo" else len(pending), action)
            continue
        fresh = action.output not in medium.blocks
        if reuse or fresh:
            medium.write(action)
        if fresh:
            supplied(action.output)
    return medium


def read_primary(medium, solver):
    return {key for key, block in medium.blocks.items()
            if not any(solver.solve(assumptions=pins(block, word)) for word in CONSTANT)}


def word_counts(medium, targets, **options):
    with medium.solver(**options) as solver:
        return [sum(solver.solve(assumptions=pins(medium.blocks[key], word)) for word in WORDS)
                for key in targets]


def sample_replay(imax, jmax):
    assert imax >= 2 and jmax >= 14
    full = fixed_rules(imax, jmax)
    intact = closure(full)
    enabled = {rule for rule in full if intact.issuperset(rule.inputs)}
    selected = meeting(("V", "A", "B"), 1, 5)
    reverse = meeting(("V", "B", "A"), 1, 5)
    pulse = ("V", 2, 0)
    targets = [selected.output, pulse]
    variants = [((), ()), ((selected,), ()), ((reverse,), ()),
                ((selected,), (pulse,)), ((selected,), (selected.output,))]
    if imax >= 4 and jmax >= 20:
        targets.append(("V", 4, 0))
        variants.append(((selected, meeting(("V", "B", "A"), 2, 14)), ()))
    if imax >= 8 and jmax >= 26:
        sibling = meeting(("V", "A", "B"), 2, 8)
        second = meeting(("V", "B", "A"), 2, 14)
        third = meeting(("V", "A", "B"), 4, 20)
        variants.extend((((second,), ()), ((second,), (("V", 4, 0),)),
                         ((second,), (second.output,)), ((third,), ()),
                         ((sibling,), ()), ((sibling, third), ())))
    output = {"bounds": [imax, jmax], "main_blocks": len(intact), "occurrences": len(enabled),
              "fair_orders": ["fifo", "lifo", "shuffled (seed 20261211)"], "reads": []}
    for order in ("fifo", "lifo", "shuffled"):
        medium = from_seeds(imax, jmax, order)
        assert set(medium.blocks) == intact and set(medium.knots) == enabled
        assert medium.blocks[("A", 1, 5)] != medium.blocks[("G0", 1, 5)]
        rows = [*medium.seed_knots, *(k for group in medium.knots.values() for k in group)]
        assert len(rows) == len(set(rows))
        for cuts, repairs in variants:
            expected = closure(full, cuts, repairs)
            assert expected <= intact
            with medium.solver(cuts=cuts, repairs=repairs) as solver:
                assert read_primary(medium, solver) == expected, (order, cuts, repairs)
            if order == "fifo":
                counts = word_counts(medium, targets, cuts=cuts, repairs=repairs)
                assert counts == [6 if key in expected else 8 for key in targets]
                output["reads"].append({"cuts": list(cuts), "repairs": list(repairs), "word_counts": counts})
        partial = word_counts(medium, targets[:2], cuts=(selected,), one_polarity=0)
        assert partial == [7, 7]
    output["reading_targets"] = targets
    output["one_polarity_cut_words"] = partial
    output["physical_knots"] = len(rows)

    if imax >= 8 and jmax >= 26:
        alternative = meeting(("B", "P0", "Q0"), 4, 26)
        cut = meeting(("V", "A", "B"), 4, 20)
        medium = from_seeds(imax, jmax, "fifo", reuse=False, delayed=alternative)
        expected = closure(full, (cut,))
        assert set(medium.blocks) == intact and alternative not in medium.knots
        assert alternative.output in expected
        counts = word_counts(medium, [*alternative.inputs, alternative.output], cuts=(cut,))
        assert counts == [6, 6, 8]
        output["fresh_only_loses_alternative"] = {"meeting": alternative, "cut": cut, "word_counts": counts}
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--imax", type=int, default=8)
    parser.add_argument("--jmax", type=int, default=30)
    arguments = parser.parse_args()
    print(json.dumps({"local": local_tables(), "seed_witnesses": seed_witnesses(),
                      "essential_knots_advance_and_meeting": omitted_knot_witnesses(),
                      "single_input_controls": single_input_controls(),
                      "bounded_replay": sample_replay(arguments.imax, arguments.jmax)}, indent=2))
