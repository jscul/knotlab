"""Count every chronological tree assignment with the one-site depth profiles."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import prod

from check_profiles import make_tree, shape_and_marks


def count_levels(tree):
    _, marks = shape_and_marks(tree, True)
    levels = defaultdict(list)
    sizes = []
    histograms = []
    for index, (depth, degree, profile) in enumerate(marks):
        levels[depth].append(index)
        histogram = dict(profile)
        sizes.append(sum(histogram.values()))
        histogram.pop((0, degree))
        histograms.append(Counter(histogram))
    nines = [i for i, size in enumerate(sizes) if size == 9]
    assert len(nines) == 2

    def level_count(nodes, older, a_takes, five_to):
        options = []
        for node in nodes:
            choices = []
            for batch in combinations(older, len(tree[node])):
                if any(child >= node for child in batch):
                    continue
                if sizes[node] == 10 and a_takes not in batch:
                    continue
                if node in nines and (node == five_to) != any(sizes[i] == 5 for i in batch):
                    continue
                combined = Counter()
                for child in batch:
                    combined.update({(d + 1, degree): n for (d, degree), n in marks[child][2]})
                if combined == histograms[node]:
                    choices.append(sum(1 << i for i in batch))
            options.append(choices)
        options.sort(key=len)

        @cache
        def complete(position, remaining):
            if position == len(options):
                return int(remaining == 0)
            return sum(complete(position + 1, remaining ^ group)
                       for group in options[position] if (group & remaining) == group)

        return complete(0, sum(1 << i for i in older))

    split_counts = Counter()
    last = max(levels)
    for a_takes in nines:
        for five_to in nines:
            count = prod(level_count(levels[d], levels[d + 1], a_takes, five_to)
                         for d in range(last))
            split_counts[a_takes == five_to] += count
    return split_counts


if __name__ == "__main__":
    counts = count_levels(make_tree((0,), True))
    assert counts[False] == counts[True] > 0
    print(f"All compatible 31-node chronological assignments: {counts[False]} and {counts[True]}")
