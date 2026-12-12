"""Stress tests of chronological recognition, the two hidden doubles, and one more return."""

import argparse
import importlib.util
import json
from pathlib import Path

from read import unique, read

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'CHOOSING-PARTNERS-20261212-001' / 'replay'
SPEC = importlib.util.spec_from_file_location('physical', OLD / 'check.py')
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)


def prefix():
    arms, (f, g) = P.union_initial()
    tape = arms[1]
    u = tape.add((f[0], g[0]), 'opening')
    v = tape.add((f[1], g[1]), 'opening')
    P.compact(tape)
    return tape, u, v


def across(tape, left, right):
    verdict = P.WRITER.compare((tape,), left, right, (None,))
    return verdict['two_crosses']['cross_group_offers']


def recover(tape, reader, expected, extra=False):
    born = []
    events = []
    while True:
        decision = reader(reversed(tape.roster))
        if decision['comparisons']:
            latest = (born[-2], born[-1])
            assert latest in decision['comparisons']
            if reader is unique or not events:
                assert decision['comparisons'] == {latest}
            else:
                assert len(decision['comparisons']) == 2
            answer = across(tape, *latest)
            assert answer == (36 if events else 0)
            events.append((len(born), answer))
        if not decision['offers']:
            break
        assert len(born) < 10
        born.append(tape.add(max(decision['offers']), 'recovery'))
    assert len(events) == 2 and len(born) == expected
    if extra:
        # Test the premise for the old affirmative to negative return.
        r, t = latest
        u = tape.add((r[0], t[0]), 'across')
        tape.add((r[1], t[1]), 'across')
        tape.add((r[2], u[0]), 'across')
        a = tape.add((r[3], u[1]), 'across')
        b = tape.add(r[-2:], 'last two')
        assert across(tape, a, b) == 0
        assert any(sum(w) % 2 for w in P.WRITER.missing_words(tape, a))
    return events


def ambiguous(start, u, extended):
    # The doubled older output B and fresh H actually have the same parent.
    t = start.copy()
    b = tuple(range(27, 33))
    h = t.add((12, 13), 'second double on Y')
    swap = dict(zip((10, 11, 12, 13) + b + h, (12, 13, 10, 11) + h + b))
    def move(row):
        return frozenset(swap.get(i, i) for i in row)
    assert set(map(move, t.roster)) == set(map(frozenset, t.roster))
    tests = []
    for delays in range(2 if extended else 1):
        trial = t.copy()
        l, r = h, b
        if delays:
            l = trial.add(h[:2], 'within H family')
            r = trial.add(b[:2], 'within B family')
        # Either family can act. The first meeting with U bars the other.
        assert across(trial, l, u) == across(trial, r, u) == 36
        for first, other in ((l, r), (r, l)):
            a = trial.copy()
            w = a.add((first[0], u[0]), 'pick by supplied identity')
            assert across(a, other, w) == 0
            if not delays:
                for reader in (read, unique):
                    # One birth already used. The standard rules pick up from here.
                    recover(a.copy(), reader, 9)
        j = trial.add((l[0], r[0]), 'combine alternatives')
        assert across(trial, j, u) == 0
        tests.append(dict(internal_births=2*delays, either_with_opening=36,
                          other_with_result=0, combined_with_opening=0))
    return tests


def main(pilot):
    start, u, _ = prefix()
    snap = json.loads((OLD/'results.json').read_text())['reference_histories']['YES']['snapshots'][2]
    classes = snap['legal_classes']
    receipts = []
    for cl in classes[:1] if pilot else classes:
        t = start.copy()
        t.add(tuple(cl['example']), 'interruption')
        by = {n: i for i, row in enumerate(start.roster) for n in row if n in start.live}
        owners = sorted(by[n] for n in cl['example'])
        count = 1 + sum(i not in owners for i in (7, 8)) - (owners in ([1, 1], [3, 3]))
        remaining = 4 - (owners.count(5) == 1)
        result = recover(t, unique, count + remaining + 3, extra=True)
        receipts.append(dict(interruption=cl['example'], unique=result, further_cross_count=0))
    print(json.dumps(dict(chronology=receipts, hidden=ambiguous(start, u, not pilot)), indent=1))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    main(parser.parse_args().pilot)
