"""Check paid transfers after expiry on literal seed tapes, including common-exterior controls."""

import argparse
import importlib.util
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path


PRIOR = Path(__file__).resolve().parents[2] / 'RENEW-CAUSES-20261213-001/information/check.py'
SPEC = importlib.util.spec_from_file_location('marked_histories', PRIOR)
MARKS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MARKS)
R = MARKS.R


def offered_together(state, watches):
    assert all(set(pair) <= state.live for pair in watches)
    diagram, missing = R.missing_diagram(state)
    return R.POLICY.joint(diagram, missing, watches)


def price_five(state, draws):
    first = pairs = Fraction(1)
    sizes, menus = [], []
    for count, birth in zip((36, 15, 20, 3, 6), draws):
        menu = MARKS.menu(state)
        degrees = Counter(name for pair in menu for name in pair)
        i, j = birth.pair
        assert degrees[i] == degrees[j]
        sizes.append(1 + degrees[i])
        menus.append(len(menu))
        first *= count * (Fraction(1, degrees[i]) + Fraction(1, degrees[j])) / len(degrees)
        pairs *= Fraction(count, len(menu))
        state = R.write(state, birth)[0]
    assert sizes == [24, 50, 6, 10, 14] and menus == [2126, 2000, 2206, 2236, 2282]
    assert (first, pairs) == (Fraction(1, 5676735064), Fraction(243, 59826860919280))
    print(f'five uninterrupted payments: first names {first}, uniform pairs {pairs}', flush=True)


def upstream_control():
    rows, marks, watch = MARKS.schedule((1,), True)
    actual = R.POLICY.seed()
    for row in rows[:6]:
        actual = R.write(actual, row)[0]
    root = rows[5].output
    a = R.step('upstream first double', root[:2], 45)
    b = R.step('upstream second double', root[2:4], 51)
    old_loss = R.step('upstream release', (root[4], a.output[0]), 57)
    for row in (a, b):
        actual = R.write(actual, row)[0]
    omitted = actual
    old_watch = (root[5], b.output[0])
    assert offered_together(actual, [old_watch])
    actual = R.write(actual, old_loss)[0]
    assert not offered_together(actual, [old_watch])
    assert set(R.modes(actual, [b.output])) == {'0'}
    assert set(R.modes(omitted, [b.output])) == {'0', '1'}

    def rename(name):
        if name in root:
            return b.output[root.index(name)]
        return name + 18 if name > root[-1] else name

    for row in rows[6:]:
        replacement = R.step('common later draw', tuple(map(rename, row.pair)), rename(row.output[0]))
        actual = R.write(actual, replacement)[0]
        omitted = R.write(omitted, replacement)[0]
    leaves = [R.fresh(rename(n)) for n in watch]
    assert set(R.modes(actual, leaves)) == set(R.modes(omitted, leaves)) == {'00'}
    begin = replacement.output[-1] + 1
    receipt = rows[marks[0].slot - 1].output
    expire = R.step('expire the later mark', tuple(map(rename, receipt[:2])), begin)
    q = leaves[0]
    first = R.step('first double on leaf', q[1:3], begin + 6)
    second = R.step('second double on leaf', q[3:5], begin + 12)
    lose = R.step('release from leaf', (q[5], first.output[0]), begin + 18)
    target = (q[0], second.output[0])
    for row in (expire, first, second, lose):
        if row == lose:
            assert offered_together(actual, [target]) and offered_together(omitted, [target])
        actual = R.write(actual, row)[0]
        omitted = R.write(omitted, row)[0]
    assert not offered_together(actual, [target]) and not offered_together(omitted, [target])
    assert set(old_loss.output) <= actual.live
    print(f'upstream loss {old_loss.pair}: odd entrance present, leaves 00 after retained f, '
          f'no direct restoration of {target}', flush=True)


def replay(bits, even_opening, baseline):
    rows, marks, original_watch = MARKS.schedule(bits, even_opening)
    cutoff = len(rows) - 1
    replacement = rows[cutoff]
    history = [R.POLICY.seed()]
    for row in rows:
        history.append(R.write(history[-1], row)[0])
    actual = history[-1]
    without_replacement = history[-2]
    start = history[cutoff]
    assert offered_together(start, [original_watch])
    assert not offered_together(actual, [original_watch])

    def match_at(label):
        if label in baseline:
            assert R.exact_equality(actual, baseline[label]), label
        else:
            baseline[label] = actual

    match_at('replacement')
    if 'before replacement' in baseline:
        assert R.exact_equality(start, baseline['before replacement'])
    else:
        baseline['before replacement'] = start
    slot = len(rows)

    def birth(role, pair):
        nonlocal slot
        new = R.step(role, pair, 9 + 6 * slot)
        slot += 1
        return new

    expires = [birth('expire old loss', rows[m.slot - 1].output[:2]) for m in marks]
    for bit, mark, expiring in zip(bits, marks, expires):
        old = rows[mark.slot - 1]
        old_before = history[mark.slot - 1]
        assert offered_together(old_before, [mark.watch])
        assert not offered_together(history[mark.slot], [mark.watch])
        omission = old_before
        for row in rows[mark.slot:cutoff]:
            omission = R.write(omission, row)[0]
        assert MARKS.sections(start, omission, old) == (not bit)
        assert offered_together(omission, [original_watch])
        omission = R.write(omission, replacement)[0]
        assert offered_together(omission, [original_watch]) == bool(bit)
        for expiry in expires:
            if expiry == expiring:
                assert set(expiry.pair).isdisjoint(omission.live)
                break
            omission = R.write(omission, expiry)[0]

    for expiry in expires:
        actual = R.write(actual, expiry)[0]
        without_replacement = R.write(without_replacement, expiry)[0]
        match_at(('expiry', expiry.pair))
    leaves = [R.fresh(m.watch[1]) for m in marks] + [R.fresh(original_watch[1])]
    zero = '0' * len(leaves)
    assert set(R.modes(actual, leaves)) == {zero}
    assert set(R.modes(without_replacement, leaves)) == {zero} | {
        zero[:i] + '1' + zero[i + 1:] for i in range(len(leaves))}

    def outside_control(pair):
        alternative = R.step('outside control', pair, 1000 + 6 * slot)
        paid = R.write(actual, alternative)[0]
        omitted = R.write(without_replacement, alternative)[0]
        assert set(R.modes(paid, leaves)) == {zero}
        return omitted

    second_cross = tuple(name + 1 for name in replacement.pair)
    blocked = outside_control(second_cross)
    spared = outside_control(expires[0].output[:2])
    assert set(R.modes(blocked, leaves)) == {zero}
    assert set(R.modes(spared, leaves)) == set(R.modes(without_replacement, leaves))

    def local_three(group):
        # The original first name survives every retained payment and supplies the outside watch.
        ordered = group[1:] + group[:1]
        a = birth('first double', ordered[:2])
        b = birth('second double', ordered[2:4])
        release = birth('release B', (ordered[4], a.output[0]))
        return (a, b, release), (ordered[5], b.output[0]), b.output

    watches = []
    for leaf in leaves:
        three, watch, next_group = local_three(leaf)
        if bits == (1,) and not even_opening and leaf == leaves[0]:
            price_five(start, (replacement, *expires, *three))
        for row in three:
            if leaf == leaves[0]:
                blocked = R.write(blocked, row)[0]
                spared = R.write(spared, row)[0]
            if row == three[-1]:
                omit_last_release = actual
                assert offered_together(actual, [watch])
                assert offered_together(without_replacement, [watch])
            actual = R.write(actual, row)[0]
            without_replacement = R.write(without_replacement, row)[0]
            match_at(row.pair)
        assert not offered_together(actual, [watch])
        assert offered_together(without_replacement, [watch])
        if leaf == leaves[0]:
            assert not offered_together(blocked, [watch])
            assert offered_together(spared, [watch])
        watches.append(watch)
    assert all(offered_together(without_replacement, [w]) for w in watches)
    assert all(not offered_together(without_replacement, pair) for pair in combinations(watches, 2))
    assert all(not offered_together(actual, [w]) for w in watches)
    diagram, missing = R.missing_diagram(without_replacement)
    for first, second in combinations(watches, 2):
        assert not diagram.all((missing, R.POLICY.flip(diagram, missing, first),
                                R.POLICY.flip(diagram, missing, second)))
    for first, second in (watches[:2], watches[1::-1]):
        trial = R.step('try first watch', first, 9 + 6 * slot)
        paid = R.write(without_replacement, trial)[0]
        other = R.step('try second watch', second, 15 + 6 * slot)
        assert R.attempt(paid, other)[0] is None

    expire_f = birth('expire replacement', replacement.output[:2])
    assert set(expire_f.pair).isdisjoint(without_replacement.live)
    actual = R.write(actual, expire_f)[0]
    omit_last_release = R.write(omit_last_release, expire_f)[0]
    three, later_watch, _ = local_three(next_group)
    for row in three:
        if row == three[-1]:
            assert offered_together(actual, [later_watch])
            assert offered_together(omit_last_release, [later_watch])
        actual = R.write(actual, row)[0]
        omit_last_release = R.write(omit_last_release, row)[0]
        match_at(row.pair)
    assert not offered_together(actual, [later_watch])
    assert offered_together(omit_last_release, [later_watch])
    assert set(original_watch) <= actual.live
    assert all(set(m.watch) <= actual.live for m in marks)
    print(f'bits={bits}, common f at {cutoff + 1} {replacement.pair}, old expiries {[x.pair for x in expires]}, '
          f'individually restored {watches}, jointly restored pairs 0, '
          f'after f expiry {expire_f.pair} later watch {later_watch}, terminal row {slot}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size', type=int, choices=(1, 2), default=1)
    parser.add_argument('--even-opening', action='store_true')
    args = parser.parse_args()
    common = {}
    for word in product((0, 1), repeat=args.size):
        replay(word, args.even_opening, common)
    if args.size == 1 and not args.even_opening:
        upstream_control()
