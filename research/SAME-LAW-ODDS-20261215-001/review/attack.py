"""Validate existing census receipts. No new states are searched for or added."""
from collections import Counter, defaultdict
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations
from math import comb, prod
from pathlib import Path
import argparse
import json
import sys


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
RUN = ROOT / 'artifacts' / (STUDY.name + 'B') / (STUDY.name + 'B-E001_four_meetings') / 'run'
sys.path.insert(0, str(STUDY / 'pricing'))
from price import Rule, opening_from_history


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def decode(shape, table):
    n = prod(s + 1 for s in shape)
    assert len(table) == (n + 7) // 8
    raw = int.from_bytes(table, 'little')
    assert raw.bit_length() <= n
    while raw:
        index = (raw & -raw).bit_length() - 1
        raw &= raw - 1
        weights = []
        for s in shape:
            index, w = divmod(index, s + 1)
            weights.append(w)
        yield tuple(weights)


def mass(shape, rows):
    return sum(prod(comb(n, k) for n, k in zip(shape, row, strict=True)) for row in rows)


@lru_cache(maxsize=64)
def digest_and_mass(shape, table):
    """Translate the two serializations and class orderings of one complete table."""
    assert tuple(sorted(shape)) == shape
    missing = tuple(decode(shape, table))
    n = prod(s + 1 for s in shape)
    best = None
    for order in permutations(range(len(shape))):
        if tuple(shape[i] for i in order) != shape:
            continue
        truth = bytearray(n)
        for row in missing:
            index = 0
            for i in order:
                index = index * (shape[i] + 1) + row[i]
            truth[index] = 1
        if best is None or truth < best:
            best = truth
    return sha256(bytes(shape) + b'|' + best).hexdigest(), mass(shape, missing)


def group_maps(source, target):
    """All ways to send each surviving supplier wholly to an equal-sized union."""
    remaining = list(target)
    strides = [prod(s + 1 for s in target[:i]) for i in range(len(target))]

    def assign(i, steps):
        if i == len(source):
            if not any(remaining):
                yield steps
            return
        if source[i] == 0:
            yield from assign(i + 1, (*steps, 0))
            return
        for k, available in enumerate(remaining):
            if source[i] <= available:
                remaining[k] -= source[i]
                yield from assign(i + 1, (*steps, strides[k]))
                remaining[k] += source[i]

    yield from assign(0, ())


def agrees_with_target(child, receipt):
    """Test inclusion under one concrete class assignment and equality of full mass."""
    shape, encoded = receipt['relation']
    table = bytes.fromhex(encoded)
    if mass(child.sizes, child.missing) != receipt['missing']:
        return False
    for steps in group_maps(child.sizes, shape):
        for row in child.missing:
            i = sum(k * step for k, step in zip(row, steps, strict=True))
            if not (table[i // 8] & 1 << (i % 8)):
                break
        else:
            return True
    return False


def verify_steps(r, forbidden, entry, targets):
    history = entry['history']
    opening = opening_from_history(r, forbidden, history)
    assert agrees_with_target(opening, entry)
    rule = Rule(r, forbidden)
    spent = {name for pair in history for name in pair}
    last = r + len(history) * (r - 2)
    seen = set()
    destinations = Counter()
    for pair, ways, target in entry['steps']:
        a, b = pair
        assert a != b and 1 <= min(pair) <= max(pair) <= last and spent.isdisjoint(pair)
        i, j = sorted(0 if x <= r else 1 + (x - r - 1) // (r - 2) for x in pair)
        assert (i, j) not in seen
        seen.add((i, j))
        n, m = opening.sizes[i], opening.sizes[j]
        assert ways == (comb(n, 2) if i == j else n * m) and ways > 0
        assert 0 <= target < len(targets)
        child = opening.pay(i, j, rule)
        assert child is not None and agrees_with_target(child, targets[target])
        destinations[target] += ways
    assert sum(destinations.values()) == entry['offered']
    return destinations


def independent_totals(rep):
    rows = rep['indexed_profile']
    single, center, outer, disjoint = [sum(w[i] * w[-1] for w in rows) for i in range(4)]
    assert single % 2 == 0 and outer == 2 * center and disjoint % 4 == 0
    return single // 2, center, disjoint // 4


@lru_cache(maxsize=64)
def role_multiplicities(shape):
    counts = []
    for k in (2, 3, 4):
        by_roles = Counter()
        for group_set in combinations_with_replacement(range(len(shape)), k):
            ways = prod(comb(n, group_set.count(g)) for g, n in enumerate(shape))
            if ways == 0:
                continue
            if k == 2:
                by_roles[group_set] += ways
            elif k == 3:
                for t, center in enumerate(group_set):
                    by_roles[(center, *group_set[:t], *group_set[t+1:])] += ways
            else:
                for t in (1, 2, 3):
                    first = (group_set[0], group_set[t])
                    second = tuple(group_set[i] for i in range(1, 4) if i != t)
                    key = (*min(first, second), *max(first, second))
                    by_roles[key] += ways
        assert sum(by_roles.values()) == comb(sum(shape), k) * (1 if k == 2 else 3)
        counts.append(tuple(by_roles[key] for key in sorted(by_roles)))
    return counts


def serialized_totals(reading):
    shape, bits = reading
    assert set(bits) <= {'0', '1'}
    blocks = role_multiplicities(tuple(shape))
    assert sum(map(len, blocks)) == len(bits)
    pos = 0
    answers = []
    for block in blocks:
        answers.append(sum(n for bit, n in zip(bits[pos:pos+len(block)], block, strict=True) if bit == '1'))
        pos += len(block)
    return tuple(answers)


def ledger_mutations(main):
    r, f = 6, (2, 4)
    original = main[r, f, 1]['classes'][0]
    destinations = main[r, f, 2]['classes']
    for error in ('wrong multiplicity', 'wrong child', 'spent name', 'deleted membership bit'):
        e, targets = deepcopy(original), deepcopy(destinations)
        if error == 'wrong multiplicity':
            e['steps'][0][1] += 1
        elif error == 'wrong child':
            e['steps'][0][2] = 1 - e['steps'][0][2]
        elif error == 'spent name':
            e['steps'][0][0][0] = 1
        else:
            broken = targets[e['steps'][0][2]]['relation']
            buf = bytes.fromhex(broken[1])
            bitmask = int.from_bytes(buf, 'little')
            broken[1] = (bitmask & (bitmask - 1)).to_bytes(len(buf), 'little').hex()
        try:
            verify_steps(r, f, e, targets)
        except AssertionError:
            continue
        raise AssertionError(f'Undetected ledger corruption: {error}')


def audit(pilot=False):
    primary = records(RUN / 'levels.jsonl')
    other = records(STUDY / 'independent' / 'census.jsonl')
    summary = json.loads((RUN / 'comparison.json').read_text())
    cross = {(x['width'], tuple(x['forbidden']), x['rank']): x for x in other}
    main = {(x['r'], tuple(x['F']), x['rank']): x for x in primary}
    roster = {(r, tuple(sorted({t for k in range(r // 2 + 1) if mask >> k & 1 for t in (k, r-k)})), j)
              for r in (4, 6, 8, 10) for mask in range(1, 1 << (r // 2 + 1))
              if not mask & (mask << 1) for j in range(5)}
    assert set(main) == set(cross) == roster and len(main) == len(primary) == len(other) == 215
    ledger_mutations(main)
    results = defaultdict(Counter)
    collisions = defaultdict(Counter)
    examples = {}
    for x, report in zip(primary, summary, strict=True):
        r, f, j = x['r'], tuple(x['F']), x['rank']
        if pilot and (r, f) != (10, (4, 6)):
            continue
        alt = cross[r, f, j]
        assert (r, f, j) == (report['r'], tuple(report['F']), report['rank'])
        entries = x['classes']
        assert len(entries) == x['readings'] == report['states'] == report['readings']
        assert len(entries) == alt['relation_classes'] == alt['reading_classes']
        assert not x['matches'] and not report['targets'] and not alt['matches']
        assert len({(tuple(e['reading'][0]), e['reading'][1]) for e in entries}) == len(entries)
        assert sum(e['paths'] for e in entries) == x['paths'] == report['paths'] == alt['named_histories']
        assert sum(e['paths'] for e in entries if e['offered'] == 0) == report['stopped']
        assert len({tuple(e['totals']) for e in entries}) == len(entries) == report['aggregate_patterns']
        others = {u['relation_digest']: u for u in alt['representatives']}
        assert len(others) == len(entries)
        healthy = any(k in f and k + 2 in f for k in range(r-1)) and any(0 < k < r for k in f)
        targets = main[r, f, j+1]['classes'] if j < 4 else []
        incoming = Counter()
        witnessed = set()
        for e in entries:
            assert len(e['history']) == j
            shape, bits = e['relation']
            assert sum(shape) == r + (r-4)*j
            key, num = digest_and_mass(tuple(shape), bytes.fromhex(bits))
            u = others.pop(key)
            assert num == e['missing'] and e['paths'] == u['named_histories']
            assert tuple(e['totals']) == independent_totals(u) == serialized_totals(e['reading'])
            assert e['offered'] == (e['totals'][0] if j or healthy else 0)
            if j < 4:
                for idx, cost in verify_steps(r, f, e, targets).items():
                    incoming[idx] += cost * e['paths']
                for pair, _, idx in e['steps']:
                    if targets[idx]['history'] == [*e['history'], pair]:
                        witnessed.add(idx)
            else:
                assert not e['steps']
        assert not others
        assert [incoming[k] for k in range(len(targets))] == [e['paths'] for e in targets]
        assert witnessed == set(range(len(targets)))
        if j == 0:
            assert len(entries) == 1 and x['paths'] == 1
        scores = [tuple(e['totals']) for e in entries]
        for a, b in combinations(range(len(scores)), 2):
            ups, downs = scores[a], scores[b]
            for name, left, right in [('S', ups[0], downs[0]), ('overlap', ups[1], downs[1]),
                                      ('disjoint', ups[2], downs[2]), ('all_I', sum(ups[1:]), sum(downs[1:]))]:
                if left == right:
                    collisions[name][j] += 1
                    examples.setdefault(name, (r, f, j, entries[a]['history'], entries[b]['history'], ups, downs))
        assert comb(len(entries), 2) == report['pairs']
        results[j].update(cells=1, empty=int(not entries), states=len(entries), paths=x['paths'],
                          pairs=report['pairs'], stopped=report['stopped'],
                          steps=sum(len(e['steps']) for e in entries))
    tie_counts = {name: [collisions[name][j] for j in range(5)]
                  for name in ('S', 'overlap', 'disjoint', 'all_I')}
    return dict(levels=dict(results), collisions_by_rank=tie_counts, first_examples=examples)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    if not __debug__:
        raise RuntimeError('assertions required')
    print(json.dumps(audit(parser.parse_args().pilot), indent=2))
