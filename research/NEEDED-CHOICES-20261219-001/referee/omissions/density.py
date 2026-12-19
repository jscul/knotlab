"""Check ranks of the historical parity equations on fixed finite payment lists."""

import argparse
from collections import Counter
from itertools import combinations
import json
import resource
import sys
from time import perf_counter


def rank(rows):
    pivots = {}
    for row in rows:
        while row:
            bit = row.bit_length() - 1
            if bit not in pivots:
                pivots[bit] = row
                break
            row ^= pivots[bit]
    return len(pivots)


def inspect(pairs):
    # The seed has eight output names and no color.
    seed = -1
    holder = dict.fromkeys(range(8), seed)
    living = set(holder)
    available = {seed: 8}
    colors = {}
    child_colors = {seed: set()}
    parents = {}
    issues = []
    equations = [(1 << 8) - 1]
    for i, (a, b) in enumerate(pairs):
        assert a in living and b in living and a != b
        used = Counter([holder[a], holder[b]])
        parents[i] = set(used)
        forbidden = set()
        if seed not in used:
            incoming_colors = {colors[p] for p in used}
            if len(incoming_colors) == 1:
                forbidden.update(incoming_colors)
        for p, n in used.items():
            if available[p] == n and len(child_colors[p]) == 1:
                forbidden.update(child_colors[p])
        colors[i] = min(set(range(4)) - forbidden)
        assert any(p == seed or colors[p] != colors[i] for p in used)
        for p, n in used.items():
            available[p] -= n
            child_colors[p].add(colors[i])
            assert available[p] or len(child_colors[p]) >= 2
        living.difference_update([a, b])
        group = range(8 + 6 * i, 8 + 6 * (i + 1))
        holder.update(dict.fromkeys(group, i))
        living.update(group)
        available[i] = 6
        child_colors[i] = set()
        issues.append(sum(1 << j for j in group))
        equations.append(issues[-1] | (1 << a) | (1 << b))

    def rank_after_fixing(births):
        prescribed = sum(issues[i] for i in births)
        return rank(e & ~prescribed for e in equations)

    total_rank = len(pairs) + 1
    assert rank(equations) == total_rank
    classes = [[i for i in colors if colors[i] == c] for c in range(4)]
    assert max(map(len, classes)) >= (len(pairs) + 3) // 4
    ranks = [rank_after_fixing(s) for s in classes]
    assert ranks == [total_rank] * 4

    # Check every subset meeting the producer's stronger separation on short lists.
    count = 0
    if len(pairs) <= 8:
        for n in range(len(pairs) + 1):
            for subset in combinations(range(len(pairs)), n):
                if all(a not in parents[b] and not parents[a] & parents[b]
                       for a, b in combinations(subset, 2)):
                    assert rank_after_fixing(subset) == total_rank
                    count += 1
    return dict(births=len(pairs), classes=list(map(len, classes)),
                reference_rank=total_rank, residual_ranks=ranks,
                rank_fixing_every_issue=rank_after_fixing(list(range(len(pairs)))),
                separated_subsets_checked=count)


def oldest_first(length):
    names = list(range(8))
    pairs = []
    for i in range(length):
        pairs.append(names[:2])
        names = names[2:] + list(range(8 + 6 * i, 8 + 6 * (i + 1)))
    return pairs


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    options = parser.parse_args()
    limit = 1024**3
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    start = perf_counter()
    seed_doubles = [(2*i, 2*i + 1) for i in range(4)]
    cases = {'four_seed_doubles': seed_doubles}
    if not options.pilot:
        cases.update(
            first_four_crosses=[(0, 1), *[(2+i, 8+i) for i in range(4)]],
            first_four_within=[(0, 1), (2, 3), (8, 9), (4, 5), (10, 11)],
            double_four_children=seed_doubles + [(8+6*i, 9+6*i) for i in range(4)],
            newest_six_24=[(0, 1)] + [(8+6*i, 9+6*i) for i in range(23)],
            oldest_names_48=oldest_first(48),
        )
    out = {name: inspect(pairs) for name, pairs in cases.items()}
    assert out['four_seed_doubles']['rank_fixing_every_issue'] == 4
    print(json.dumps(out, indent=2))
    print(f'{perf_counter() - start:.4f} seconds; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB',
          file=sys.stderr)
