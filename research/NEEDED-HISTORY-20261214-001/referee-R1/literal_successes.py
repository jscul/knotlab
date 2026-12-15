"""Certify the positive narrowing reads from the reverse literal predicate."""

import argparse
from collections import Counter
import json
from time import perf_counter

from literal_alternatives import omitted_with_users
from literal_replay import HERE, case_tape, replay
from literal_reverse import make_constraints, read


def run(pairs, root, drops):
    before = replay(pairs[:-1], root, drops)
    cross_pair, = before['mixed_pair']
    omitted = omitted_with_users(pairs[:-1], drops)
    query = read(make_constraints(pairs[:-1], omitted), cross_pair)
    assert query['meets']
    after = replay(pairs, root, drops, keep_part_masks=True)
    masks = after.pop('pure_part_masks')
    assert sorted(mask.bit_count() for mask in masks) == after['pure_part_sizes']
    omitted = omitted_with_users(pairs, drops)
    live, parity, forbidden = make_constraints(pairs, omitted)
    checked = []
    for mask in masks:
        assert all((1 << name) & mask == 0 or name in live for name in range(mask.bit_length()))
        parities = Counter()
        for value in (0, 1):
            # Excluding the opposite parity forces this parity.
            groups = forbidden | {(mask ^ (1 - value),)}
            result = read((live, parity, groups), ())
            parities[value] = result['meets']
        assert sum(parities.values()) == 1, (mask, parities)
        checked.append({'part_mask_hex': hex(mask), 'part_size': mask.bit_count(),
                        'fixed_parity': int(parities[1])})
    return {'previous_mixed_pair': query, 'narrow_at_target': after, 'fixed_parity_parts': checked}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()
    started = perf_counter()
    exact = json.loads((HERE / f'literal_exact_{args.seed}.json').read_text())
    pairs, inside, _ = case_tape(exact['seed'], exact['target'], exact['root'])
    assert inside == exact['inside']
    full = run(pairs, exact['root'], set())
    forced = run(pairs, exact['root'], set(inside) - set(exact['forced']))
    print(json.dumps({'seed': args.seed, 'target': exact['target'], 'root': exact['root'],
                      'tape_sha256': exact['tape_sha256'], 'full': full, 'forced': forced,
                      'seconds': round(perf_counter() - started, 3)}, indent=2))


if __name__ == '__main__':
    main()
