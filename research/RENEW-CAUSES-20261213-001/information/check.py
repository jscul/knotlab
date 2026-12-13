"""Replay the named sterile/productive histories and check their complete omitted sections."""

import argparse
import importlib.util
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path


REPLAY = Path(__file__).resolve().parents[2] / 'WHICH-CHOICE-20261212-001/combination/replay.py'
SPEC = importlib.util.spec_from_file_location('physical_replay', REPLAY)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


@dataclass(frozen=True)
class Mark:
    slot: int
    watch: tuple
    cut: int


def schedule(bits, even_opening):
    rows, marks = [], []

    def pay(pair):
        birth = R.step(f'row {len(rows) + 1}', pair, 9 + 6 * len(rows))
        rows.append(birth)
        return birth.output

    def first_eight(q):
        b = pay(q[:2])
        d = pay(q[2:4])
        c = pay(q[4:6])
        i = pay(b[:2])
        s = pay(b[2:4])
        t = pay(i[:2])
        w = pay((b[4], i[2]))
        j = pay((t[0], w[0]))
        return b, c, d, i, s, w, j

    def choose_odd(v):
        u = pay(v[:2])
        z = pay(v[2:4])
        pay((u[0], z[0]))
        pay((v[4], u[1]))

    q = pay((1, 2))
    spare = tuple(range(3, 9))
    if even_opening:
        for pair in ((3, 9), (4, 10), (5, 11), (6, 12)):
            pay(pair)
        even = pay((7, 8))
        q = pay(even[:2])
        spare = even[2:]
    _, reserve, active, i, s, _, _ = first_eight(q)
    pay((s[0], i[3]))
    for bit in bits:
        b, leaf, active, i, s, w, j = first_eight(active)
        a = pay(s[:2])
        k = pay((s[2], a[0]))
        pay((a[1], i[3]))
        mark_slot = len(rows)
        double, cross = (k, j) if bit else (j, k)
        pay((cross[0], w[1]))
        v = pay(double[:2])
        pay((cross[1], w[2]))
        choose_odd(v)
        pay(a[2:4])
        pay(a[4:6])
        pay(i[4:6])
        marks.append(Mark(mark_slot, (b[5], leaf[0]), len(rows)))
    pay((reserve[0], spare[0]))
    return rows, marks, (leaf[0], active[0])


def can_meet(state, pair):
    diagram, missing = R.missing_diagram(state)
    return bool(R.POLICY.joint(diagram, missing, [pair]))


def sections(actual, omission, birth, final_pairs=None):
    assert actual.live - set(birth.output) == omission.live - set(birth.pair)
    diagram, omitted = R.missing_diagram(omission)
    core = diagram.negate(actual.dd.copy_to(actual.allowed, diagram))
    for name in birth.output:
        core = diagram.hide(core, name)
    first, second = birth.pair
    slices = [diagram.hide(diagram.fix(omitted, first, bit), second) for bit in (0, 1)]
    assert core == diagram.both(*slices)
    assert slices[1] == R.POLICY.flip(diagram, slices[0], actual.live - set(birth.output))
    if final_pairs:
        payment, watch, bit = final_pairs
        assert R.POLICY.joint(diagram, core, [payment])
        assert R.POLICY.joint(diagram, core, [watch])
        assert not R.POLICY.joint(diagram, core, [payment, watch])
        assert R.POLICY.joint(diagram, slices[0], [payment, watch]) == bool(bit)
    return slices[0] == slices[1]


def replay(bits, even_opening, baselines, all_menus, next_menu):
    rows, marks, watch = schedule(bits, even_opening)
    mark_slots = {m.slot: m for m in marks}
    cuts = {m.cut for m in marks} | {len(rows)}
    actual = R.POLICY.seed()
    history = [actual]
    for slot, row in enumerate(rows, 1):
        if slot in mark_slots:
            assert can_meet(actual, mark_slots[slot].watch)
        if slot == len(rows):
            assert can_meet(actual, watch)
        actual, _ = R.write(actual, row)
        history.append(actual)
        if slot in mark_slots:
            assert not can_meet(actual, mark_slots[slot].watch)
        if slot in cuts:
            if slot in baselines:
                assert R.exact_equality(actual, baselines[slot])
            else:
                baselines[slot] = actual
    assert not can_meet(actual, watch)
    assert all(set(m.watch) <= actual.live for m in marks)

    for bit, mark in zip(bits, marks):
        state = history[mark.slot - 1]
        birth = rows[mark.slot - 1]
        assert can_meet(state, mark.watch)
        assert not sections(history[mark.slot], state, birth)
        earlier_links = []
        for slot in range(mark.slot + 1, len(rows) + 1):
            before = state
            if slot == len(rows):
                assert can_meet(state, watch)
                sections(history[slot - 1], state, birth, (rows[-1].pair, watch, bit))
                if next_menu:
                    price(history[slot - 1], state, birth, bits)
            state, _ = R.write(state, rows[slot - 1])
            equal = sections(history[slot], state, birth)
            if mark.cut <= slot:
                assert equal == (not bit)
            if all_menus and slot <= mark.cut:
                lost = menu(history[slot - 1]) - menu(history[slot])
                survivors = history[slot].live & before.live & state.live
                watched = [p for p in lost if set(p) <= survivors]
                rescued = [p for p in watched if can_meet(state, p)]
                if rescued:
                    earlier_links.append((slot, len(rescued)))
        assert can_meet(state, watch) == bool(bit)
        print(f'{bits}: omit {mark.slot} {birth.pair}, source watch {mark.watch}, '
              f'final {len(rows)} {rows[-1].pair} watch {watch}: {int(bool(bit))}', flush=True)
        if all_menus:
            assert not earlier_links
            print(f'  earlier direct links before or at its completed cell: {earlier_links}', flush=True)


def menu(state):
    diagram, missing = R.missing_diagram(state)
    return set(R.FIRST.READER.meeting_pairs(diagram, missing, state.live))


def maker(name):
    return 0 if name <= 8 else 1 + (name - 9) // 6


def price(actual, omission, birth, bits):
    offered = menu(actual)
    degrees = Counter(name for pair in offered for name in pair)
    classes = defaultdict(list)
    for pair in sorted(offered):
        if set(pair).isdisjoint(birth.output):
            classes[tuple(maker(n) for n in pair)].append(pair)
    outcomes = Counter()
    first_name_weight = Fraction()
    single_pair_weight = Fraction()
    next_receipt = 100 + max(actual.live | omission.live)
    for pairs in classes.values():
        f = pairs[0]
        trial = R.step('next payment', f, next_receipt)
        paid, _ = R.write(actual, trial)
        omitted_paid, _ = R.write(omission, trial)
        lost = offered - menu(paid)
        rescued = lost & menu(omitted_paid)
        # Inputs of f have been spent on both tapes; names of H are absent on the omission.
        if rescued:
            outcomes[len(rescued)] += len(pairs)
            a, b = f
            first_name_weight += len(pairs) * (Fraction(1, degrees[a]) + Fraction(1, degrees[b])) / len(degrees)
            single_pair_weight += Fraction(len(pairs), len(offered))
    print(f'  {bits}, eligible {len(degrees)}, global menu {len(offered)}, '
          f'candidate maker classes {len(classes)}, restored-count:target-count {dict(sorted(outcomes.items()))}, '
          f'first names {first_name_weight}, unordered pairs {single_pair_weight}', flush=True)
    if bits in ((0,), (1,)) and len(actual.live) == 132:
        assert len(degrees) == 132 and len(offered) == 2126 and len(classes) == 100
        expected = {36: 36, 60: 144, 68: 36, 76: 9, 80: 78, 156: 36} if bits[0] else {}
        assert dict(outcomes) == expected
        assert first_name_weight == bits[0] * Fraction(4471, 24794)
        assert single_pair_weight == bits[0] * Fraction(339, 2126)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size', type=int, choices=(1, 2), default=1)
    parser.add_argument('--even-opening', action='store_true')
    parser.add_argument('--earlier-menus', action='store_true')
    parser.add_argument('--next-menu', action='store_true', help='price every possible next target using exact maker symmetries')
    args = parser.parse_args()
    baseline = {}
    for word in product((0, 1), repeat=args.size):
        replay(word, args.even_opening, baseline, args.earlier_menus, args.next_menu)
