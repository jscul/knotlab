"""Independent small census by a dense array of cohort weights. Run with project Python."""

import argparse
import json
from collections import Counter
from itertools import combinations_with_replacement, permutations, product
from math import comb, factorial, prod
from time import perf_counter

import numpy as np


def seed():
    return np.array([0, 0, 1, 0, 1, 0, 1, 0, 0], dtype=bool)


def sections(h, i, j):
    # The four restrictions to the two marked bits, ordered 00, 01, 10, 11.
    counts = Counter((i, j))
    for a, b in product(range(2), repeat=2):
        weight = Counter()
        weight[i] += a
        weight[j] += b
        yield h[tuple(slice(weight[k], length - counts[k] + weight[k])
                      for k, length in enumerate(h.shape))]


def pair_types(sizes):
    for i, j in combinations_with_replacement(range(len(sizes)), 2):
        n = comb(sizes[i], 2) if i == j else sizes[i] * sizes[j]
        if n:
            yield i, j, n


def child(h, i, j):
    zz, zo, oz, oo = sections(h, i, j)
    equal, opposite = zz & oo, zo & oz
    if not (np.any(equal) or np.any(opposite)):
        return None
    empty = np.zeros_like(equal)
    return np.stack((empty, equal, opposite, equal, opposite, equal, empty), axis=-1)


def twin_blocks(sizes, may_transpose):
    blocks = []
    for i, size in enumerate(sizes):
        if not size:
            continue
        for block in blocks:
            if may_transpose(i, block[0]):
                assert all(may_transpose(i, j) for j in block)
                block.append(i)
                break
        else:
            blocks.append([i])
    return blocks


def possible_orders(sizes):
    # Exactly the orders that put block sizes in increasing order.
    groups = [[i for i, s in enumerate(sizes) if s == n] for n in sorted(set(sizes))]
    for p in product(*(permutations(g) for g in groups)):
        yield tuple(i for g in p for i in g)


def canon(sizes, code):
    best, count = None, 0
    for ordering in possible_orders(sizes):
        value = code(ordering)
        if best is None or value < best:
            best, count = value, 1
        elif value == best:
            count += 1
    return (tuple(sorted(sizes)), best), count * prod(factorial(s) for s in sizes)


def relation(h):
    sizes = tuple(s - 1 for s in h.shape)
    def may_transpose(i, j):
        _, zo, oz, _ = sections(h, i, j)
        return np.array_equal(zo, oz)
    blocks = twin_blocks(sizes, may_transpose)
    totals = [sum(sizes[i] for i in b) for b in blocks]
    grid = np.indices(tuple(s + 1 for s in totals), sparse=True)
    args = [0] * h.ndim
    for b, total in zip(blocks, grid):
        for i in b:
            args[i] = np.minimum(total, sizes[i])
            total = total - args[i]
    reduced = h[tuple(args)]
    return canon(totals, lambda p: np.packbits(reduced.transpose(p)).tobytes())


def contract(h, weights):
    row = h
    for i in reversed(range(len(weights))):
        row = np.tensordot(row, weights[i], axes=([-1], [0]))
    return int(row)


def counts(h):
    sizes = tuple(s - 1 for s in h.shape)
    assert sum(sizes) < 63 and np.array_equal(np.flip(h), h)
    weights = [np.array([comb(s, w) for w in range(s + 1)], dtype=np.int64) for s in sizes]
    values, legal = {}, {}
    for i, j, _ in pair_types(sizes):
        zz, zo, oz, oo = sections(h, i, j)
        legal[i, j] = legal[j, i] = bool(np.any(zz & oo) or np.any(zo & oz))
        weights_remaining = [np.array([comb(s - (i == k) - (j == k), w) for w in range(length)],
                                      dtype=np.int64)
                             for k, (s, length) in enumerate(zip(sizes, zo.shape))]
        value = 2 ** (sum(sizes) - 1) - 2 * contract(zo, weights_remaining)
        values[i, j] = values[j, i] = value
    return values, legal, contract(h, weights)


def table(sizes, values):
    def may_transpose(i, j):
        return all(values[i, k] == values[j, k] for k, s in enumerate(sizes)
                   if s > (i == k) + (j == k))
    blocks = twin_blocks(sizes, may_transpose)
    totals = [sum(sizes[i] for i in b) for b in blocks]
    def code(p):
        result = []
        for a, b in combinations_with_replacement(p, 2):
            i, j = blocks[a][0], blocks[b][-1]
            value = values[i, j] if a != b or totals[a] > 1 else (-1, False)
            result.append(value)
        return tuple(result)
    return canon(totals, code)


def census(depth):
    front = {relation(seed())[0]: [seed(), 1]}
    rows = []
    for rank in range(depth + 1):
        raw_keys = set()
        new = {}
        totals = Counter()
        for h, mult in front.values():
            sizes = tuple(d - 1 for d in h.shape)
            totals['histories'] += mult
            c, offers, mass = counts(h)
            raw_key, c_aut = table(sizes, {pair: (v, False) for pair, v in c.items()})
            _, both_aut = table(sizes, {pair: (v, offers[pair]) for pair, v in c.items()})
            h_aut = relation(h)[1]
            assert c_aut % both_aut == both_aut % h_aut == 0 and mass > 0
            totals['extra_relation_symmetries'] += c_aut != h_aut
            totals['extra_offer_symmetries'] += c_aut != both_aut
            raw_keys.add(raw_key)
            for i, j, n in pair_types(sizes):
                if not offers[i, j]:
                    continue
                totals['next_histories'] += mult * n
                if rank < depth:
                    nxt = child(h, i, j)
                    k, _ = relation(nxt)
                    if k not in new:
                        new[k] = [nxt, 0]
                    new[k][1] += mult * n
        rows.append(dict(rank=rank, raw=len(raw_keys), relations=len(front), **totals))
        front = new
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('depth', type=int, choices=range(6))
    args = parser.parse_args()
    start = perf_counter()
    print(json.dumps(census(args.depth), indent=2))
    print('elapsed seconds', round(perf_counter() - start, 3))
