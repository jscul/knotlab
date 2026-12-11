"""Read the candidates in the predecessor's two saved physical choices."""

import argparse
import json
import random
import sys
from dataclasses import dataclass
from itertools import product
from pathlib import Path

from pysat.solvers import Solver


ROOT = Path(__file__).resolve().parents[3]
PREVIOUS = ROOT / "research" / "RELATION-RETURNS-20261211-001"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(PREVIOUS))
from knotlab.knots import check_knot
from knotlab.relations import Relation
from whole import Trace, physical, read_knots, selected


BIT_WORDS = {n: tuple(product((0, 1), repeat=n)) for n in range(2, 6)}
INPUTS = BIT_WORDS[4]


@dataclass(frozen=True)
class Maker:
    output: int
    rows: tuple

    @property
    def private(self):
        name, = set(self.rows[0]) & set(self.rows[1])
        return name

    @property
    def inputs(self):
        return tuple(name for name in self.rows[0] if name != self.private)

    @property
    def finishing(self):
        name, = set(self.rows[1]) - {self.private, self.output}
        return name

    @property
    def visible(self):
        return (self.finishing, *self.inputs, self.output)


def saved_choice(start, t):
    trace = Trace(cyclic=start == 5).line(t.bit_length(), off_branch=True)
    x = selected(t)[2]
    y = ("A", 2, 8)
    prior = sorted((k for k in trace.raw if max(k) <= trace.name(x) - 2), key=max)
    order = [*prior, *trace.birth[y].knots, *trace.birth[x].knots]
    labels = {trace.a: 1, trace.b: 2}
    history = []
    for index, (u, v, fresh) in enumerate(order):
        assert u in labels and v in labels and fresh not in labels
        labels[fresh] = index + 3
        pair = (labels[u], labels[v])
        if index:
            assert frozenset(pair) in read_knots(history, seed_count=start).pairs
        history.append((*pair, labels[fresh]))
    reading = read_knots(history, seed_count=start)
    assert len(reading.assignments) == 1
    makers = tuple(Maker(labels[trace.name(tag)],
                         tuple(tuple(labels[name] for name in row) for row in trace.birth[tag].knots))
                   for tag in (x, y))

    def earlier(limit):
        visible = [trace.a, trace.name(("H", 1, 0))]
        for n in range(limit.bit_length() - 1):
            p = 1 << n
            e, j, tag = selected(p)
            visible.append(trace.name(tag))
            visible.extend(trace.name((f"R{e}", p + k, (j // p) * (p - k))) for k in (1, 2) if k < p)
        return tuple(labels[name] for name in [*visible, trace.name(("H", limit, 0))])

    lists = (earlier(t // 2), earlier(t))
    h = labels[trace.name(("H", t, 0))]
    # This is the saved comparison's coordinate order. The chooser will use
    # membership alone and is checked after changing every physical name.
    old = (*lists[1][:-1], lists[0][-1], lists[1][-1])
    assert set(old) == set(lists[0]) | set(lists[1]) and len(set(old)) == len(old)
    ref = next(entry for entry in json.loads((PREVIOUS / "partners.json").read_text())
               if entry["start"] == start and entry["T"] == t)
    assert list(old) == ref["joint_observation"] and len(history) == ref["knots"]
    assert ref["offered"] == [h, makers[0].output] and ref["refused"] == [h, makers[1].output]
    assert [frozenset((h, maker.output)) in reading.pairs for maker in makers] == [True, False]
    assert set(makers[0].visible).intersection(makers[1].visible) == {labels[trace.a]}
    assert set(history[-4:]) == {row for maker in makers for row in maker.rows}
    fresh_maker_names = {name for maker in makers for name in (maker.private, maker.output)}
    assert len(fresh_maker_names) == 4 and all(not fresh_maker_names.intersection(row) for row in history[:-4])
    assert all(fresh_maker_names.isdisjoint(maker.inputs) for maker in makers)
    return history, lists, old, makers, h, ref["old_admitted"]


def signed(names, word):
    return [name if bit else -name for name, bit in zip(names, word, strict=True)]


def short_words(solver, names):
    return {word for word in BIT_WORDS[len(names)] if solver.solve(assumptions=signed(names, word))}


def table_check(words, width):
    variables = tuple("c" + str(i) for i in range(width))
    relation = Relation(variables, frozenset(tuple(bool(b) for b in word) for word in words))
    verdict = check_knot(relation, variables[:-1], variables[-1])
    assert verdict.is_knot and verdict.minimum_width == width
    assert all(len({w[:k] + w[k + 1:] for w in words}) == 2**(width - 1) for k in range(width))
    return {"K1": verdict.binding, "K2": verdict.loss_on_erasure, "K3": verdict.coexistence,
            "word_count": len(words)}


def maker_tables(history, makers):
    measurements = []
    expected = {word for word in BIT_WORDS[4] if word[1:] != (1 - word[0], 1 - word[0], word[0])}
    expected_private = {(a, c, u, r, d) for a, c, u, r, d in BIT_WORDS[5]
                        if len({c, u, d}) == 2 and len({d, a, r}) == 2}
    with Solver(name="glucose4", bootstrap_with=physical(history)) as full:
        for maker in makers:
            names = maker.visible
            literal = (*names, maker.private)
            with Solver(name="glucose4", bootstrap_with=physical(maker.rows)) as local:
                table = short_words(local, names)
                private = short_words(local, literal)
            assert table == short_words(full, names)
            assert private == short_words(full, literal)
            assert table == expected and private == expected_private
            assert len(private) == 18 and {word[:-1] for word in private} == table
            knots = []
            for row in maker.rows:
                words = short_words(full, row)
                assert words == set(BIT_WORDS[3][1:-1])
                knots.append(table_check(words, 3))
            measurements.append({"public": table_check(table, 4), "private_words": len(private),
                                 "physical_knots": knots})
    return table, private, measurements


def base_tables(history, old, makers):
    names = tuple(name for maker in makers for name in maker.inputs)
    assert len(set(names)) == 4 and set(names).isdisjoint(old)
    bits = [signed(names, word) for word in INPUTS]
    allowed = {}
    with Solver(name="glucose4", bootstrap_with=physical(history[:-4])) as solver:
        for word in product((0, 1), repeat=len(old)):
            old_literals = signed(old, word)
            if solver.solve(assumptions=old_literals):
                mask = sum(1 << k for k, literals in enumerate(bits)
                           if solver.solve(assumptions=[*old_literals, *literals]))
                assert mask
                allowed[word] = mask
    return allowed


def patterns(mask):
    return [word for k, word in enumerate(INPUTS) if mask >> k & 1]


def separate_join(table):
    joined = {}
    for old, mask in table.items():
        inputs = patterns(mask)
        one = {word[:2] for word in inputs}
        other = {word[2:] for word in inputs}
        joined[old] = sum(1 << k for k, word in enumerate(INPUTS) if word[:2] in one and word[2:] in other)
    return joined


def comparison_counts(tables, public, private, a_index):
    public_weight = {(a, c, u): sum((a, c, u, r) in public for r in (0, 1))
                     for a, c, u in BIT_WORDS[3]}
    private_weight = {(a, c, u): sum((a, c, u, r, d) in private for r, d in BIT_WORDS[2])
                      for a, c, u in BIT_WORDS[3]}
    out = {}
    for mode, table in tables.items():
        counts = [0, 0, 0]
        single_public = [0, 0]
        single_private = [0, 0]
        swaps = [[0, 0], [0, 0]]
        witnesses = [None, None]
        for old, mask in table.items():
            a = old[a_index]
            inputs = patterns(mask)
            for index in (0, 1):
                options = {word[2 * index:2 * index + 2] for word in inputs}
                single_public[index] += sum(public_weight[(a, *pair)] for pair in options)
                single_private[index] += sum(private_weight[(a, *pair)] for pair in options)
            for x, y, u, v in inputs:
                wp = public_weight[a, x, y] * public_weight[a, u, v]
                wd = private_weight[a, x, y] * private_weight[a, u, v]
                counts[0] += 1
                counts[1] += wp
                counts[2] += wd
                for k, word in enumerate(((u, v, x, y), (v, u, y, x))):
                    position = 8 * word[0] + 4 * word[1] + 2 * word[2] + word[3]
                    if not mask >> position & 1:
                        swaps[k][0] += wp
                        swaps[k][1] += wd
                        if witnesses[k] is None:
                            witnesses[k] = {"old": old, "inputs": (x, y, u, v), "swapped_inputs": word}
        out[mode] = {"old_and_inputs_words": counts[0], "public_words": counts[1], "private_words": counts[2],
                     "public_single_maker_words": single_public, "private_single_maker_words": single_private,
                     "candidate_swaps": [{"public_words_sent_to_missing": pp, "private_words_sent_to_missing": dd,
                                          "witness": witness}
                                         for (pp, dd), witness in zip(swaps, witnesses, strict=True)]}
    return out


def conclusions(lists, groups, permits):
    """Only the earlier membership and the two unlabeled making groups enter."""
    old = set(lists[0]) | set(lists[1])
    shared, = old & set.intersection(*(set(group) for group in groups.values()))
    inputs = {out: set(group) - {shared, out} for out, group in groups.items()}
    assert all(len(pair) == 2 for pair in inputs.values())
    result = {}
    by_sign = {}
    no_rival = {}
    for sign in (0, 1):
        opposite = 1 - sign
        fixed = {name: (sign if name == shared else opposite) for name in old}
        assert permits(fixed)
        passes = set()
        baseline = set()
        for out, pair in inputs.items():
            rival, = set(inputs) - {out}
            unconditioned = sorted(name for name in pair if not permits({**fixed, name: sign}))
            conditioned = {}
            for premise in inputs[rival]:
                values = {**fixed, premise: opposite}
                nonempty = permits(values)
                forced = sorted(name for name in pair if nonempty and not permits({**values, name: sign}))
                conditioned[premise] = {"nonempty": nonempty, "forced": forced}
            if unconditioned:
                baseline.add(out)
            if any(entry["forced"] for entry in conditioned.values()):
                passes.add(out)
            result.setdefault(out, {})[sign] = {"without_rival": unconditioned, "with_rival": conditioned}
        by_sign[sign] = sorted(passes)
        no_rival[sign] = sorted(baseline)
    result["passes_with_rival"] = by_sign
    result["passes_without_rival"] = no_rival
    result["chosen"] = by_sign[0][0] if len(by_sign[0]) == 1 and by_sign[0] == by_sign[1] else None
    return result


def permits_table(table, old, makers):
    inputs = tuple(name for maker in makers for name in maker.inputs)

    def permits(partial):
        fixed = tuple(partial[name] for name in old)
        mask = table.get(fixed, 0)
        return any(all(name not in partial or partial[name] == bit for name, bit in zip(inputs, word, strict=True))
                   for word in patterns(mask))

    return permits


def exchange_maps(makers):
    x, y = makers
    rows = {frozenset(row) for maker in makers for row in maker.rows}
    swaps = []
    for right in (y.inputs, y.inputs[::-1]):
        pairs = [*zip(x.inputs, right, strict=True), (x.output, y.output), (x.private, y.private)]
        moves = {name: other for pair in pairs for name, other in (pair, pair[::-1])}
        assert {frozenset(moves.get(name, name) for name in row) for row in rows} == rows
        swaps.append(moves)
    return swaps


def literal_counts(solver, names, swaps):
    admitted = {index for index, word in enumerate(product(*[(-name, name) for name in names]))
                if solver.solve(assumptions=word)}
    place = {name: len(names) - k - 1 for k, name in enumerate(names)}
    counts = []
    for swap in swaps:
        transitions = [(place[name], 1 << place[other]) for name, other in swap.items() if name in place]
        fixed = ~sum(1 << position for position, _ in transitions)
        outside = 0
        for word in admitted:
            changed = (word & fixed) | sum(mask for position, mask in transitions if word >> position & 1)
            outside += changed not in admitted
        counts.append(outside)
    return {"words": len(admitted), "swaps_to_missing": counts}


def compare_literal_and_renaming(start, t, history, lists, old, makers, h, expected, direct):
    groups = {maker.output: maker.visible for maker in makers}
    swaps = exchange_maps(makers)
    with Solver(name="glucose4", bootstrap_with=physical(history)) as solver:
        def permits(partial):
            return solver.solve(assumptions=[name if bit else -name for name, bit in partial.items()])
        observed = conclusions(lists, groups, permits)
        assert observed == expected
        names = (*old, *(name for maker in makers for name in (*maker.inputs, maker.output)))
        measured = {"public": literal_counts(solver, names, swaps)} if "public" in direct else {}
        if "private" in direct:
            measured["private"] = literal_counts(solver, (*names, *(maker.private for maker in makers)), swaps)
    rng = random.Random(622 + start + t)
    pool = list(range(1, len(history) + 3))
    moved = pool.copy()
    rng.shuffle(moved)
    mapping = dict(zip(pool, moved))
    previous = {new: name for name, new in mapping.items()}
    other = [tuple(mapping[name] for name in row[::-1]) for row in history]
    rng.shuffle(other)
    candidate_sets = {mapping[maker.output]: tuple(mapping[n] for n in maker.visible[::-1]) for maker in makers[::-1]}
    changed_lists = tuple(tuple(mapping[n] for n in row[::-1]) for row in lists[::-1])
    with Solver(name="glucose4", bootstrap_with=physical(other)) as solver:
        def permits(partial):
            return solver.solve(assumptions=[name if bit else -name for name, bit in partial.items()])
        transported = conclusions(changed_lists, candidate_sets, permits)
    assert previous[transported["chosen"]] == expected["chosen"]
    for sign in (0, 1):
        assert sorted(previous[n] for n in transported["passes_without_rival"][sign]) == expected["passes_without_rival"][sign]
        for out in groups:
            local = transported[mapping[out]][sign]
            reference = expected[out][sign]
            assert sorted(previous[n] for n in local["without_rival"]) == reference["without_rival"]
            for premise, entry in local["with_rival"].items():
                actual = {"nonempty": entry["nonempty"], "forced": sorted(previous[n] for n in entry["forced"])}
                assert actual == reference["with_rival"][previous[premise]]
    reread = read_knots(other, seed_count=start)
    assert [frozenset((mapping[h], mapping[maker.output])) in reread.pairs for maker in makers] == [True, False]
    return measured


def examine(start, t):
    history, lists, old, makers, h, old_count = saved_choice(start, t)
    public, private, physical_checks = maker_tables(history, makers)
    table = base_tables(history, old, makers)
    assert len(table) == old_count
    isolated = {word: (1 << len(INPUTS)) - 1 for word in table}
    joined = separate_join(table)
    variants = {"isolated_makers_and_old": isolated, "old_joined_to_each_maker_separately": joined,
                "joint_across_both_makers": table}
    counts = comparison_counts(variants, public, private, old.index(makers[0].finishing))
    groups = {maker.output: maker.visible for maker in makers}
    rules = {key: conclusions(lists, groups, permits_table(words, old, makers)) for key, words in variants.items()}
    joint = rules["joint_across_both_makers"]
    assert joint["chosen"] == makers[0].output
    assert rules["isolated_makers_and_old"]["chosen"] is None
    direct = {"public", "private"} if t <= 8 else set()
    measured = compare_literal_and_renaming(start, t, history, lists, old, makers, h, joint, direct)
    actual_joint = counts["joint_across_both_makers"]
    for mode, found in measured.items():
        assert found["words"] == actual_joint[mode + "_words"]
        assert found["swaps_to_missing"] == [s[mode + "_words_sent_to_missing"] for s in actual_joint["candidate_swaps"]]
    report = {"T": t, "start": start, "written_knots": len(history), "earlier_readings": lists, "old_order": old,
              "old_allowed_words": old_count, "previous_output": h,
              "makers": [{"output": maker.output, "inputs": maker.inputs, "private": maker.private, "rows": maker.rows}
                         for maker in makers], "unordered_reader_offers": [True, False],
              "maker_knot_checks": physical_checks, "counts": counts, "label_free_rule": rules,
              "direct_literal_counts": measured, "relabel_and_reverse_inputs_agree": True}
    return report, table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--T", nargs="+", choices=(4, 8, 16), type=int, default=(4, 8, 16))
    parser.add_argument("--starts", nargs="+", choices=(5, 6), type=int, default=(5, 6))
    args = parser.parse_args()
    results = []
    for t in args.T:
        first = None
        same_table = None
        reports = []
        for start in args.starts:
            report, table = examine(start, t)
            if first is None:
                first = table
            else:
                same_table = table == first
            reports.append(report)
        for report in reports:
            report["same_ordered_input_projection_across_starts"] = same_table
        results.extend(reports)
    print(json.dumps(results, indent=2))
