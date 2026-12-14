"""Check a whole fourteen from the two input parities, using literal doubles."""


def parity(word):
    return word.bit_count() % 2


def lift(table, names, x, y, fresh):
    surviving = [p for p, name in enumerate(names) if name not in (x, y)]
    sx, sy = (1 << names.index(name) for name in (x, y))
    size = 1 << len(surviving)
    result = bytearray(64 * size)
    for current in range(size):
        old = sum(((current >> j) & 1) << p for j, p in enumerate(surviving))
        for word in range(1, 63):
            if parity(word):
                allowed = table[old] and table[old | sx | sy]
            else:
                allowed = table[old | sx] and table[old | sy]
            result[current + size * word] = allowed
    return result, [names[p] for p in surviving] + [fresh + str(i) for i in range(6)]


def meet(table, names, x, y):
    change = (1 << names.index(x)) | (1 << names.index(y))
    return any(value and table[word ^ change] for word, value in enumerate(table))


def check(q):
    names = ['Q' + str(i) for i in range(6)]
    table = bytearray(0 < w < 63 and parity(w) == q for w in range(64))
    for x, y, fresh in [('Q0', 'Q1', 'A'), ('Q2', 'Q3', 'B')]:
        table, names = lift(table, names, x, y, fresh)
    for w, value in enumerate(table):
        p, a, b = w & 3, (w >> 2) & 63, w >> 8
        guard = p in (1, 2) or not parity(a) or not parity(b)
        assert value == (0 < a < 63 and 0 < b < 63 and parity(w) == q and guard)
    assert meet(table, names, 'Q4', 'A1')
    table, names = lift(table, names, 'A0', 'B0', 'F')
    for w, value in enumerate(table):
        p, a, b, f = w & 3, (w >> 2) & 31, (w >> 7) & 31, w >> 12
        mixed = 0 < a < 31 and 0 < b < 31 and 0 < f < 63
        assert value == (mixed and parity(w) == 1 - q and (q == 1 or p in (1, 2)))
    assert meet(table, names, 'Q4', 'A1') == bool(q)
    return sum(table)


if __name__ == '__main__':
    print('postpayment missing words at input parity zero and one:', check(0), check(1))
