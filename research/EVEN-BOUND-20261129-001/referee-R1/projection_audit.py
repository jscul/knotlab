"""Independently obtain all minimal constrained supports from the allowed assignment table."""
import argparse
import gzip
import json
import math
import random
from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent


@lru_cache(maxsize=None)
def universe(n):
    return (1 << (1 << n)) - 1


@lru_cache(maxsize=96)
def columns(n):
    full = universe(n)
    return [(full // ((1 << (1 << v)) + 1)) << (1 << v) for v in range(n)]


@lru_cache(maxsize=8192)
def shattered(n, states):
    """Bit indexed by S is one iff the projection on S contains every assignment."""
    if not states or states == universe(n):
        return states
    half = 1 << (n - 1)
    low, high = states & universe(n - 1), states >> half
    forget = shattered(n - 1, low | high)
    include = shattered(n - 1, low) & shattered(n - 1, high)
    return forget | (include << half)


def truth(knots):
    n = 1 + max(max(t) for t in knots)
    cols = columns(n)
    states = universe(n)
    for a, b, c in knots:
        states &= (cols[a] | cols[b] | cols[c]) & ~(cols[a] & cols[b] & cols[c])
    assert states
    free = shattered(n, states)
    bad = universe(n) ^ free
    minimal = bad
    for i, col in enumerate(cols):
        minimal &= ~((bad << (1 << i)) & col)
    supports = []
    while minimal:
        bit = minimal & -minimal
        supports.append(bit.bit_length() - 1)
        minimal ^= bit
    return states.bit_count(), supports


def graph(knots):
    adj = [set() for _ in range(1 + max(max(t) for t in knots))]
    for t in knots:
        for v, w in combinations(t, 2):
            adj[v].add(w)
            adj[w].add(v)
    return adj


def steps(adj):
    dist = []
    for start in range(len(adj)):
        row = [-1] * len(adj)
        row[start] = 0
        queue = deque([start])
        while queue:
            x = queue.popleft()
            for y in adj[x]:
                if row[y] < 0:
                    row[y] = row[x] + 1
                    queue.append(y)
        assert -1 not in row
        dist.append(row)
    return dist


def read_patch(knots):
    nstates, supports = truth(knots)
    adj = graph(knots)
    dist = steps(adj)
    n = len(adj)
    placed = {sum(1 << v for v in t) for t in knots}
    faithful = {s for s in supports if s.bit_count() <= 3} == placed
    least = {}
    for support in supports:
        size = support.bit_count()
        if size < 3:  # A two-place tie affects faithfulness but is not a canonical bond.
            continue
        for pair in combinations((v for v in range(n) if support & (1 << v)), 2):
            least[pair] = min(size, least.get(pair, size))
    short = {p for p, size in least.items() if size <= dist[p[0]][p[1]] + 1}
    return nstates, supports, faithful, short, dist, least


def cyclic_witnesses(knots, limit):
    """Least directed costs via all-pairs relaxation; enumerate cyclic witnesses once."""
    adj = graph(knots)
    n = len(adj)
    colour = {}
    # A backtracking proper colouring, choosing the most constrained distinction first.
    def colour_next():
        if len(colour) == n:
            return True
        choices = {v: {0, 1, 2} - {colour[w] for w in adj[v] if w in colour}
                   for v in range(n) if v not in colour}
        v = min(choices, key=lambda u: (len(choices[u]), -len(adj[u]), u))
        for label in sorted(choices[v]):
            colour[v] = label
            if colour_next():
                return True
            del colour[v]
        return False
    assert colour_next()
    cost = [[0 if i == j else 2 * n for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in adj[i]:
            cost[i][j] = (colour[j] - colour[i]) % 3
    for k in range(n):
        for i, row in enumerate(cost):
            via = row[k]
            for j in range(n):
                row[j] = min(row[j], via + cost[k][j])
    supports = set()
    def visit(first, last, used, length, spent):
        returned = spent + cost[last][first]
        if length >= 3 and returned <= 3 * (length - 2):
            supports.add(used)
            return  # every extension contains this already-constrained support
        if length == limit or returned > 3 * (limit - 2):
            return
        for v in range(first + 1, n):
            if not used & (1 << v):
                visit(first, v, used | (1 << v), length + 1, spent + cost[last][v])
    for first in range(n):
        visit(first, first, 1 << first, 1, 0)
    # A projection is constrained iff it contains a minimal constrained support.
    # Discard redundant cycles before comparing the two upward-closed families.
    minimal = set()
    for s in sorted(supports, key=int.bit_count):
        if all(t & s != t for t in minimal):
            minimal.add(s)
    return minimal


def criterion(rows, computed, size):
    total, disagreements = 0, 0
    for idx, record in rows:
        knots = record['T']
        n = 1 + max(max(t) for t in knots)
        supports = computed.get(idx)
        if supports is None:
            _, supports = truth(knots)
        expected = {m for m in supports if m.bit_count() <= size}
        found = cyclic_witnesses(knots, size)
        total += sum(math.comb(n, s) for s in range(1, min(size, n) + 1))
        if found != expected:
            for s in range(1, min(size, n) + 1):
                for chosen in combinations(range(n), s):
                    m = sum(1 << v for v in chosen)
                    disagreements += any(x & m == x for x in expected) != any(x & m == x for x in found)
    return {'patches': len(rows), 'nonempty sets': total, 'disagreements': disagreements}


def aggregate(rows, stored_direct, criterion_size=None):
    counts = Counter()
    subgroups = defaultdict(Counter)
    captured = {}
    sizes = Counter()
    for i, record in enumerate(rows):
        knots = record['T']
        states, supports, faithful, short, dist, least = read_patch(knots)
        archived = {(q['x'], q['y']) for q in record['shortcuts']}
        counts['patches'] += 1
        counts['patches with a shortcut'] += bool(short)
        counts['pairs with a shortcut'] += len(short)
        counts['archives with different shortcut pair set'] += short != archived
        counts['archived invalid shortcut witnesses'] += sum(
            sum(1 << v for v in q['bond']) not in supports
            or q['x'] not in q['bond'] or q['y'] not in q['bond']
            or len(q['bond']) > 1 + dist[q['x']][q['y']] for q in record['shortcuts'])
        counts['faithful patches'] += faithful
        counts['patches with a constrained pair'] += any(m.bit_count() == 2 for m in supports)
        counts['unordered pairs'] += math.comb(len(dist), 2)
        counts['unbonded pairs'] += math.comb(len(dist), 2) - len(least)
        counts['finite pairs above steps plus one'] += sum(s > dist[a][b] + 2 for (a, b), s in least.items())
        if stored_direct:
            counts['stored state-count discrepancies'] += states != record['states']
            counts['stored faithfulness discrepancies'] += faithful != record['faithful']
        sizes[len(knots)] += 1
        off = record['shape']['counts off the selvage']
        kind = 'some under six' if any(v < 6 for v in off) else (
            'some odd above six' if any(v % 2 for v in off) else 'all even and at least six')
        subgroups[kind]['short' if short else 'no shortcut'] += 1
        if not stored_direct:
            unbonded = math.comb(len(dist), 2) - len(least)
            above = sum(size > dist[a][b] + 2 for (a, b), size in least.items())
            subgroups[kind]['unbonded pairs'] += unbonded
            subgroups[kind]['finite pairs above steps plus one'] += above
            subgroups[kind]['patches with every pair at equality'] += not (short or unbonded or above)
        if criterion_size and 3 <= len(knots) <= 9:
            captured[i] = supports
    result = {'totals': counts, 'by stored count class': subgroups, 'by knots': sizes}
    if captured:
        result['criterion'] = criterion([(i, rows[i]) for i in captured], captured, criterion_size)
    return result


def load(name):
    with gzip.open(STUDY / (name + '.json.gz'), 'rt') as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('part', choices=['general', 'even', 'seeded', 'criterion-seeded'])
    ap.add_argument('--pilot', action='store_true')
    args = ap.parse_args()
    all_rows = load('patches')
    rows = all_rows['seeded' if args.part == 'criterion-seeded' else args.part]
    del all_rows
    if args.pilot:
        rows = rows[-4:]
    if args.part == 'criterion-seeded':
        selected = random.Random(13).sample(rows, min(100, len(rows)))
        result = criterion(list(enumerate(selected)), {}, 5)
    else:
        result = aggregate(rows, args.part != 'general', 6 if args.part == 'even' else None)
    if args.pilot:
        print(json.dumps(result))
    else:
        path = HERE / ('projection_' + args.part + '.json')
        path.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
