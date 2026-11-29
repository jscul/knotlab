"""Read extensions exactly on every decorated cycle in the frozen family."""
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations

from projection_audit import HERE, columns, graph, load, steps, universe


def full_wheel(k):
    """Keep assignment bits for the centre and cycle. Each new distinction occurs once."""
    n = k + 1
    cols = columns(n)
    full = universe(n)
    allowed = full
    choices = [(full ^ col, col) for col in cols]
    knots = []
    for i in range(k):
        a, b = i + 1, (i + 1) % k + 1
        knots.extend([(0, a, b), (a, b, n + i)])
        allowed &= (cols[0] | cols[a] | cols[b]) & ~(cols[0] & cols[a] & cols[b])
        # Fixing the new value to zero requires a one at a or b, and conversely.
        choices.append((cols[a] | cols[b], full ^ (cols[a] & cols[b])))

    @lru_cache(maxsize=None)
    def free(chosen):
        buckets = [allowed]
        for v in chosen:
            buckets = [block & condition for block in buckets for condition in choices[v]]
            if 0 in buckets:
                return False
        return True

    minimal = []
    for size in range(1, 7):
        for selected in combinations(range(2 * k + 1), size):
            if not free(selected) and all(free(selected[:j] + selected[j + 1:]) for j in range(size)):
                minimal.append(selected)
    placed = set(map(frozenset, knots))
    assert {frozenset(s) for s in minimal if len(s) <= 3} == placed
    return minimal, steps(graph(knots))


def orbit(mask):
    return min(r[i:] + r[:i] for r in (mask, mask[::-1]) for i in range(len(mask)))


def main():
    archives = load('wheels')
    result = {}
    for k in range(7, 12):
        minimal, dist = full_wheel(k)
        # Deleting an added distinction preserves all projections on those retained.
        # Its two neighbours already share a pair, so it cannot shorten a path.
        family = {orbit(tuple((m >> i) & 1 for i in range(k))) for m in range(1 << k)}
        rows = [r for r in archives if r['k'] == k]
        seen = set()
        counts = Counter()
        for r in rows:
            bits = tuple(r['knots given a new knot on their pair without the closed distinction'])
            seen.add(orbit(bits))
            kept = list(range(k + 1)) + [k + 1 + i for i, bit in enumerate(bits) if bit]
            names = {v: i for i, v in enumerate(kept)}
            bonds = [s for s in minimal if all(v in names for v in s)]
            short = {tuple(sorted((names[a], names[b]))) for s in bonds for a, b in combinations(s, 2)
                     if len(s) <= dist[a][b] + 1}
            stored = {(q['x'], q['y']) for q in r['shortcuts']}
            assert max(dist[a][b] for a, b in combinations(kept, 2)) <= 4
            counts['patterns'] += 1
            counts['faithfulness matches'] += bool(r['faithful'])
            counts['unordered pairs'] += len(kept) * (len(kept) - 1) // 2
            at_most = {tuple(sorted((a, b))) for s in bonds for a, b in combinations(s, 2)
                       if len(s) <= dist[a][b] + 2}
            counts['pairs above equality or unbonded'] += len(kept) * (len(kept) - 1) // 2 - len(at_most)
            counts['short patterns'] += bool(short)
            counts['short pairs'] += len(short)
            counts['pair-set discrepancies'] += stored != short
            candidates = {frozenset(names[v] for v in s) for s in bonds}
            counts['invalid stored witnesses'] += sum(frozenset(q['bond']) not in candidates
                                                      for q in r['shortcuts'])
            for x, y in short:
                counts['short pairs at ' + str(dist[kept[x]][kept[y]]) + ' steps'] += 1
        assert family == seen and len(seen) == len(rows)
        counts['projected supports at sizes 1 to 6 on the fully decorated cycle'] = sum(
            1 for s in range(1, 7) for _ in combinations(range(2 * k + 1), s))
        result[k] = counts
    (HERE / 'wheel_counts.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
