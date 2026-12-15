"""Check chronological parent assignments and the two historical query rules."""

import argparse
from collections import defaultdict
from itertools import combinations, product


def rooted_shape(parents):
    shapes = []
    for predecessors in parents:
        children = "".join(sorted(shapes[index] for index in predecessors))
        shapes.append(f"({children})")
    return shapes[-1]


def check(size):
    by_answers = defaultdict(set)
    tree_count = 0
    for destinations in product(*(range(i + 1, size) for i in range(size - 1))):
        parents = [[] for _ in range(size)]
        for i, dest in enumerate(destinations):
            parents[dest].append(i)
        degrees = tuple(map(len, parents))
        if max(degrees) > 3:
            continue
        tree_count += 1
        unchanged_positives = set()
        recovered_arcs = set()
        for i, j in combinations(range(size), 2):
            restored = [0] * size
            for changed in (i, j):
                restored[changed] += 1
                if changed < size - 1:
                    restored[destinations[changed]] += 1
            if restored[j] >= 2:
                recovered_arcs.add((i, j))
            unchanged_positives.update((a, i, j) for a, count in enumerate(restored)
                                       if a not in (i, j) and count >= 2)
        assert recovered_arcs == set(enumerate(destinations))
        expected = {(a, i, j) for a, incoming in enumerate(parents)
                    for i, j in combinations(incoming, 2)}
        assert unchanged_positives == expected
        by_answers[degrees, frozenset(unchanged_positives)].add(rooted_shape(parents))
    ambiguous = sum(len(shapes) > 1 for shapes in by_answers.values())
    maximum = max(map(len, by_answers.values()))
    print(f"nodes={size}, trees={tree_count}, distinct answer classes={len(by_answers)}, "
          f"classes with different unnamed trees={ambiguous}, maximum shapes={maximum}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("max_size", type=int, choices=range(2, 9))
    for size in range(2, parser.parse_args().max_size + 1):
        check(size)
