"""Exact finite witnesses for What the Present Remembers. Python 3.9+, no packages."""
from argparse import ArgumentParser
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
    """Construct an ordered diagram from a small table by weight."""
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


class UnavailableInputs(AssertionError):
    def __init__(self, slot, names):
        self.slot = slot
        self.names = tuple(sorted(names))
        super().__init__(f"birth {slot} needs unavailable names {self.names}")


def replay(pairs, omit=None, rename=None, *, starts=None):
    names = set(range(1, 9))
    issued = names.copy()
    h = table(sorted(names), forbidden)
    assert starts is None or len(starts) == len(pairs)
    yield frozenset(names), h
    for k, inputs in enumerate(pairs, 1):
        first = 6*k + 3 if starts is None else starts[k-1]
        fresh = tuple(range(first, first + 6))
        if rename:
            inputs = tuple(map(rename, inputs))
            fresh = tuple(map(rename, fresh))
        # Reserve even the names of the omitted receipt so later births keep their slots.
        assert len(set(fresh)) == 6 and issued.isdisjoint(fresh)
        issued.update(fresh)
        if k != omit:
            missing = set(inputs) - names
            if missing:
                raise UnavailableInputs(k, missing)
            assert len(set(inputs)) == 2
            assert offered((names, h), inputs), f"refused inputs at birth {k}"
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


def prepared_histories():
    opening = [(1, 2), (3, 9), (4, 10), (5, 11), (6, 7), (33, 34), (35, 36), (37, 38),
               (39, 40), (41, 42), (57, 58), (43, 59), (69, 75), (52, 53), (63, 60)]
    finish = [(105, 106), (107, 108), (117, 123), (109, 118), (54, 55), (87, 141)]
    return {
        "A": opening + [(70, 76), (64, 65), (71, 77)] + finish,
        "B": opening + [(64, 76), (70, 71), (65, 77)] + finish,
    }


def surviving_losses(before, after):
    survivors = sorted(before[0] & after[0])
    return {pair for pair in combinations(survivors, 2)
            if offered(before, pair) and not offered(after, pair)}


def missing_projection(root, keep):
    """Project the missing words onto the named distinctions."""
    @cache
    def project(h):
        if h <= 1:
            return h
        name, low, high = nodes[h]
        a, b = project(low), project(high)
        return node(name, a, b) if name in keep else combine(True, a, b)

    return project(root)


def prepared_factor(state, four, six):
    names, missing = state
    ten = frozenset(four + six)
    assert ten <= names
    local = missing_projection(missing, ten)
    outside = missing_projection(missing, names - ten)
    assert combine(False, local, outside) == missing
    mixed_four = table(sorted(four), lambda w: 0 < w < 4)
    mixed_six = table(sorted(six), lambda w: 0 < w < 6)
    odd = table(sorted(ten), lambda w: w % 2 == 1)
    assert local == combine(False, combine(False, mixed_four, mixed_six), odd)
    return ten, local


def prepared_receipt_control(pairs, watched):
    # Insert a payment on the birth-15 receipt before the last birth.
    # Keep the last birth's original output names 147 through 152.
    changed = pairs[:-1] + [(93, 94), pairs[-1]]
    starts = list(range(9, 147, 6)) + [153, 147]
    actual = list(replay(changed, starts=starts))
    assert offered(actual[-2], watched) and not offered(actual[-1], watched)
    try:
        list(replay(changed, omit=15, starts=starts))
    except UnavailableInputs as error:
        assert (error.slot, error.names) == (24, (93, 94))
    else:
        raise AssertionError("the payment on the omitted receipt should be unavailable")


def prepared_singles_control():
    opening = [(1, 2), (9, 3), (10, 4), (5, 15), (11, 6)]
    tail = [(39, 40), (41, 42), (51, 57)]
    starts = [9, 15, 21, 27, 33]
    histories = [
        ("three", opening + [(12, 13)] + tail, starts + [39, 51, 57, 63]),
        ("four", opening + [(12, 21), (13, 14)] + tail, starts + [45, 39, 51, 57, 63]),
    ]
    whole, local = [], []
    for label, pairs, slots in histories:
        actual = list(replay(pairs, starts=slots))
        omitted = list(replay(pairs, omit=5, starts=slots))
        assert offered(actual[4], (7, 14)) and not offered(actual[5], (7, 14))
        whole.append(actual[-3])
        local.append(prepared_factor(actual[-3], (41, 42, 43, 44), tuple(range(51, 57))))
        losses = surviving_losses(actual[-2], actual[-1])
        assert len(losses) == 20 and (43, 52) in losses
        assert all(offered(omitted[-2], pair) for pair in losses)
        after = {pair for pair in losses if offered(omitted[-1], pair)}
        assert after == (losses if label == "three" else set())
        print(f"With {label} singles and birth 5 omitted, {len(after)} of 20 losses are restored after the probe.")
    assert local[0] == local[1] and whole[0][0] != whole[1][0]
    print("Three and four singles agree on the local ten. Their whole rosters differ.")


def prepared():
    histories = prepared_histories()
    actual = {label: list(replay(pairs)) for label, pairs in histories.items()}
    a, b = actual["A"], actual["B"]
    assert a[:16] == b[:16] and a[18][0] == b[18][0] and a[18][1] != b[18][1]
    assert len(a[22][0]) == 96 and a[22:] == b[22:]
    print("Prepared A and B have the same whole present on the same 96 names at birth 22.")

    # The inputs of the birth-17 double come from one earlier producer.
    # A uses a producer of a birth-15 input. B uses a different producer.
    for label, pairs in histories.items():
        suppliers_15 = {(name - 3)//6 for name in pairs[14]}
        suppliers_17 = {(name - 3)//6 for name in pairs[16]}
        assert len(suppliers_17) == 1 and bool(suppliers_15 & suppliers_17) == (label == "A")

    four, six = (51, 54, 55, 56), tuple(range(87, 93))
    ten = prepared_factor(a[22], four, six)
    assert prepared_factor(a[15], four, six) == ten
    expected = set(product((51, 56), tuple(range(88, 93)) + tuple(range(142, 147))))
    lost = surviving_losses(a[23], a[24])
    assert lost == expected and len(lost) == 20
    watched = (51, 88)
    for label, pairs in histories.items():
        run = actual[label]
        omitted = list(replay(pairs, omit=15))
        assert offered(run[14], (45, 51)) and not offered(run[15], (45, 51))
        receipt = set(range(93, 99))
        assert receipt <= run[24][0] and offered(run[24], (93, 94))
        assert omitted[14] == run[14]
        for slot in (23, 24):
            assert omitted[slot][0] == (run[slot][0] - receipt) | set(pairs[14])
        before = {pair for pair in lost if offered(omitted[23], pair)}
        after = {pair for pair in lost if offered(omitted[24], pair)}
        assert before == lost and after == (lost if label == "A" else set())
        print(f"With birth 15 omitted in prepared {label}, {len(before)} of the 20 lost meetings are offered "
              f"before birth 24 and {len(after)} afterward.")
        prepared_receipt_control(pairs, watched)
    print("The receipt-spend control stops the omission at birth 24 on missing names 93 and 94 in both histories.")

    for inputs in combinations(sorted(ten[0]), 2):
        fresh = set(range(7900, 7906))
        assert offered(ten, inputs)
        after = (ten[0].difference(inputs) | fresh, birth(ten[1], inputs, fresh))
        assert after[1] and not surviving_losses(ten, after)
    print("Each of the 45 first payments of the independent ten preserves its surviving meetings.")
    prepared_singles_control()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run Python without -O so the certificate checks are enabled.")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--prepared-only", action="store_true", help="check the prepared-ten example and its controls")
    options = parser.parse_args()
    if not options.prepared_only:
        first_birth()
        small()
        longer()
    prepared()
