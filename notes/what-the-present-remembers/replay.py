"""Exact finite witnesses for What the Present Remembers. Python 3.9+, no packages."""
from functools import cache
from itertools import combinations, product

# Ordered binary decision diagrams on the integer names. 0 and 1 are constants.
# A shared table and the same order let us compare functions by root equality.
nodes = [(float("inf"), 0, 0), (float("inf"), 1, 1)]


@cache
def node(name, low, high):
    if low == high:
        return low
    assert name < min(nodes[low][0], nodes[high][0])
    nodes.append((name, low, high))
    return len(nodes) - 1


@cache
def combine(union, x, y):
    if x == y:
        return x
    if min(x, y) <= 1:
        if union:
            return 1 if 1 in (x, y) else (y if x == 0 else x)
        return 0 if 0 in (x, y) else (y if x == 1 else x)
    i, a, b = nodes[x]
    j, c, d = nodes[y]
    if i < j:
        c = d = y
    if j < i:
        a = b = x
    return node(min(i, j), combine(union, a, c), combine(union, b, d))


@cache
def fix(root, name, bit):
    i, low, high = nodes[root]
    if i > name:
        return root
    if i == name:
        return high if bit else low
    return node(i, fix(low, name, bit), fix(high, name, bit))


def table(names, predicate):
    """Construct an ordered diagram from a truth table of at most 8 bits."""
    def visit(k, ones):
        if k == len(names):
            return int(predicate(ones))
        return node(names[k], visit(k + 1, ones), visit(k + 1, ones + 1))
    return visit(0, 0)


def forbidden(weight):
    return weight in (2, 4, 6)


def birth(h, pair, fresh):
    # A visible word is missing iff all four assignments to the two hidden
    # inputs fail. For each assignment either the old or the new knot fails.
    x, y = pair
    result = 1
    for a, b in product(range(2), repeat=2):
        old = fix(fix(h, x, a), y, b)
        new = table(sorted(fresh), lambda n: forbidden(n + a + b))
        result = combine(False, result, combine(True, old, new))
    return result


def replay(pairs, omit=None, rename=None):
    names = set(range(1, 9))
    h = table(sorted(names), forbidden)
    yield frozenset(names), h
    for k, inputs in enumerate(pairs, 1):
        if k != omit:
            fresh = range(6*k + 3, 6*k + 9)
            if rename:
                inputs = tuple(map(rename, inputs))
                fresh = tuple(map(rename, fresh))
            assert len(set(inputs)) == 2 and set(inputs) <= names
            assert names.isdisjoint(fresh) and len(set(fresh)) == 6
            h = birth(h, inputs, fresh)
            assert h != 0, f"illegal birth {k}"
            names.difference_update(inputs)
            names.update(fresh)
        yield frozenset(names), h


def offered(state, pair):
    names, h = state
    i, j = sorted(pair)
    assert i < j and {i, j} <= names

    # Does the missing set intersect its translate by the double flip?
    @cache
    def meet(x, y):
        if x == 0 or y == 0:
            return False
        if x == 1 or y == 1:
            return True
        u, lo, hi = nodes[x]
        v, a, b = nodes[y]
        if u < v:
            a = b = y
        if v < u:
            lo = hi = x
        if min(u, v) in (i, j):
            a, b = b, a
        return meet(lo, a) or meet(hi, b)
    result = meet(h, h)
    meet.cache_clear()
    return result


def menu(state):
    return sum(offered(state, p) for p in combinations(sorted(state[0]), 2))


def swap(a, b, size):
    mapping = {}
    for j in range(size):
        mapping[a+j], mapping[b+j] = b+j, a+j
    return lambda i: mapping.get(i, i)


def first_birth():
    # Count the entries on page 5 directly from the two seed constraints.
    missing = {w for w in product((0, 1), repeat=12)
               if all(forbidden(sum(w[:6]) + s) or forbidden(sum(w[6:]) + s)
                      for s in (0, 1, 2))}
    assert len(missing) == 1920
    for i, j in combinations(range(12), 2):
        changed = unequal = 0
        for word in missing:
            trial = list(word)
            trial[i], trial[j] = trial[j], trial[i]
            changed += tuple(trial) not in missing
            unequal += word[i] != word[j]
        assert (changed, unequal) == ((0, 992) if i//6 == j//6 else (60, 960))
    print("First birth: 1,920 missing words, all 66 pair counts verified.")


def small():
    opening = [(1, 2), (3, 9), (4, 10), (5, 11), (15, 21), (16, 22), (6, 17)]
    exchange = swap(12, 18, 3)
    left = opening + [(18, 23)]
    right = opening + [(12, 23)]
    mapped = list(replay(left, rename=exchange))
    actual = list(replay(right))
    assert mapped[6] != actual[6] and mapped[7:] == actual[7:]
    assert [menu(actual[i]) for i in (6, 7)] == [496, 562]
    for side, pairs, watch, expected in [('L', left, 19, 630), ('R', right, 13, 562)]:
        history = list(replay(pairs))
        without = list(replay(pairs, omit=7))
        assert offered(history[6], (7, 24)) and not offered(history[7], (7, 24))
        for i, j in product((watch, watch+1), (24, 25, 26)):
            assert offered(history[7], (i, j)) and not offered(history[8], (i, j))
            assert offered(without[7], (i, j))
            assert offered(without[8], (i, j)) == (side == 'L')
        counts = menu(history[8]), menu(without[8])
        assert counts == (632, expected)
        print(f"{side}: legal pairs after 8 = {counts[0]}, omitting 7 = {counts[1]}")


def longer():
    left = [(1,2), (3,9), (4,10), (5,11), (6,12), (7,8), (39,40), (41,42),
            (45,46), (57,58), (63,64), (69,70), (71,51), (65,47), (66,59),
            (87,88), (89,90), (91,92), (99,100), (101,102), (117,118),
            (103,119), (129,135), (123,120), (105,106), (111,112), (113,114),
            (159,160), (171,172), (177,178), (183,184), (60,153), (185,165)]
    exchange = swap(47, 59, 4)
    right = left[:13] + [tuple(map(exchange, p)) for p in left[13:]]
    mapped = list(replay(left, rename=exchange))
    actual = list(replay(right))
    assert mapped[12] != actual[12] and mapped[13:] == actual[13:]
    print("Matched from 13 through 33 under one exchange, which fails at 12.")
    for pairs, side, watched in [(left, 'L', 61), (right, 'R', 49)]:
        tests = {13: (43,77), 15: (67,52), 32: (watched,53), 33: (115,191)}
        for omit, expected in [(None, '0000'), (13, '1100' if side == 'L' else '1110'),
                               (15, '0110'), (32, '0011')]:
            run = list(replay(pairs, omit))
            assert all(offered(run[k-1], pair) for k, pair in tests.items())
            flags = ''.join(str(int(offered(run[k], pair))) for k, pair in tests.items())
            assert flags == expected
            print(f"{side}: omit {str(omit):>4}, meetings after 13,15,32,33 = {flags}")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run Python without -O so the certificate checks are enabled.")
    first_birth()
    small()
    longer()
