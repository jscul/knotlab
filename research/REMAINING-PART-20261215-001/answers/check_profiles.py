"""Check the chronological marks and unnamed shapes of the tree controls."""

import argparse
from collections import Counter
from itertools import product


def make_tree(bits, full_profile):
    tree = []

    def node(*parents):
        tree.append(parents)
        return len(tree) - 1

    def nine(grouped):
        first = node(node())
        second = node(node())
        third = node()
        fourth = node()
        if grouped:
            return node(node(first, second), node(third, fourth))
        return node(node(first, third), node(second, fourth))

    sides = []
    for bit in bits:
        if full_profile:
            branch_x = nine(True)
            branch_y = nine(False)
        else:
            branch_x = node(node(node()))
            branch_y = node(node(), node())
        extra_leaf = node()
        first, second = (branch_y, branch_x) if bit else (branch_x, branch_y)
        sides.append(node(node(first), node(second, extra_leaf)))

    tail = node()
    extra_tail_nodes = 6 if full_profile else 5
    for _ in range(extra_tail_nodes):
        tail = node(tail)
    for side in reversed(sides):
        tail = node(tail, side)
    node(tail)
    return tree


def shape_and_marks(tree, full_profile):
    shapes = []
    histograms = []
    depths = [0] * len(tree)
    for position, parents in enumerate(tree):
        assert all(p < position for p in parents)
        shapes.append("(" + "".join(sorted(shapes[p] for p in parents)) + ")")
        counts = Counter({(0, len(parents)): 1})
        for parent in parents:
            counts.update({(distance + 1, degree): count
                           for (distance, degree), count in histograms[parent].items()})
        histograms.append(counts)
    for position in reversed(range(len(tree))):
        for parent in tree[position]:
            depths[parent] = depths[position] + 1
    marks = tuple((depth, len(parents), tuple(sorted(h.items())) if full_profile else h.total())
                  for depth, parents, h in zip(depths, tree, histograms, strict=True))
    return shapes[-1], marks


def check(k):
    for full_profile, size in ((False, 11 * k + 7), (True, 23 * k + 8)):
        first_marks = None
        shapes = set()
        for bits in product((0, 1), repeat=k):
            tree = make_tree(bits, full_profile)
            assert len(tree) == size
            shape, marks = shape_and_marks(tree, full_profile)
            if first_marks is None:
                first_marks = marks
            assert marks == first_marks and shape not in shapes
            shapes.add(shape)
        print(f"{size} payments, {len(shapes)} distinct shapes with equal marks")

    counts = Counter()
    for destinations in product(*(range(v + 1, 5) for v in range(4))):
        tree = [[] for _ in range(5)]
        for src, dest in enumerate(destinations):
            tree[dest].append(src)
        if len(tree[-1]) == 1 and sorted(map(len, tree)) == [0, 0, 1, 1, 2]:
            shape, _ = shape_and_marks(tree, False)
            counts[shape] += 1
    assert sorted(counts.values()) == [1, 3]
    print("All chronological assignments on the five-payment slice: 1 and 3")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("k", type=int)
    check(parser.parse_args().k)
