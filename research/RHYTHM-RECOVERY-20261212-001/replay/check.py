"""Independently replay every interruption class and the current-record reader."""

import argparse
import importlib.util
import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


OLD = load("previous_physical_choice_replay", HERE.parents[1] / "CHOOSING-PARTNERS-20261212-001/replay/check.py")
S, Y, Z, A, B, F, G, U, V, H = range(10)
ROLE_LABELS = ("S", "Y", "Z", "A", "B", "F", "G", "U", "V", "H")


def named(i):
    return ROLE_LABELS[i] if i < len(ROLE_LABELS) else i + 1


def actual_lineage(rows):
    made = {}
    parents = []
    lineage = []
    for index, row in enumerate(rows):
        direct = tuple(made[x] for x in row if x in made)
        assert len(direct) == (2 if index else 0)
        parents.append(direct)
        lineage.append(set(direct) | set().union(*(lineage[i] for i in direct)))
        for x in row:
            made.setdefault(x, index)
    return parents, lineage


def available(tape, holder):
    return tuple(sorted(tape.live & set(tape.roster[holder])))


def pair_options(tape, i, j):
    a, b = available(tape, i), available(tape, j)
    return set(combinations(a, 2)) if i == j else {tuple(sorted(p)) for p in product(a, b)}


def pair_key(groups):
    return tuple(sorted(tuple(sorted(g)) for g in groups))


def opening():
    tapes, (f, g) = OLD.union_initial()
    tape = tapes[1]
    before = tape.copy()
    assert (tape.roster[F][2:], tape.roster[G][2:]) == (f, g)
    assert OLD.groups_can_meet(tape, f, g)
    OLD.advance(tape, (f[0], g[0]), "first opening cross")
    OLD.advance(tape, (f[1], g[1]), "second opening cross")
    OLD.raw_agreement(tape)
    assert len(tape.roster) == 9
    return before, tape


def interruption_classes(tape):
    inc = OLD.Incidence(tape.roster)
    group = inc.automorphisms()
    originals = {frozenset(row): i for i, row in enumerate(tape.roster)}
    actual_role = [originals[frozenset(row)] for row in inc.rows]
    for m in group:
        witness = {actual_role[i]: actual_role[j] for i, j in enumerate(m)}
        assert witness[F] == F and witness[G] == G and {witness[U], witness[V]} == {U, V}
    hole = tape.dd.negate(tape.allowed)
    legal = set()
    receipts = []
    for _, variants in inc.patterns(group):
        sample = min(variants)
        actual = OLD.trial_verdict(tape, sample)
        assert actual[1:3] == [True, True]
        assert {OLD.has_offer(tape.dd, hole, *pair) for pair in variants} == {actual[0]}
        owners = tuple(sorted(actual_role[i] for i in inc.owner_pair(sample)))
        if actual[0]:
            legal.update(variants)
        fresh = OLD.fresh_from(tape.last, 0)
        for pair in variants:
            mapping = inc.map_pair(sample, pair, group) | dict(zip(fresh, fresh))
            assert frozenset(mapping[n] for n in (*sample, *fresh)) == frozenset((*pair, *fresh))
        receipts.append({"representative": sample, "holder_indices": owners, "holders": [named(i) for i in owners],
                         "all_pairs": sorted(variants), "size": len(variants), "actual_K1_K2_K3": actual,
                         "physical_name_transport_for_every_pair": True})
    assert sum(i["size"] for i in receipts) == len(tape.live) * (len(tape.live) - 1) // 2
    assert legal == tape.offers(tape.live)
    separate = set(available(tape, A))
    assert legal == set(combinations(sorted(separate), 2)) | set(combinations(sorted(tape.live - separate), 2))
    return receipts


def all_comparisons(tape, comparison, expected):
    left, right = comparison
    assert len(left) == len(right) == 6 and set(left).isdisjoint(right)
    assert set(left) | set(right) <= tape.live
    checked = [(a, b) for a, b in product(left, right)]
    missing = tape.dd.negate(tape.allowed)
    actual = [OLD.has_offer(tape.dd, missing, *p) for p in checked]
    assert actual == [expected] * 36
    direct = OLD.trial_verdict(tape, checked[0])
    assert direct == [expected, True, True]
    return {"groups": [left, right], "available_crosses": sum(actual), "pairs_tested": 36,
            "literal_first_pair_K1_K2_K3": direct}


def odd_word(tape, group):
    d = OLD.Diagram()
    hole = d.negate(tape.dd.copy_to(tape.allowed, d))
    odd = d.both(hole, d.parity(group, 1))
    assert odd
    before = sorted(tape.live)
    word = d.example(odd, before)
    pins = dict(zip(before, map(int, word)))
    assert sum(pins[x] for x in group) % 2 == 1 and not tape.dd.evaluate(tape.allowed, pins)
    return {"group": group, "exterior_ones": [n for n in before if pins[n]], "number_of_ones_in_group": sum(pins[x] for x in group)}


class Replay:
    def __init__(self, reader):
        self.reader = reader
        self.checks = 0
        self.offer_receipts = 0
        self.transported_pairs = 0
        self.recoded = 0

    def reader_verdict(self, tape, options, comparisons=()):
        if self.reader is None:
            return
        ordered = [tuple(reversed(row)) for row in reversed(tape.roster)]

        def inspect(rows):
            res = self.reader.read(rows)
            return {tuple(sorted(p)) for p in res["offers"]}, {pair_key(groups) for groups in res["comparisons"]}

        wanted = {pair_key(groups) for groups in comparisons}
        offers, comps = inspect(ordered)
        assert offers == options and comps == wanted, (len(tape.roster), sorted(options), sorted(offers), wanted, comps)
        self.checks += 1
        rng = random.Random(74111 + self.checks)
        used = sorted({i for row in ordered for i in row})
        translation = dict(zip(used, rng.sample(range(1000, 10000), len(used))))
        recoded = [[translation[n] for n in row] for row in ordered]
        rng.shuffle(recoded)
        for row in recoded:
            rng.shuffle(row)
        of, co = inspect(recoded)
        assert of == {tuple(sorted(translation[n] for n in pair)) for pair in options}
        assert co == {pair_key(tuple(tuple(translation[n] for n in g) for g in comp)) for comp in wanted}
        self.recoded += 1

    def certify_options(self, tape, sites, comparisons=()):
        options = set().union(*(pair_options(tape, *g) for g in sites))
        self.reader_verdict(tape, options, comparisons)
        missing = tape.dd.negate(tape.allowed)
        assert all(OLD.has_offer(tape.dd, missing, *pair) for pair in options)
        # Every pair with these holders is obtained by independent swaps of
        # once-used names; build each permutation without using the chronology.
        inc = OLD.Incidence(tape.roster)
        trivial = tuple(range(inc.size))
        for site in sites:
            concrete = pair_options(tape, *site)
            p = min(concrete)
            new = OLD.fresh_from(tape.last, 0)
            for q in concrete:
                mapping = inc.map_pair(p, q, (trivial,)) | dict(zip(new, new))
                assert frozenset(mapping[n] for n in (*p, *new)) == frozenset((*q, *new))
            # Each owner pair is then replayed by take(), including the direct
            # physical K1–K3 projection on its representative.
            self.offer_receipts += 1
        self.transported_pairs += len(options)
        return options


def eligible_pool(tape, parents):
    excluded = parents[H] in ((S, S), (Y, Y), (A, A))
    return tuple(i for i in (U, V, H) if len(available(tape, i)) == 6 and (i != H or not excluded))


def take(tape, i, j, label):
    options = pair_options(tape, i, j)
    consumed = min(options)
    holder = len(tape.roster)
    fresh = OLD.advance(tape, consumed, label)
    return holder, fresh, consumed


def reordered_trial(before, rows):
    """Use the same literal rows in the other order, keeping their fresh names."""
    names = set(n for row in before.roster for n in row)
    live = before.live.copy()
    d = OLD.Diagram()
    result = before.dd.copy_to(before.allowed, d)
    for row in rows:
        p, q = row[:2]
        new = set(row[2:])
        assert {p, q} <= live and not names.intersection(new)
        joined = d.both(result, d.weight(row, OLD.WRITER.PHYSICAL))
        result = d.hide(d.hide(joined, p), q)
        live = (live - {p, q}) | new
        names |= new
        assert result not in (0, 1) and all(d.hide(result, v) == 1 for v in live)
        compact = OLD.Diagram()
        result, d = d.copy_to(result, compact), compact
    return d, result


def compare_last_exchanges(tape, before, cross0, cross1, last):
    a, b, c = (tape.roster[i] for i in (cross0, cross1, last))
    d, alternative = reordered_trial(before, (b, a, c))
    assert alternative == tape.dd.copy_to(tape.allowed, d)
    inc = OLD.Incidence(tape.roster)
    role = [inc.rows.index(tuple(sorted(row))) for row in (a, b, c)]
    assert any((m[role[0]], m[role[1]], m[role[2]]) == (role[1], role[0], role[2]) for m in inc.automorphisms())
    return {"cross_output_knots_swapped": [cross0 + 1, cross1 + 1],
            "physical_parent_rows_identical": True, "projection_unchanged": True,
            "each_terminal_candidate_is_successive_in_one_order": True}


def opening_orders(before, result, holders):
    rows = [result.roster[i] for i in holders]
    count = 0
    for order in permutations(rows):
        d, read = reordered_trial(before, order)
        assert read == result.dd.copy_to(result.allowed, d)
        count += 1
    return {"number_executed": count, "same_exact_reading_on_same_named_knots": True}


def finish(tape, X, helper, merge_trace, pool_at_start, audit):
    phase = []
    while len(available(tape, X)) > 2:
        audit.certify_options(tape, ((X, helper),))
        helper, _, pair = take(tape, X, helper, "tail cross")
        phase.append(pair)
    R = helper
    assert phase
    audit.certify_options(tape, ((X, X),))
    T, _, pair = take(tape, X, X, "last original pair")
    first = (available(tape, R), available(tape, T))
    assert T == R + 1
    refusal = all_comparisons(tape, first, False) | {"stage_knots": len(tape.roster)}
    premise = odd_word(tape, first[0])

    audit.certify_options(tape, ((R, R),), [first])
    D, _, first_double = take(tape, R, R, "return begins with double R")
    audit.certify_options(tape, ((T, T),))
    T_used, _, second_double = take(tape, T, T, "return doubles T")
    before_crosses = tape.copy()
    audit.certify_options(tape, ((R, D),))
    E, _, c0 = take(tape, R, D, "return first cross")
    audit.certify_options(tape, ((R, D),))
    W, _, c1 = take(tape, R, D, "return second cross")
    audit.certify_options(tape, ((R, R),))
    Vnew, _, end = take(tape, R, R, "return last pair")
    assert Vnew == W + 1 and Vnew - H <= 15
    terminal = [(available(tape, e), available(tape, Vnew)) for e in (E, W)]
    audit.reader_verdict(tape, set(), terminal)
    meetings = [all_comparisons(tape, comp, True) for comp in terminal]

    parents, lineage = actual_lineage(tape.roster)
    assert parents[D] == (R, R) and parents[T_used] == (T, T)
    assert all(R in lineage[i] for i in (E, W, Vnew))
    assert all(T not in lineage[i] for i in (E, W, Vnew))
    assert all(lineage[i] & {F, G, U, V} for i in (R, T, E, W, Vnew))
    plausible_openers = list(combinations((U, V, H), 2)) if set(parents[H]) == {F, G} else [(U, V)]
    assert all(set(c) <= lineage[R] for c in plausible_openers)
    excluded = parents[H] in ((S, S), (Y, Y), (A, A))
    assert (H in lineage[R]) == (not excluded) and all((H in lineage[i]) == (not excluded) for i in (E, W, Vnew))
    ancestry = {str(i + 1): {"from": [named(j) for j in sorted(lineage[i] & {F, G, U, V, H})],
                              "uses_first_refusal_group": [x in lineage[i] for x in (R, T)]}
                for i in (R, T, E, W, Vnew)}
    return {"initial_eligible": [named(i) for i in pool_at_start], "tail_original": named(X),
            "merge_inputs": merge_trace, "tail_crosses": phase, "tail_double": pair,
            "refusal": refusal | {"odd_missing_premise_at_first_group": premise},
            "perform_both_first_double_writes": [first_double, second_double], "last_three_return_writes": [c0, c1, end],
            "meeting_candidates": meetings, "meeting_stage_knots": len(tape.roster), "ancestry": ancestry,
            "possible_opening_output_assignments": [[named(i) for i in c] for c in plausible_openers],
            "recovery_births": Vnew - H,
            "last_order_control": compare_last_exchanges(tape, before_crosses, E, W, Vnew), "physical_prefixes": tape.stages}


def recovery(tape, audit):
    parents, _ = actual_lineage(tape.roster)
    pool = eligible_pool(tape, parents)
    assert 1 <= len(pool) <= 3
    X = G if parents[H] == (F, F) else F
    assert 3 <= len(available(tape, X)) <= 4

    def branches(at, active, trace):
        if len(active) == 1:
            yield finish(at, X, active[0], trace, pool, audit)
            return
        sites = list(combinations(active, 2))
        audit.certify_options(at, sites)
        for i, j in sites:
            next_tape = at.copy()
            linked, _, choice = take(next_tape, i, j, "merge two eligible sixes")
            reduced = sorted((set(active) - {i, j}) | {linked})
            yield from branches(next_tape, reduced, trace + [choice])

    return list(branches(tape, pool, []))


def study(pilot, physical_only):
    read_path = HERE.parent / "selection/read.py"
    reader = None if physical_only else load("candidate_current_record_reader", read_path)
    audit = Replay(reader)
    before_openers, reference = opening()
    classes = interruption_classes(reference)
    exchanged_openers = opening_orders(before_openers, reference, (U, V))
    legal = [item for item in classes if item["actual_K1_K2_K3"][0]]
    if pilot:
        requested = {(F, G), (F, F), (A, A), (U, V)}
        legal = [item for item in legal if item["holder_indices"] in requested]
        assert requested == {item["holder_indices"] for item in legal}
    receipts = []
    for event in legal:
        interrupted = reference.copy()
        OLD.advance(interrupted, event["representative"], "external interruption")
        assert len(interrupted.roster) == H + 1
        relabelled_H = opening_orders(before_openers, interrupted, (U, V, H)) if event["holder_indices"] == (F, G) else None
        result = recovery(interrupted, audit)
        receipts.append({"interruption": event["representative"], "interruption_holders": event["holders"],
                         "interruption_class_size": event["size"], "opening_and_interruption_orders": relabelled_H,
                         "all_merge_branches": result})
    return {"opening_roster": reference.roster, "two_opening_orders": exchanged_openers, "all_interruption_classes": classes,
            "class_counts": dict(Counter("legal" if c["actual_K1_K2_K3"][0] else "illegal" for c in classes)),
            "pair_counts": {k: sum(c["size"] for c in classes if c["actual_K1_K2_K3"][0] == (k == "legal"))
                            for k in ("legal", "illegal")},
            "replayed_classes": receipts, "selector_compared": reader is not None,
            "reader_snapshots": audit.checks, "reader_independent_recodings": audit.recoded,
            "certified_representative_offer_choices": audit.offer_receipts, "concrete_name_transports": audit.transported_pairs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--physical-only", action="store_true")
    args = parser.parse_args()
    print(json.dumps(study(args.pilot, args.physical_only), indent=2))
