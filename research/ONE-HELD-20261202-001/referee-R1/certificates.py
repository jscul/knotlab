"""Check the stock-take deletion states, the meeting bound and the outside-knot counts."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent


def majority(bits):
    return [int(sum(bits[i:i + 3]) >= 2) for i in range(0, len(bits), 3)]


def integer(word):
    value = 0
    for digit in word:
        value = 3 * value + digit
    return value


def stock_take(height):
    rows = {}
    for p in product(range(3), repeat=height):
        rows[integer(p)] = [
            integer(q) for q in product(*[(x, (x + 1) % 3) for x in p])
        ]
    return rows


def check_stock_take(height, limit):
    layers = [stock_take(k) for k in range(height + 1)]
    rows = layers[-1]
    words = list(product(range(3), repeat=height))
    count = 0
    for p, word in enumerate(words):
        left = []
        right = []
        for other in words:
            first = next(((x, y) for x, y in zip(word, other) if x != y), None)
            value = int(first is not None and first[1] == (first[0] + 1) % 3)
            left.append(value)
            right.append(0 if first is None else 1 - value)
        for q in rows[p]:
            if limit is not None and count >= limit:
                break
            a, b = left, right
            c = [int(i in rows[p] and i != q) for i in range(len(words))]
            ancestor_p, ancestor_q = p, q
            for layer in reversed(layers):
                # a=b is necessary for a failed law. Check every such law,
                # including ones away from the expected word.
                failed = [(s, t) for s, choices in layer.items() if a[s] == b[s]
                          for t in choices if c[t] == a[s]]
                assert failed == [(ancestor_p, ancestor_q)] and a[ancestor_p] == 0
                if len(a) > 1:
                    a, b, c = majority(a), majority(b), majority(c)
                    ancestor_p //= 3
                    ancestor_q //= 3
            count += 1
    saved = json.loads((HERE.parent / 'out' / f'onedist_P6_h{height}.json').read_text())
    holders = Counter(x for p, choices in rows.items() for q in choices
                      for x in (p, p + len(rows), q + 2 * len(rows)))
    parents = [sum(map(len, layer.values())) for layer in reversed(layers[1:-1])]
    assert [m['bound'] for m in saved['crossing triples bound']] == parents
    assert saved['laws needed at the top'] == sum(map(len, rows.values()))
    return {
        'target laws': sum(map(len, rows.values())),
        'law deletions evaluated to top 000': count,
        'middle crossings per layer': parents,
        'holder count distribution': dict(Counter(holders.values())),
        'third-or-later holdings': sum(n - 2 for n in holders.values()),
    }


def bridge_lower_bound(height):
    data = json.loads((HERE / f'bridge_height{height}.json').read_text())['heights'][str(height)]
    size = 3 ** height
    core = {(p, size + p, 2 * size + q) for p, allowed in stock_take(height).items()
            for q in allowed}
    stage = data['independent_one_outside_knot']
    order = list(map(tuple, stage['order']))
    assert order[0] in core
    seen = set(order[0])
    seen_parts = {order[0][0]}
    first_touches = []
    for position, knot in enumerate(order[1:], 2):
        new = set(knot) - seen
        assert len(new) <= 1
        introduced = {x % size for x in new if x < 2 * size} - seen_parts
        if introduced:
            assert len(introduced) == 1 and knot not in core
            first_touches.append({'part': introduced.pop(), 'birth position': position})
            seen_parts.add(first_touches[-1]['part'])
        seen.update(knot)
    assert seen_parts == set(range(size)) and set(order) >= core
    assert stage['prefixes_certified_by_projection_and_deletions'] == len(order)
    outside = len(set(order) - core)
    assert len(first_touches) == size - 1 == outside
    return {'minimum outside knots starting inside the tower': outside,
            'certified prefixes in attaining order': len(order),
            'first A or B holding in each additional part': first_touches}


def registered_orders(pilot):
    reference = json.loads((HERE / 'growth_orders_h3.json').read_text())
    by_seed = {row['seed']: row for row in reference['rows']}
    verified = {}
    batches = [0] if pilot else [0, 1, 5, 10, 15]
    for batch in batches:
        filename = f'growth_registered_order_{batch}.json'
        direct = json.loads((HERE / filename).read_text())
        assert direct['exact_reader'] == 'registered read_law_sat'
        for sample in direct['rows']:
            seed = sample['seed']
            independent = by_seed[seed]
            assert seed not in verified
            assert sample['first_ten_laws'] == independent['first_ten_laws']
            assert sample['fast'] == independent['fast']
            checks = sample['exact_checks']
            assert [row['prefix'] for row in checks] == list(range(1, 217, 10))
            assert all(row['faithful'] for row in checks + independent['exact_checks'])
            verified[seed] = {'evidence file': filename, 'registered prefix checks': len(checks)}
    if not pilot:
        assert set(by_seed) == set(verified)
    return {'registered passes': sum(row['registered prefix checks'] for row in verified.values()),
            'height': 3, 'seeds': verified}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--orders', action='store_true', help='compare registered and independent sampled-order records')
    args = parser.parse_args()
    start = perf_counter()
    summary = {'pilot': args.pilot}
    if args.orders:
        summary.update(registered_orders(args.pilot))
        summary['seconds'] = round(perf_counter() - start, 4)
        print(json.dumps(summary, indent=2))
        return
    summary['six-law stock-take pattern'] = {
        h: check_stock_take(h, 6 if args.pilot else None) for h in (1, 2, 3, 4)}
    summary['one tower founder, held-pair births'] = {
        h: bridge_lower_bound(h) for h in ((2,) if args.pilot else (2, 3))}
    summary['seconds'] = round(perf_counter() - start, 4)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
