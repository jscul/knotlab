"""Small exact checks for From Possibility to Magnitude. Python 3.9+, no packages.

This is a first-meeting decoder, not the general proof. Only Boolean answers
and the roster reach decode(). The tests use no private research files.
"""
from fractions import Fraction
from itertools import combinations, product
from math import comb


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def words(n):
    return product((0, 1), repeat=n)


def allows(row):
    return sum(row) % 2 == 1 or min(row) == max(row)


def flip(row, p):
    return tuple(bit ^ (i in p) for i, bit in enumerate(row))


def swap(row, p):
    i, j = p
    return flip(row, p) if row[i] != row[j] else row


def truth():
    """Hide two inputs by testing all four possible fillings."""
    return {row for row in words(12)
            if not any(allows(row[:6] + xy) and allows(xy + row[6:])
                       for xy in words(2))}


def observations(h, roster):
    """Use integer masks only to accelerate literal set membership tests."""
    def encode(row):
        return sum(b << i for i, b in enumerate(row))

    def mask(p):
        return sum(1 << i for i in p)

    missing = {encode(row) for row in h}
    moves = [mask(pair) for pair in combinations(roster, 2)]
    keep = {p: {x for x in missing if x ^ p in missing} for p in moves}
    fail = {(p, q) for p, q in combinations(moves, 2)
            if any(x ^ p ^ q not in missing for x in keep[p] & keep[q])}

    def single(p):
        return bool(keep[mask(p)])

    def interfere(p, q):
        a, b = mask(p), mask(q)
        return (a, b) in fail or (b, a) in fail

    return single, interfere


def decode(roster, single, interfere, r):
    """Recover the two groups with one arbitrary reference. No word is input."""
    require(all(single(pair) for pair in combinations(roster, 2)), "parts")
    others = set(roster) - {r}
    links = {i: set() for i in others}
    for i, j, k in combinations(sorted(others), 3):
        splits = [(i, j, k), (i, k, j), (j, k, i)]
        zero = [(a, b) for a, b, c in splits if not interfere((a, b), (c, r))]
        if len(zero) == 1:
            a, b = zero[0]
            links[a].add(b)
            links[b].add(a)
    # Each component of the temporary links is a child group of the first site.
    children = []
    while others:
        group = {others.pop()}
        todo = list(group)
        while todo:
            for v in links[todo.pop()] & others:
                group.add(v)
                others.remove(v)
                todo.append(v)
        children.append(sorted(group))
    require(sorted(map(len, children)) == [1, 1, 1, 1, 1, 6], "first grouping")
    b = max(children, key=len)
    a = sorted(set(roster) - set(b))
    # All four-way tests with three from B and r must give no further split.
    for i, j, k in combinations(b, 3):
        answers = [interfere((s, t), (u, r))
                   for s, t, u in [(i, j, k), (i, k, j), (j, k, i)]]
        require(answers.count(False) != 1, "unexpected subdivision")
    for arm in (sorted(set(a) - {r}), b):
        i, j = arm[:2]
        require(interfere((i, r), (j, r)), "restriction")
    # The recovered sites each have six odd directions and one even direction.
    # Type C allows an even local row, excluding zero and the odd-place mask.
    # The connecting bits therefore equal the two parities and must oppose.
    def missing(row):
        left, right = (sum(row[i] for i in arm) for arm in (a, b))
        return 0 < left < 6 and 0 < right < 6 and (left + right) % 2 == 1

    return {row for row in words(len(roster)) if missing(row)}


def main():
    seed = {row for row in words(8) if not allows(row)}
    require(len(seed) == 126, "seed")
    for i in range(8):
        require(len({w[:i] + w[i+1:] for w in words(8) if w not in seed})
                == 2**7, "nonfree proper projection")
    h = truth()
    require(len(h) == 1920, "first meeting")
    roster = range(12)
    single, interfere = observations(h, roster)
    for reference in roster:
        require(decode(roster, single, interfere, reference) == h, "recovery")
    print("Recovered all 4,096 answers for each of 12 reference choices.")

    x = tuple(map(int, "110000001110"))
    p, q = (0, 6), (1, 7)
    trials = x, flip(x, p), flip(x, q), flip(flip(x, p), q)
    require([w in h for w in trials] == [True, True, True, False], "cover")
    for row in trials:
        s = "".join(map(str, row))
        print(s[:6], s[6:], "missing" if row in h else "allowed")

    minority = {w for w in h if any(sum(g) in (1, 5) for g in (w[:6], w[6:]))}
    require(len(minority) == 720, "minority")
    totals = {False: 0, True: 0}
    for pair in combinations(roster, 2):
        i, j = pair
        cross = i < 6 <= j
        totals[cross] += 1
        lost = {w for w in h if swap(w, pair) not in h}
        require(lost <= minority, "unexpected loss")
        exterior = lambda w: tuple(v for k, v in enumerate(w) if k not in pair)
        a, b = ({exterior(w) for w in h if (w[i], w[j]) == ab}
                for ab in [(0, 1), (1, 0)])
        k = len(a) + len(b)
        require(len(lost) == k - 2 * len(a & b), "intersection")
        disagreement = sum(w[i] != w[j] and w not in h for w in words(12))
        require(disagreement == 2**11 - k == (1088 if cross else 1056), "count")
        probabilities = (Fraction(len(lost), len(h)),
                         Fraction(2 * len(lost), len(h) + len(minority)),
                         Fraction(len(lost), 2 * len(minority)))
        expected = (Fraction(1, 32), Fraction(1, 22), Fraction(1, 24))
        require(probabilities == (expected if cross else (0, 0, 0)), "weights")
    require(totals == {False: 2 * comb(6, 2), True: 36}, "pair tally")
    print("All 66 pairs verified. Within: 1,056 / 0. Across: 1,088 / 60 losses.")
    print("Across under the three word weightings: 1/32, 1/22, 1/24.")

    # Outside the known law, a single-coordinate translation commutes
    # with all reversals but need not commute with a literal exchange.
    shifted = {flip(w, (0,)) for w in seed}
    s0, i0 = observations(seed, range(8))
    s1, i1 = observations(shifted, range(8))
    pairs = list(combinations(range(8), 2))
    require(all(s0(p) == s1(p) for p in pairs), "shifted singles")
    require(all(i0(p, q) == i1(p, q) for p, q in combinations(pairs, 2)), "shift")
    losses = [Fraction(sum(swap(w, (0, 1)) not in table for w in table),
                       len(table)) for table in (seed, shifted)]
    require(losses == [0, Fraction(1, 63)], "translation control")
    print("Translated seed: same unrestricted answers, loss changes from 0 to 1/63.")


if __name__ == "__main__":
    main()
