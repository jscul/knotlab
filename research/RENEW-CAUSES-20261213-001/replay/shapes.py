"""Enumerate the actual marked missing predicate through its first touches."""

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations, combinations_with_replacement
from math import comb


@dataclass(frozen=True)
class Predicate:
    groups: tuple
    words: int

    @property
    def names(self):
        return tuple(name for group in self.groups for name in group)


def initial(q):
    words = ((1 << (1 << q)) - 1) ^ (1 << ((1 << q) - 1)) ^ 1
    return Predicate((tuple(f"T{j}" for j in range(1, q + 1)),), words)


@cache
def low_mask(arity, place):
    """Bits on the assignment indices whose place is zero."""
    width = 1 << place
    all_words = (1 << (1 << arity)) - 1
    return ((1 << width) - 1) * (all_words // ((1 << (2 * width)) - 1))


def single_flip(words, arity, i):
    return bool(words & low_mask(arity, i) & (words >> (1 << i)))


def double_flip(words, arity, i, j):
    a, b = 1 << i, 1 << j
    lo_a, lo_b = low_mask(arity, i), low_mask(arity, j)
    return bool((words & lo_a & lo_b & (words >> (a + b)))
                | (words & ~lo_a & lo_b & (words >> (b - a))))


def swap_invariant(words, arity, i, j):
    a, b = low_mask(arity, i), low_mask(arity, j)
    return ((words & ~a & b) << ((1 << j) - (1 << i))) == words & a & ~b


def coordinates(state):
    result, start = [], 0
    for group in state.groups:
        slots = tuple(range(start, start + len(group)))
        for i, j in zip(slots, slots[1:]):
            assert swap_invariant(state.words, len(state.names), i, j)
        result.append(slots)
        start += len(group)
    return result


def get_bit(buffer, index):
    return bool(buffer[index // 8] & (1 << (index % 8)))


def place_bit(buffer, index):
    buffer[index // 8] |= 1 << (index % 8)


def insert_zero(word, i):
    mask = (1 << i) - 1
    return (word & mask) | ((word & ~mask) << 1)


def both_orientations(state, inputs):
    """Compress the predicate of simultaneous completions to retained positions."""
    rest_count = len(state.names) - len(inputs)
    block = 1 << rest_count
    source = state.words.to_bytes(((1 << len(state.names)) + 7) // 8, "little")
    even, odd = (bytearray((block + 7) // 8) for _ in range(2))
    if len(inputs) == 1:
        i, = inputs
        for word in range(block):
            old = insert_zero(word, i)
            if get_bit(source, old) and get_bit(source, old | (1 << i)):
                place_bit(even, word)
        return int.from_bytes(even, "little")

    i, j = inputs
    a, b = 1 << i, 1 << j
    for word in range(block):
        old = insert_zero(insert_zero(word, i), j)
        if get_bit(source, old) and get_bit(source, old | a | b):
            place_bit(even, word)
        if get_bit(source, old | a) and get_bit(source, old | b):
            place_bit(odd, word)
    sections = [int.from_bytes(words, "little") for words in (even, odd)]
    result = 0
    for out in range(1, 63):
        result |= sections[1 ^ (out.bit_count() & 1)] << (out * block)
    return result


def update(state, inputs, fresh):
    names = set(state.names[i] for i in inputs)
    groups = tuple(tuple(name for name in group if name not in names) for group in state.groups)
    groups = tuple(group for group in groups if group)
    if len(inputs) == 2:
        groups += (tuple(f"{fresh}{j}" for j in range(1, 7)),)
    words = both_orientations(state, inputs)
    assert bool(words) == (single_flip(state.words, len(state.names), *inputs) if len(inputs) == 1
                           else double_flip(state.words, len(state.names), *inputs))
    return Predicate(groups, words)


def absent_singles(state):
    return tuple(name for i, name in enumerate(state.names) if not single_flip(state.words, len(state.names), i))


def absent_doubles(state):
    return tuple((state.names[i], state.names[j]) for i, j in combinations(range(len(state.names)), 2)
                 if not double_flip(state.words, len(state.names), i, j))


def options(state, fresh):
    slots = coordinates(state)
    for a in slots:
        yield f"S({state.names[a[0]][0]})", a[:1], len(a), update(state, a[:1], fresh)
    for a, b in combinations_with_replacement(slots, 2):
        left, right = state.names[a[0]][0], state.names[b[0]][0]
        if a == b and len(a) < 2:
            continue
        inputs = a[:2] if a == b else (a[0], b[0])
        count = comb(len(a), 2) if a == b else len(a) * len(b)
        yield f"D({left}{right})", inputs, count, update(state, inputs, fresh)


def group_sizes(state):
    return {group[0][0]: len(group) for group in state.groups}


def census(state, fresh):
    by_type = {"single": Counter(), "double": Counter()}
    entries = {}
    for step, inputs, count, child in options(state, fresh):
        kind = "single" if len(inputs) == 1 else "double"
        slots = tuple(state.names[i] for i in inputs)
        if not child.words:
            stats = {"legal": False}
            by_type[kind]["unavailable"] += count
        else:
            detached = absent_singles(child)
            assert len(detached) % 2 == 0, (step, slots, detached)
            stats = {"legal": True, "resulting_groups": group_sizes(child),
                     "resulting_word_count": child.words.bit_count(), "t": len(detached),
                     "marks_without_single_flip": detached}
            by_type[kind][str(len(detached))] += count
        entries[step] = {"representative_input": slots, "multiplicity": count, **stats}
    assert sum(by_type["single"].values()) == len(state.names)
    assert sum(by_type["double"].values()) == comb(len(state.names), 2)
    return {"groups": group_sizes(state), "word_count": state.words.bit_count(),
            "without_single_flip_before": absent_singles(state),
            "without_double_flip_before": absent_doubles(state),
            "counts_by_t": by_type, "classes": entries}


def proof_formulas(history, state):
    """Independently score the published first- and second-touch expressions."""
    sizes = group_sizes(state)

    def matches(word):
        groups = {}
        for label, n in sizes.items():
            groups[label] = (word & ((1 << n) - 1)).bit_count()
            word >>= n
        mixed = lambda letter: 0 < groups[letter] < sizes[letter]
        parity = lambda letter: groups[letter] % 2
        t, u, k = (groups.get(letter, 0) for letter in "TUK")
        if history in ("S(T)", "S(T)/S(T)"):
            return mixed("T")
        if history in ("D(TT)", "S(T)/D(TT)", "D(TT)/S(T)"):
            return mixed("U") and (parity("U") == 0 or mixed("T"))
        if history == "D(TT)/S(U)":
            return mixed("U") and mixed("T")
        if history == "D(TT)/D(TT)":
            return mixed("U") and mixed("K") and not (u % 2 and k % 2)
        if history == "D(TT)/D(TU)":
            return mixed("U") and mixed("K") and 0 < t + ((u + k) % 2) < 3
        if history == "D(TT)/D(UU)":
            return (mixed("K") and (mixed("U") or k % 2 == 0)
                    and (mixed("T") or (1 + u + k) % 2 == 0))
        raise ValueError(history)

    expected = sum(1 << word for word in range(1 << len(state.names)) if matches(word))
    assert expected == state.words, history


def physical_controls():
    from check import R, fixture, menu, pair

    _, rows, names, actual, _, _ = fixture()
    q = rows[-3].output[1:]
    unmarked = names["before_parts"][5]
    watcher = names["new_receipt"][0]
    cases = (
        (("T1",), ("T2",), ("T3",)),
        (("T1",), ("T2", "T3"), ("T4", "U1")),
        (("T1", "T2"), ("U1",), ("T3", "U2")),
        (("T1", "T2"), ("T3", "T4"), ("U1", "K1")),
        (("T1", "T2"), ("T3", "U1"), ("T4", "K1")),
        (("T1", "T2"), ("T3", "U1"), ("T4",)),
        (("T1", "T2"), ("U1", "U2"), ("U3", "U4")),
    )
    records = []
    for case in cases:
        expected, physical = initial(5), actual[-1]
        correspondence = dict(zip(expected.names, q, strict=True))
        fresh, partners = iter("UKL"), iter(unmarked)
        observed = []
        for step, inputs in enumerate(case):
            positions = tuple(sorted(expected.names.index(n) for n in inputs))
            physical_inputs = tuple(correspondence[n] for n in inputs)
            mark = next(fresh) if len(inputs) == 2 else None
            if mark is None:
                physical_inputs += (next(partners),)
            birth = R.step("physical check", physical_inputs, 99 + 6 * step)
            physical, receipt = R.write(physical, birth)
            expected = update(expected, positions, mark)
            if mark is not None:
                correspondence.update({f"{mark}{j}": n for j, n in enumerate(birth.output, 1)})

            marked_names = {correspondence[n]: i for i, n in enumerate(expected.names)}
            arity = len(marked_names)
            dd, missing = R.missing_diagram(physical)
            projected_dd, projected = R.FIRST.project(dd, missing, marked_names)

            @cache
            def bit_words(node):
                if node == 0:
                    return 0
                if node == 1:
                    return (1 << (1 << arity)) - 1
                var, low, high = projected_dd.nodes[node]
                mask = low_mask(arity, marked_names[var])
                return (bit_words(low) & mask) | (bit_words(high) & ~mask)

            assert expected.words == bit_words(projected)
            bit_words.cache_clear()
            available = menu(physical)
            detached = sorted(n for n in marked_names if pair(n, watcher) not in available)
            assert detached == sorted(correspondence[n] for n in absent_singles(expected))
            observed.append({"row": birth.row, "K1_K2_K3": receipt["whole_K1_K2_K3"],
                             "projected_missing_words": expected.words.bit_count(),
                             "marked_names_no_meeting_with_W1": detached})
        records.append(observed)
    return records


def run(pilot):
    result = {}
    if pilot:
        root = initial(5)
        first = update(root, (0, 1), "U")
        expensive = update(first, (3, 4), "K")
        return {"q5 double then two U marks": census(expensive, "L")}

    for q in (3, 4, 5):
        root = initial(q)
        result[f"q{q} initial"] = census(root, "U")
        for step, _, _, first in options(root, "U"):
            if q >= 4:
                assert not absent_singles(first) and not absent_doubles(first)
            if q == 5:
                proof_formulas(step, first)
            fresh = "K" if len(first.groups) > 1 else "U"
            label = f"q{q} {step}"
            result[label] = census(first, fresh)
            if q != 5:
                continue
            for step2, _, _, second in options(first, fresh):
                history = f"{step}/{step2}"
                proof_formulas(history, second)
                assert not absent_singles(second) and not absent_doubles(second), history
                next_fresh = next(label for label in "UKL" if label not in group_sizes(second))
                result[f"q{q} {history}"] = census(second, next_fresh)
    result["physical_control_using_W1_93"] = physical_controls()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
