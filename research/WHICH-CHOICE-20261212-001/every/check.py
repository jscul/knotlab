"""Check the size reader at every birth of prescribed matched schedules."""

import argparse
import copy
import importlib.util
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("physical_path_counts", HERE.parent / "aging/check.py")
A = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(A)
T, R, SPEND = A.T, A.R, A.SPEND
HALF = Fraction(1, 2)


class Support(A.Oracle):
    """Use only support of each unflipped side, rather than counting its fillings."""

    def __init__(self, tree):
        super().__init__(tree)
        self.pairs = {}

    def message(self, v, parent):
        key = v, parent
        if key not in self.messages:
            sides = self.ports(v, (parent,))
            even, odd, move = self.local(v, sides, (sum(s[2] for s in sides) % 2,))
            self.messages[key] = int(bool(even)), int(bool(odd)), move
        return self.messages[key]

    def permitted(self, a, b):
        key = min(a, b), max(a, b)
        if key not in self.pairs:
            self.pairs[key] = self._join(*key)
        return self.pairs[key]

    def _join(self, a, b):
        path = self.path(a, b)
        using = T.I
        for prev, v, nxt in zip([None] + path, path, path[1:] + [None]):
            sides = self.ports(v, (prev, nxt), int(prev is None) + int(nxt is None))
            moves = tuple(1 if w is None else self.message(w, v)[2] for w in (prev, nxt))
            _, common = self.local(v, sides, moves)
            using = tuple(int(bool(x)) for x in T.multiply(using, common))
            if not any(using):
                return False
        return True


def available(tape):
    handles = defaultdict(list)
    for name, holder in sorted(tape.owners.items()):
        handles[holder].append(name)
    return dict(handles)


def groups_by(handles, same):
    todo = set(handles)
    groups = []
    while todo:
        rep = min(todo)
        todo.remove(rep)
        others = {i for i in todo if same(rep, i)}
        todo -= others
        group = (rep, *sorted(others))
        groups.append(tuple(sorted(n for i in group for n in handles[i])))
    return sorted(groups, key=lambda g: (-len(g), g))


def inspect(tape):
    support = Support(tape.tree)
    return support, groups_by(available(tape), support.permitted)


def exchange_classes(tape):
    counts = A.Oracle(tape.tree)
    return groups_by(available(tape), lambda x, y: counts.entry(x, y)[0] == 0)


def exact_pilot_control(tape):
    handles = available(tape)
    support = Support(tape.tree)
    exact = A.Oracle(tape.tree)
    pairs = [pair for pair in combinations_with_replacement(handles, 2) if pair[0] != pair[1] or len(handles[pair[0]]) > 1]
    assert all(support.permitted(*p) == (exact.entry(*p)[0] < HALF) for p in pairs)
    return len(pairs)


def epoch(total):
    n, t = 0, 6
    while total >= 6*(3*t + 14):
        n, t = n+1, 3*t+14
    spent, rem = divmod(total-6*t, 4)
    assert rem == 0 and 0 <= spent < 3*t+21
    return n, t, spent


def prior_sizes_during_expansion(sizes, remaining):
    old = []
    for size in sizes:
        complete, rem = divmod(size, 18)
        if remaining and not rem and 3*complete <= remaining:
            old.append(complete)
            remaining -= 3*complete
        else:
            previous, rem = divmod(size - 4*remaining, 6)
            assert rem == 0 and previous > 0 and remaining < 3*previous
            old.append(previous)
            remaining = 0
    assert remaining == 0
    return old


def decode_checkpoint(unit_sizes, n, expected_total):
    sizes = sorted(unit_sizes, reverse=True)
    assert sum(sizes) == expected_total and sizes[0] > 3**n
    archive = Counter(sizes[1:])
    assert archive.pop(3**n) == 2
    choices = []
    active = 4
    for old_age in reversed(range(n)):
        amount = archive.pop(3**old_age)
        assert amount in (1, 2)
        choice = "X" if amount == 2 else "Y"
        choices.append(choice)
        active = 3*active + (12 if choice == "X" else 13)
    assert not archive and active == sizes[0]
    largest_only = []
    active = sizes[0]
    for _ in range(n):
        bit = active % 3
        assert bit in (0, 1)
        largest_only.append("Y" if bit else "X")
        active = (active-12-bit)//3
    assert active == 4 and largest_only[::-1] == choices
    return ''.join(choices)


def decode_sizes(sizes):
    """Take the current multiset alone. At the fork return the previous word."""
    live = sum(sizes)
    if live < 36:
        assert live in range(8, 36, 4)
        return "", "opening"
    n, t, used = epoch(live)
    sizes = sorted(sizes, reverse=True)
    if used <= 3*t:
        return decode_checkpoint(prior_sizes_during_expansion(sizes, used), n, t), "expansion"

    j = used-3*t
    ready = sizes.copy()
    new = ""
    if j >= 6:
        assert ready.count(2) == 1
        ready.remove(2)
    if j >= 7:
        isolated = ready.count(6)
        assert isolated in (0, 1)
        if isolated:
            ready.remove(6)
        new = "X" if isolated else "Y"
    ready[0] -= 4*j - (2 if j >= 6 else 0) - (6 if new == "X" else 0)
    assert all(x >= 18 and x % 18 == 0 for x in ready)
    word = decode_checkpoint([s//18 for s in ready], n, t)
    return word + new, "choice made" if j == 6 else "replacement"


def recorded(tape, parts, expected_word, expected_sizes, proposed=None):
    sizes = sorted((len(g) for g in parts), reverse=True)
    assert sizes == sorted(expected_sizes, reverse=True), (sizes, expected_sizes, expected_word)
    size_read, stage = decode_sizes(sizes)
    out = {"sizes": sizes, "from_sizes": size_read}
    if proposed is None:
        assert stage != "choice made" and size_read == expected_word, (sizes, size_read, expected_word)
    else:
        assert stage == "choice made" and size_read == expected_word[:-1]
        groups = exchange_classes(tape)
        fives = [g for g in groups if len(g) == 5]
        assert fives == ([tuple(sorted(proposed))] if expected_word[-1] == "Y" else [])
        read = size_read + ("Y" if fives else "X")
        assert read == expected_word
        out["read_with_zero_exchange_classes"] = read
        out["zero_exchange_class_sizes"] = sorted(map(len, groups), reverse=True)
        out["five_name_class"] = fives
    return out


def write(tape, support, inputs, output):
    owners = tuple(tape.owners[n] for n in inputs)
    assert support.permitted(*owners), inputs
    tape.pay(inputs, output)
    return inspect(tape)


def prepare_opening():
    tape = A.Tape((tuple(range(1, 9)),))
    signatures = [[8], [12], [16], [20], [24], [24, 2, 2], [24, 6, 2], [24, 6, 6]]
    support, parts = inspect(tape)
    history = [recorded(tape, parts, "", signatures[0])]
    for i, inputs in enumerate((*R.OPENING, (13, 14))):
        fresh = R.fresh(9 + 6*i)
        support, parts = write(tape, support, inputs, fresh)
        history.append({"pair": inputs, "fresh": fresh, **recorded(tape, parts, "", signatures[i+1])})
    return tape, support, parts, history


def expand_everything(tape, support, initial_parts, word, begin):
    sizes = list(map(len, initial_parts))
    rows = []
    handles = available(tape)
    for index, part in enumerate(initial_parts):
        holders = sorted({tape.owners[n] for n in part}, key=lambda h: handles[h][0])
        for holder in holders:
            assert len(handles[holder]) == 6
            for inputs in SPEND.pairs(tuple(handles[holder])):
                fresh = R.fresh(begin)
                support, components = write(tape, support, inputs, fresh)
                sizes[index] += 4
                rows.append({"phase": "uniform double", "pair": inputs, "fresh": fresh,
                             **recorded(tape, components, word, sizes)})
                begin += 6
            assert all(size in (0, 6) for size in tape.tree[0])
    assert sizes == [3*len(part) for part in initial_parts]
    return support, components, begin, rows


def suffix_schedule(plan, choice, depth):
    rows = [plan.rival[choice], *plan.common[::-1]]
    cleanup = SPEND.local_future(plan, choice, 3000 + 150*depth)
    rows += cleanup[1:] + cleanup[:1]
    assert rows[1].role == "W" and rows[2].role == "V" and rows[-1].role == "K pair"
    return rows


def choice_suffix(tape, initial, first_support, plan, choice, old_word, depth):
    child = copy.copy(tape)
    child.owners = tape.owners.copy()
    support = first_support
    rows = suffix_schedule(plan, choice, depth)
    history = []
    word = old_word + choice
    for j, birth in enumerate(rows, 6):
        if j == 21:
            remaining_pair, = (p for p in parts if len(p) == 2)
            assert remaining_pair == tuple(sorted(birth.pair))
        support, parts = write(child, support, birth.pair, birth.output)
        comparison = {}
        if j == 6:
            other = plan.rival["Y" if choice == "X" else "X"]
            assert set(other.pair) <= child.owners.keys()
            holders = tuple(child.owners[n] for n in other.pair)
            assert not support.permitted(*holders) and A.Oracle(child.tree).entry(*holders)[0] == HALF
            comparison["still_live_refused_rival"] = other.pair
        loose = [2] if j <= 20 else [6]
        if choice == "X" and j >= 7:
            loose.append(6)
        proposed = plan.prep[3].output[1:] if j == 6 else None
        size = initial[0] + 4*j - sum(loose)
        receipt = recorded(child, parts, word, (size, *initial[1:], *loose), proposed)
        history.append({"phase": birth.role, "pair": birth.pair, "fresh": birth.output, **receipt, **comparison})
    sizes = history[-2]["sizes"]
    history[-1]["chances_of_required_pair"] = {"uniform_first_name_then_partner": str(Fraction(2, sum(sizes))),
                                              "uniform_legal_pair": str(Fraction(1, sum(comb(s, 2) for s in sizes)))}
    assert all(size in (0, 6) for size in child.tree[0])
    return child, support, parts, history


def direct_prefix(history):
    state = R.POLICY.seed()
    for item in history:
        trial = R.POLICY.physical.Birth(item.get("phase", "opening"), tuple(item["pair"]), tuple(item["fresh"]))
        state, _ = R.write(state, trial)
    return state


def reordered_controls(history, plan, reference):
    initial = direct_prefix(history)
    results = {}
    for choice, early in (("X", "N"), ("Y", "K pair")):
        schedule = suffix_schedule(plan, choice, 0)
        moved = next(j for j, birth in enumerate(schedule) if birth.role == early)
        variant = schedule.copy()
        variant.insert(1, variant.pop(moved))
        after = initial
        for j, birth in enumerate(variant):
            after, _ = R.write(after, birth)
            if j == 1:
                changed = A.Tape(after.roster)
                _, parts = inspect(changed)
                sizes = sorted(map(len, parts), reverse=True)
        expected = reference[choice][1]["sizes"]
        assert sizes != expected
        endpoint = direct_prefix(history + reference[choice])
        assert set(endpoint.roster) == set(after.roster) and R.exact_equality(endpoint, after)
        try:
            word, _ = decode_sizes(sizes)
        except AssertionError:
            word = None
        assert word == ("Y" if choice == "X" else None)
        results[choice] = {"early_birth_role": early, "early_pair": variant[1].pair,
                           "sizes_after_local_birth_seven": sizes, "registered_sizes": expected,
                           "word_from_changed_sizes": word, "identical_endpoint_full_relation": True}
    return results


def recurrent_word(through, selected_free_bits):
    letters = []
    for i in range(1, through+1):
        if i % 3 == 1:
            bit = selected_free_bits.get(i, "X")
        else:
            j = (i+2)//3
            old = letters[j-1]
            bit = old if i % 3 == 0 else {"X": "Y", "Y": "X"}[old]
        letters.append(bit)
    return ''.join(letters)


def recurrence_controls():
    a, b = recurrent_word(21, {}), recurrent_word(21, {7: "Y"})
    changed = [i for i, (x, y) in enumerate(zip(a, b), 1) if x != y]
    assert changed == [7, 20, 21]
    c, d = recurrent_word(21, {7: "Y"}), recurrent_word(21, {10: "Y"})
    equal_end = [i for i, (x, y) in enumerate(zip(c, d), 1) if x != y]
    assert equal_end == [7, 10, 20, 21] and Counter(c[:19]) == Counter(d[:19]) and c[10:19] == d[10:19]
    return {"free_bit_seven_changed": [a, b], "changed_positions": changed,
            "free_bits_seven_and_ten_swapped": [c, d], "changed_positions_after_swap": equal_end,
            "first_nineteen_same_counts_and_last_nine": c[10:19]}


def check(depth):
    tape, support, parts, opening = prepare_opening()
    todo = {"": (tape, support, parts, 10000)}
    receipts = {}
    completed = {}
    compared = exact_pilot_control(tape)
    controls = None
    for k in range(depth):
        later = {}
        for past, (tape, support, parts, begin) in todo.items():
            support, expanded, begin, rows = expand_everything(tape, support, parts, past, begin)
            active = expanded[0]
            expanded_sizes = list(map(len, expanded))
            handles = available(tape)
            group = tuple(handles[tape.owners[active[0]]])
            assert len(group) == 6 and set(group) <= set(active)
            # This six has both parity sectors. Among its own pairs, u is strictly between their two sector shares.
            holder = tape.owners[group[0]]
            assert HALF < A.Oracle(tape.tree).entry(holder, holder)[1] < Fraction(8, 15)
            plan = R.make_plan(group, k)
            for j, birth in enumerate(plan.prep, 1):
                support, actual = write(tape, support, birth.pair, birth.output)
                predicted = (expanded_sizes[0] + 4*j, *expanded_sizes[1:])
                rows.append({"phase": birth.role, "pair": birth.pair, "fresh": birth.output,
                             **recorded(tape, actual, past, predicted)})
            oracle = A.Oracle(tape.tree)
            offered = {}
            for label, candidate in plan.rival.items():
                holders = tuple(tape.owners[n] for n in candidate.pair)
                exchange_loss = oracle.entry(*holders)[0]
                assert support.permitted(*holders) and exchange_loss < HALF
                offered[label] = {"pair": candidate.pair, "exchange_loss": str(exchange_loss)}
            forks = {}
            for choice in ("X", "Y"):
                name = past + choice
                new, chosen, ending, suffix = choice_suffix(tape, expanded_sizes, support, plan, choice, past, k)
                if k == 0:
                    compared += exact_pilot_control(new)
                later[name] = new, chosen, ending, begin
                forks[choice] = suffix
            assert forks["X"][0]["sizes"] == forks["Y"][0]["sizes"]
            receipts[past or "start"] = {"old_word": past, "entry_six": group,
                                          "common_before_choice": rows, "offered_alternatives": offered,
                                          "choice_suffix": forks}
            if k == 0 and depth >= 2:
                controls = reordered_controls(opening[1:] + rows, plan, forks)
        todo = later
        words = sorted(todo)
        compliant = [w for w in words if w == recurrent_word(len(w), dict(enumerate(w, 1)))]
        completed[k+1] = {"free_at_all_decisions": words, "continuous_preference": compliant}
    cuts = len(opening) + sum(len(r["common_before_choice"]) + sum(map(len, r["choice_suffix"].values()))
                             for r in receipts.values())
    return {"max_choices": depth, "words_by_completed_length": completed, "opening": opening,
            "cuts_scored_including_seed": cuts, "support_integer_agreement_on_control_holder_pairs": compared,
            "epochs": receipts, "reordered_physical_controls": controls, "recurrence_only": recurrence_controls()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, choices=(1, 2, 3), default=2)
    print(json.dumps(check(parser.parse_args().depth), indent=2))
