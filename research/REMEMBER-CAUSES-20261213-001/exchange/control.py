"""Finite parity control using the local paid and withheld equations."""

from dataclasses import dataclass
from itertools import combinations, product


@dataclass(frozen=True)
class Cell:
    name: str
    left: object
    right: object


def leaves(tree):
    if isinstance(tree, str):
        return [tree]
    return leaves(tree.left) + leaves(tree.right)


def incoming(tree, word, omitted):
    if isinstance(tree, str):
        return word[tree]
    left = incoming(tree.left, word, omitted)
    right = incoming(tree.right, word, omitted)
    if left is None or right is None:
        return None
    if tree.name == omitted:
        return 1 ^ left ^ right
    if left == right == 1:
        return None
    return left ^ right


def table(tree, names, omitted=None):
    result = set()
    for bits in product((0, 1), repeat=len(names)):
        word = dict(zip(names, bits))
        q = incoming(tree, word, omitted)
        if q is not None and q ^ word["X"] == 1:
            result.add(sum(bit << i for i, bit in enumerate(bits)))
    return result


def moves(names, pair):
    left, right = pair
    return (1 << names.index(left)) ^ (1 << names.index(right))


def can_pay(words, requests):
    """Keep one base word for the entire backward square."""
    flips = {0}
    for request in requests:
        flips |= {x ^ request for x in flips}
    return any(all(word ^ flip in words for flip in flips) for word in words)


def tested_vector(tables, first, watch):
    actual, *omissions = tables
    assert can_pay(actual, [first]) and can_pay(actual, [watch])
    assert not can_pay(actual, [first, watch])
    return tuple(int(can_pay(words, [first, watch])) for words in omissions)


def test_comb():
    tree = Cell("h1", "p+", Cell("j", "p-", Cell("k", "t-", Cell("h2", "t+", "u"))))
    names = ["X", *leaves(tree)]
    actual = table(tree, names)
    omissions = {h: table(tree, names, h) for h in ("h1", "h2", "j", "k")}
    for p, t in product(("p-", "p+"), ("t-", "t+")):
        found = tested_vector([actual, omissions["h1"], omissions["h2"]],
                              moves(names, ("X", p)), moves(names, (t, "u")))
        assert found == (int(p == "p+"), int(t == "t+"))
        print(p, t, found)

    group_pairs = [moves(names, pair) for pair in combinations(names, 2)]
    for k in (2, 3, 4):
        tables = [actual, *list(omissions.values())[:k]]
        vectors = {tested_vector(tables, a, b) for a, b in combinations(group_pairs, 2)}
        assert len(vectors) == 1 + k + k * (k - 1) // 2
        print(k, "marked highs:", len(vectors), "distinct answers")


def replace_leaf(tree, old, new):
    if isinstance(tree, str):
        return new if tree == old else tree
    return Cell(tree.name, replace_leaf(tree.left, old, new), replace_leaf(tree.right, old, new))


def test_growing_lists():
    for word in product((0, 1), repeat=3):
        tree = Cell("root", "L", Cell("reserve", "P", "K"))
        current = ["K", "L"]
        marks = []
        for i, bit in enumerate(word):
            name = f"h{i}"
            new = f"continuing{i}"
            tree = replace_leaf(tree, current[bit], Cell(name, f"open{i}", new))
            current[bit] = new
            marks.append(name)
        tree = replace_leaf(tree, current[1], Cell("last", "T", "U"))
        names = ["X", *leaves(tree)]
        tables = [table(tree, names, omitted) for omitted in (None, *marks)]
        assert tested_vector(tables, moves(names, ("P", "X")), moves(names, ("T", "U"))) == word
    print("All eight three-mark histories have their prescribed answers.")


if __name__ == "__main__":
    test_comb()
    test_growing_lists()
