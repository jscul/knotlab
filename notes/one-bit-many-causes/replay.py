"""One Bit, Many Causes. Standalone finite replay, Python 3.9+.

Compute allowed words by trying all four old input assignments at every
birth. No parity update, rule for partner sets, or study files are needed.
Run with assertions enabled: python3 replay.py
"""

from fractions import Fraction
from functools import cache
from itertools import product

BITS = tuple(product((0, 1), repeat=2))
OPENING = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))


def primitive(ones):
    return ones in (0, 8) or ones % 2 == 1


def issue(birth):
    # Retain the original birth number even when an earlier birth is omitted.
    return tuple(range(6 * birth + 3, 6 * birth + 9))


class Words:
    """Reduced binary decision diagram of allowed assignments, in name order."""

    def __init__(self):
        self.nodes = [(float("inf"), 0, 0), (float("inf"), 1, 1)]
        self.index = {}

    def node(self, name, zero, one):
        if zero == one:
            return zero
        assert name < min(self.nodes[zero][0], self.nodes[one][0])
        key = name, zero, one
        if key not in self.index:
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def table(self, names, allowed):
        """An allowed-word table whose entries depend only on the number of ones."""
        @cache
        def build(i, ones):
            if i == len(names):
                return int(allowed[ones])
            return self.node(names[i], build(i + 1, ones), build(i + 1, ones + 1))

        return build(0, 0)

    def birth(self, root, pair, fresh=None):
        """Attach and forget both inputs. With no fresh names, test only legality.

        Follow four copies of the old relation at once. Each copy gets
        its own setting of the two payers and the SAME other letters.
        At the last old letter, try each possible weight of the fresh six.
        """
        @cache
        def visit(roots):
            i = min(self.nodes[r][0] for r in roots)
            if i == float("inf"):
                out = [any(ok and primitive(a + b + w)
                           for ok, (a, b) in zip(roots, BITS)) for w in range(7)]
                if fresh is None:
                    return not all(out)
                return self.table(fresh, out)

            def take(r, bit):
                return self.nodes[r][1 + bit] if self.nodes[r][0] == i else r

            if i in pair:
                pos = pair.index(i)
                return visit(tuple(take(r, bits[pos]) for r, bits in zip(roots, BITS)))
            left = visit(tuple(take(r, 0) for r in roots))
            if fresh is None and left:
                return True
            right = visit(tuple(take(r, 1) for r in roots))
            return right if fresh is None else self.node(i, left, right)

        result = visit((root,) * 4)
        visit.cache_clear()
        return result

    def check(self, root, live):
        """Verify both kinds of word exist and missing words have one parity.

        If a name is skipped on the way to a refusal, either value there
        would give a refusal. Otherwise combine the two suffix parities.
        One missing parity implies every one-name erasure is free.
        """
        names = sorted(live)
        assert root not in (0, 1)

        @cache
        def parity(r, offset):
            if r == 1:
                return None
            if r == 0:
                assert offset == len(names)
                return 0
            name, zero, one = self.nodes[r]
            assert name == names[offset]
            a, b = parity(zero, offset + 1), parity(one, offset + 1)
            if b is None:
                return a
            assert a is None or a == 1 - b
            return 1 - b

        result = parity(root, 0)
        parity.cache_clear()
        return result

    def missing_sixes(self, root, last):
        """Exact sets of missing suffixes at all viable fixed exterior words."""
        pending, seen, suffixes = [root], set(), set()
        while pending:
            r = pending.pop()
            if r in seen or r == 1:
                continue
            seen.add(r)
            name, zero, one = self.nodes[r]
            if name < last[0]:
                pending.extend((zero, one))
            else:
                suffixes.add(r)
        return suffixes


def replay(choices, check_prices=False):
    d = Words()
    live = set(range(1, 9))
    root = d.table(tuple(sorted(live)), [primitive(w) for w in range(9)])
    assert d.check(root, live) == 0

    def can(pair):
        assert len(set(pair)) == 2 and set(pair) <= live
        return d.birth(root, pair)

    def size(name):
        return 1 + sum(can((name, other)) for other in live - {name})

    def pay(k, pair, expected_size=None):
        nonlocal root, live
        assert can(pair), (k, pair)
        if expected_size is not None:
            assert size(pair[0]) == size(pair[1]) == expected_size
        fresh = issue(k)
        assert live.isdisjoint(fresh)
        root = d.birth(root, pair, fresh)
        live = live.difference(pair).union(fresh)
        assert d.check(root, live) == ((len(live) - 8) // 4) % 2

    def read(six):
        # Compare whole six-letter truth tables using canonical node IDs.
        assert tuple(sorted(live)[-6:]) == six
        by_parity = {p: d.table(six, [w in (0, 6) or w % 2 != p for w in range(7)])
                     for p in (0, 1)}
        actual = d.missing_sixes(root, six)
        assert actual and actual <= set(by_parity.values())
        return {p for p in by_parity if by_parity[p] in actual}

    for k, pair in enumerate(OPENING, 1):
        pay(k, pair)
    assert len(live) == 32 and read(issue(6)) == {0}

    lost, prices = [], []
    for i, choice in enumerate(choices):
        k = 7 + 4 * i
        s, u, v, w, x = map(issue, range(k - 1, k + 4))
        t = s[4:]
        watch = t[0], u[2]
        measure = check_prices and choices == "CCCC"
        pay(k, s[:2], 6 if measure else None)
        pay(k + 1, s[2:4], 10 if measure else None)
        assert can(watch)
        if i == 3:
            assert k + 2 == 21 and watch == (115, 119)
        cross = u[0], v[0]
        options = {"C": cross, "U": u[:2], "V": v[:2]}
        assert all(can(pair) for pair in options.values())
        if check_prices and i == 1:
            # Try all 36 crosses, watching an unspent member of U in each.
            # The two sixes are exchangeable internally before any such birth.
            a, b = map(size, cross)
            assert a == b and len(live) == 56
            for left, right in product(u, v):
                pair = left, right
                target = t[0], next(name for name in u if name != left)
                assert can(pair) and can(target)
                trial = d.birth(root, pair, w)
                assert d.birth(trial, target) == (choices[0] != "C")
            prices.append(36 * Fraction(2, len(live) * (a - 1)))
        if choice == "-":
            assert set(w).isdisjoint(live)
        else:
            pay(k + 2, options[choice], 14 if measure else None)
        lost.append(not can(watch))
        pay(k + 3, t, 2 if measure else None)
        assert live.isdisjoint(s)
        # Predictions are checked only AFTER the physical calculation.
        all_cross = all(c == "C" for c in choices[:i + 1])
        assert lost[-1] == all_cross
        assert read(x) == ({0} if all_cross else {0, 1})
    return lost, prices


def verify():
    if not __debug__:
        raise SystemExit("Run without -O. The checks use assertions.")
    for choices in product("CUV", repeat=4):
        replay(choices)
    print("All 81 four-round histories passed, including both legal alternatives.")
    actual, price = replay("CCCC", check_prices=True)
    assert actual == [True] * 4 and price == [Fraction(9, 91)]
    print("Birth 21 removes (115, 119).")
    for i in range(3):
        lost, _ = replay("C" * i + "-" + "C" * (3 - i))
        assert lost == [True] * i + [False] * (4 - i)
        later = [9 + 4 * j for j in range(i + 1, 4)]
        print(f"Omit birth {9 + 4*i} only: meetings saved at later births {later}.")
    rival, adjusted = replay("UCCC", check_prices=True)
    assert not rival[1] and adjusted == [Fraction(9, 203)]
    print(f"At birth 13 the two cross probabilities are {price[0]} and {adjusted[0]}.")
    print("Only the first history loses the corresponding meeting on that cross.")


if __name__ == "__main__":
    verify()
