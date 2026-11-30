"""Direct replay of the fixed, ordered majority witness. Bits for x0 start at the right."""

import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, product
import json
from pathlib import Path
import resource
from time import perf_counter

from knotlab.cli import main as knot_check


MIDDLE = ((0, 2, 4), (0, 4, 3), (1, 5, 0), (0, 5, 2), (4, 6, 1))
TOP = ((0, 2, 3), (0, 3, 4), (1, 3, 2))
SOURCE = ((0, 1, 2), (2, 3, 4), (4, 5, 6))
FIRST = ((0, 1, 2), (2, 3, 4))
TRADES = (((18, 21), (19, 20)), ((50, 53), (49, 54)), ((20, 50), (18, 52)))


def bits(state, width):
    return tuple((state >> i) & 1 for i in range(width))


def word(row):
    return ''.join(map(str, row))


def evaluate(inputs, gates):
    return tuple(int(inputs[i] + inputs[j] + 1 - inputs[k] >= 2) for i, j, k in gates)


def violated(inputs, laws):
    return [h for h, (a, b, c) in enumerate(laws) if inputs[a] == inputs[b] == inputs[c]]


def mask(values):
    return sum((1 << i) for i, v in enumerate(values) if v)


def direct_locality(raw_rows, top_rows):
    """Complementary fixes have complementary outputs; examining one per pair suffices."""
    u = (1 << len(raw_rows)) - 1
    cols = [mask(row[p] for row in raw_rows) for p in range(7)]
    for triple in combinations(range(7), 3):
        for negated in product((0, 1), repeat=3):
            cols.append(mask(sum(row[i] ^ s for i, s in zip(triple, negated)) >= 2
                             for row in raw_rows))
    cols = sorted({min(c, c ^ u) for c in cols})
    tops = [mask(row[j] for row in top_rows) for j in range(3)]
    failures = [0, 0, 0]
    ternaries = 0
    pairs = 0

    def test(fixes):
        for j, t in enumerate(tops):
            if not any((part & t) and (part & ~t) for part in fixes):
                failures[j] += 1

    for c in cols:
        test((u ^ c,))
    for i, a in enumerate(cols):
        zero = u ^ a
        for j in range(i + 1, len(cols)):
            b = cols[j]
            zz, zo = zero & ~b, zero & b
            pairs += 1
            test((zz, zo))
            for c in cols[j + 1:]:
                fixes = (zz & ~c, zz & c, zo & ~c, zo & c)
                if all(fixes):
                    continue
                ternaries += 1
                test(fixes)
    assert failures == [0, 0, 0]
    return {'different signed literals or majority functions up to complement': len(cols),
            'pairs, including reductions of repeated or complementary inputs': pairs,
            'distinct ternary selections omitting at least one complementary pair': ternaries,
            'determining selections for the three top outputs': failures}


def canonical():
    x = [f'x{i}' for i in range(7)]
    v = [f'v{i}' for i in range(5)]
    t = [f't{i}' for i in range(3)]

    def nae(names, laws):
        result = []
        for a, b, c in laws:
            places = [names[i] for i in (a, b, c)]
            result.extend([' '.join(places), ' '.join('~' + p for p in places)])
        return result

    def readings(names, gates, outputs):
        result = []
        for (i, j, k), o in zip(gates, outputs):
            a, b, c = names[i], names[j], names[k]
            result.extend([f'~{a} ~{b} {o}', f'~{a} {c} {o}', f'~{b} {c} {o}',
                           f'{a} {b} ~{o}', f'{a} ~{c} ~{o}', f'{b} ~{c} ~{o}'])
        return result

    middle_cnf = nae(x, SOURCE) + readings(x, MIDDLE, v)
    entries = []
    for triple in FIRST:
        read = [v[i] for i in triple]
        entries.append(('physical middle ' + ','.join(read), middle_cnf, read,
                        x + [name for name in v if name not in read]))
    entries += [('physical top', middle_cnf + readings(v, TOP, t), t, x + v),
                ('top on the two middle laws', nae(v, FIRST) + readings(v, TOP, t), t, v)]
    results = {}
    for name, clauses, read, witnesses in entries:
        rows = []
        for contact in read:
            loops = [r for r in read if r != contact]
            buffer = StringIO()
            with redirect_stdout(buffer):
                code = knot_check(['check', '--cnf', '; '.join(clauses), '--loops', *loops,
                                   '--contact', contact, '--witnesses', *witnesses, '--json'])
            result = json.loads(buffer.getvalue())
            assert code == 0 and result['is_knot'] and set(result['allowed']) == {
                '001', '010', '011', '100', '101', '110'}
            rows.append({'loops': loops, 'contact': contact, 'is knot': result['is_knot'],
                         'words': result['allowed']})
        results[name] = {'cnf': '; '.join(clauses), 'witnesses': witnesses, 'checks': rows}
    return results


def direct_source(knots):
    cases = [[0] * 8 for _ in range(knots + 1)]
    middle_sets = [set() for _ in range(knots + 1)]
    encoded_top, encoded_middle = [], []
    for prefix in range(128):
        v = evaluate(bits(prefix, 7), MIDDLE)
        t = evaluate(v, TOP)
        encoded_top.append(int(word(t), 2))
        encoded_middle.append(int(word(v), 2))

    def extend(k, state, omitted):
        if k == knots:
            # The zero index holds the intact stage. Later rows hold exactly one violation.
            cases[omitted + 1][encoded_top[state & 127]] += 1
            middle_sets[omitted + 1].add(encoded_middle[state & 127])
            return
        left = (state >> (2 * k)) & 1
        for fresh in (0, 1, 2, 3):
            bad = (fresh == 0 and left == 0) or (fresh == 3 and left == 1)
            if bad and omitted >= 0:
                continue
            extend(k + 1, state | (fresh << (2 * k + 1)), k if bad else omitted)

    for first in (0, 1):
        extend(0, first, -1)
    intact = cases[0]
    deletions = [[x + y for x, y in zip(intact, other)] for other in cases[1:]]
    assert sum(intact) == 2 * 3 ** knots
    assert len(middle_sets[0]) == 18 and intact[0] == intact[7] == 0
    assert [row[0] for row in deletions] == [c * 3 ** (knots - 3) for c in (5, 2, 1)] + [0] * (knots - 3)
    assert all(row[0] == row[7] and sum(row) == 8 * 3 ** (knots - 1) for row in deletions)
    return {'words in order 000 through 111': intact, 'source states': sum(intact),
            'distinct middle words': len(middle_sets[0]), 'top counts by omitted source knot': deletions}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--knots', type=int, nargs='+', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    start = perf_counter()
    raw_rows = [bits(i, 7) for i in range(128) if not violated(bits(i, 7), SOURCE)]
    middle_rows = [evaluate(row, MIDDLE) for row in raw_rows]
    top_rows = [evaluate(v, TOP) for v in middle_rows]
    abstract_rows = [b for b in product((0, 1), repeat=5) if not violated(b, FIRST)]
    assert len(raw_rows) == 54 and set(middle_rows) == set(abstract_rows) and len(abstract_rows) == 18

    def counts(rows):
        count = Counter(word(r) for r in rows)
        return {format(i, '03b'): count[format(i, '03b')] for i in range(8)}

    def sensitivity(data, gates):
        table = {row: evaluate(row, gates) for row in data}
        return [[sum((neighbor := tuple(v ^ (p == m) for p, v in enumerate(row))) in table
                     and row[m] == 0 and vals[h] != table[neighbor][h]
                     for row, vals in table.items()) for m in gate]
                for h, gate in enumerate(gates)]

    first_locality = [[sum(len({v[j] for raw, v in zip(raw_rows, middle_rows)
                                 if tuple(raw[m] for m in law) == fix}) == 2
                            for fix in product((0, 1), repeat=3)) for law in SOURCE] for j in range(5)]
    assert all(min(row) > 0 for row in first_locality)
    nonflat = []
    for j, (yes, no) in enumerate(TRADES):
        pos, neg = [bits(i, 7) for i in yes], [bits(i, 7) for i in no]
        assert all(r in raw_rows and evaluate(evaluate(r, MIDDLE), TOP)[j] == 1 for r in pos)
        assert all(r in raw_rows and evaluate(evaluate(r, MIDDLE), TOP)[j] == 0 for r in neg)
        totals = [sum(t) for t in zip(*pos)]
        assert totals == [sum(t) for t in zip(*neg)]
        nonflat.append({'raw words with top value one': list(map(word, pos)),
                        'raw words with top value zero': list(map(word, neg)),
                        'shared sums at the seven raw distinctions': totals})
    first_deletions = []
    for j, law in enumerate(SOURCE):
        relaxed = [bits(i, 7) for i in range(128) if set(violated(bits(i, 7), SOURCE)) <= {j}]
        vs = [evaluate(r, MIDDLE) for r in relaxed]
        first_deletions.append([counts([tuple(v[m] for m in sub) for v in vs]) for sub in FIRST])
    mid_deletions = []
    for j in range(2):
        mid_deletions.append(counts([evaluate(v, TOP) for v in product((0, 1), repeat=5)
                                     if set(violated(v, FIRST)) <= {j}]))
    result = {
        'fixed majority reads first two literals and the negation of the third': {
            'middle gates using x indices': MIDDLE, 'top gates using V indices': TOP},
        'intact middle joint image with source multiplicities': dict(sorted(Counter(map(word, middle_rows)).items())),
        'abstract top from both middle laws': counts([evaluate(v, TOP) for v in abstract_rows]),
        'top on the physical source': counts(top_rows),
        'middle law counts per physical law omission': first_deletions,
        'top counts per separate abstract middle law omission': mid_deletions,
        'fixed raw-knot cases leaving both values, rows V0 through V4': first_locality,
        'single raw changes witnessing all three members of each middle carrier': sensitivity(raw_rows, MIDDLE),
        'single middle changes witnessing all three members of each top carrier': sensitivity(abstract_rows, TOP),
        'top locality': direct_locality(raw_rows, top_rows), 'raw threshold obstructions': nonflat,
        'canonical checks': canonical(),
        'direct enumerations on the requested bare chains': {n: direct_source(n) for n in args.knots},
    }
    result['seconds'] = round(perf_counter() - start, 4)
    result['maximum resident KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    args.out.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
