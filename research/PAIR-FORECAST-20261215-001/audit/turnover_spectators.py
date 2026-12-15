"""Earliest replacement with larger spectators, using old-group counts."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import cache
import json
from math import comb, factorial, prod
from pathlib import Path
from time import perf_counter

from turnover import next_two, path_sum, table_for


@cache
def low_mask(bits, index):
    nrows, block = 1 << bits, 1 << index
    return ((1 << nrows) - 1) // ((1 << block) + 1)


def flip(table, size, i):
    mask = low_mask(size, i)
    return ((table & mask) << (1 << i)) | ((table >> (1 << i)) & mask)


@cache
def terminal_signal(h, parity, internal):
    # One fresh group per old-old payment. Its parity is the reduced bit.
    blocks = []
    start = 0
    for length in internal:
        assert length
        blocks.append(((1 << length) - 1) << start)
        start += length
    table = sum(1 << w for w in range(1 << h)
                if w.bit_count() % 2 == parity and all(w & v != v for v in blocks))
    toggled = [flip(table, h, i) for i in range(h)]
    adj = [[bool(table & flip(toggled[i], h, j)) for j in range(h)] for i in range(h)]
    answer = Q(0)
    for i in range(h):
        q = 6 * sum(adj[i])
        for j in range(i, h):
            if not adj[i][j]:
                continue
            if i == j:
                even, odd, multiplicity = toggled[i], table, 15
            else:
                even = toggled[i] & toggled[j]
                odd = table & flip(toggled[i], h, j)
                multiplicity = 36
            host = 6
            for k in range(h):
                if even & flip(odd, h, k):
                    host += 6 - (i == k) - (j == k)
            answer += Q(multiplicity, (q - 1) * (host - 1))
    return answer


def immediate(s, triples):
    outside = s - 3 * triples
    return (Q(3 * triples, 5) + Q(9 * comb(triples, 2), s - 1)
            + Q(3 * triples * outside, s + 1) + Q(comb(outside, 2), s + 3)) / (s - 1)


def group_calc(s, lengths, initial_parity):
    old_free = s - sum(lengths)
    h = s // 2
    final_parity = initial_parity ^ (h % 2)
    assert old_free > 0

    @cache
    def visit(f, state):
        counts = [r for r, _ in state] + [f]
        old = sum(counts)
        used = (s - old) // 2
        if old == 0:
            return Q(1), terminal_signal(h, final_parity, tuple(sorted(i for _, i in state)))
        paired = [r == 2 and i == 0 for r, i in state] + [False]
        main = s + 4 * used - 2 * sum(paired) - 6 * sum(r < 2 and i == 1 for r, i in state)
        costs = Counter()
        for a, ra in enumerate(counts):
            for b in range(a, len(counts)):
                if a != b and (paired[a] or paired[b]):
                    continue
                ways = comb(ra, 2) if a == b else ra * counts[b]
                if not ways:
                    continue
                remaining = tuple(sorted(
                    (r - (j == a) - (j == b), i + (a == b == j))
                    for j, (r, i) in enumerate(state)
                ))
                key = f - (a == len(state)) - (b == len(state)), remaining
                costs[key] += Q(ways, 1 if paired[a] else main - 1)
        mass = signal = Q(0)
        for key, cost in costs.items():
            w, z = visit(*key)
            mass += cost * w
            signal += cost * z
        return mass, signal

    w, z = visit(old_free, tuple(sorted((r, 0) for r in lengths)))
    return (immediate(s, lengths.count(3)), w, z/w), visit.cache_info().currsize


def literal_six_even():
    table = sum(1 << w for w in range(1, 63) if w.bit_count() % 2 == 0)
    w, t = path_sum(6, 0, table)
    return next_two((1,)*6, table), w, t/w


def check_small_mixed_groups():
    # Groups longer than three can finish with several internal issues.
    for lengths, parity in [((4,), 0), ((5,), 1), ((3, 4), 0), ((3, 4), 1)]:
        masks = []
        offset = 0
        for length in lengths:
            masks.append(((1 << length) - 1) << offset)
            offset += length
        table = sum(1 << row for row in range(256)
                    if row.bit_count() % 2 == parity
                    and all(row & mask not in (0, mask) for mask in masks))
        mass, signal = path_sum(8, 0, table)
        direct = next_two((1,) * 8, table), mass, signal / mass
        grouped, _ = group_calc(8, lengths, parity)
        assert direct == grouped, (lengths, parity)


def absolute(factors):
    n = sum(s for s, _ in factors)
    h = n // 2
    w = Q(factorial(h), prod(factorial(s//2) for s, _ in factors))
    w *= prod(Q(2, n + 4*j) for j in range(h)) * prod(x[1] for _, x in factors)
    d = Q(60, n*(n+4)) * sum(x[0] for _, x in factors)
    late = Q(60, (3*n)*(3*n+4)) * sum(x[2] for _, x in factors)
    return {"N": n, "P_D_now": str(d), "P_E": str(w), "P_DE": str(w * late),
            "P_D_given_E": str(late), "P_E_approx": float(w)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--check', action='store_true', help='verify the saved exact results')
    args = parser.parse_args()
    definitions = [(6, (), 1), (6, (3,), 0), (8, (), 1), (8, (3,), 0), (8, (3,3), 1)]
    definitions += [(20,(6,6,6),0)]
    if not args.pilot:
        definitions += [(26,(3,5,5,6,6),0)]
    records = []
    for s, sizes, parity in definitions:
        start = perf_counter()
        result, states = group_calc(s, sizes, parity)
        if s <= 8:
            table = table_for(s, len(sizes), parity)
            w, total = path_sum(s, 0, table)
            assert result == (next_two((1,)*s,table), w, total / w)
        print('size',s,'groups',sizes,'states',states,'seconds',round(perf_counter()-start,4),flush=True)
        records.append((s,result))
    if args.pilot:
        return
    check_small_mixed_groups()
    six, six_t, eight, eight_t, eight_tt, twenty, twenty_six = records
    even_six = (6, literal_six_even())
    samples = {}
    for key, left, right, spec in (
        ('6,8', [six, eight_tt], [six_t, eight_t], [twenty]+7*[twenty_six]+8*[even_six]),
        ('8,8', [eight, eight_tt], [eight_t, eight_t],[twenty]+8*[twenty_six]+10*[even_six]),
    ):
        samples[key] = {'left':absolute(left+spec),'right':absolute(right+spec)}
    out = {'local':[[s,list(map(str,row))] for s,row in records+[even_six]], 'sample':samples}
    if args.check:
        expected = Path(__file__).with_name('turnover_absolute.json')
        assert out == json.loads(expected.read_text())
        print('Reproduced all saved probabilities and four smaller mixed-group controls.')
    elif args.output:
        args.output.write_text(json.dumps(out,indent=2)+'\n')
    else:
        print(json.dumps(out,indent=2))


if __name__ == '__main__':
    main()
