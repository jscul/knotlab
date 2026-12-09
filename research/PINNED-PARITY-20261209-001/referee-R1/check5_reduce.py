"""Referee R1, check 5: pinned.py's analyse() groups names by reduce(1 << i, basis), a leading-bit-only reduction against
a basis that insert() does not keep fully reduced. That remainder is not canonical on cosets, so two tied names can land
in different groups. This re-states the grouping step of analyse() (lines 154-167 of pinned.py, retyped here, not
imported) and runs it on a four-name example where name 3 and name 2 are tied and name 0 is forced.
Run: .venv/bin/python -B research/PINNED-PARITY-20261209-001/referee-R1/check5_reduce.py
"""


def reduce(v, basis):
    while v:
        p = v.bit_length() - 1
        if p in basis:
            v ^= basis[p]
        else:
            return v
    return 0


def insert(v, basis):
    v = reduce(v, basis)
    if v:
        basis[v.bit_length() - 1] = v
        return True
    return False


def grouping(V, n):
    basis = {}
    for v in V:
        insert(v, basis)
    rep = [reduce(1 << i, basis) for i in range(n)]
    single = [i for i in range(n) if rep[i] == 0]
    groups = {}
    for i in range(n):
        if rep[i]:
            groups.setdefault(rep[i], []).append(i)
    dimW = len(single) + sum(len(m) - 1 for m in groups.values())
    return single, list(groups.values()), len(basis), dimW, len(basis) - dimW


if __name__ == '__main__':
    e = [1 << i for i in range(4)]
    for order in ([e[0], e[3] | e[2] | e[0]], [e[3] | e[2] | e[0], e[0]]):
        single, groups, dimV, dimW, extra = grouping(order, 4)
        print('V basis order', [bin(v) for v in order], '-> forced', single, 'groups', groups,
              'dimV', dimV, 'dimW', dimW, 'extra', extra)
    print('Truth: V = span{e0, e2+e3}: name 0 forced, names 2 and 3 tied, dimW = 2, extra = 0.')
