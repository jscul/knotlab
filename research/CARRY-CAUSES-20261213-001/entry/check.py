"""Small Boolean checks of the two physical operations used in the construction."""

from itertools import product


def orientations(total):
    return ((0, total), (1, 1 ^ total))


def admitted(old, total):
    return (sum(old) % 2 == total) and (0 < sum(old) < len(old))


def triple(total, receipts):
    for pairs in product(*(orientations(1 ^ r) for r in receipts)):
        if not admitted(sum(pairs, ()), total):
            return False
    return True


def prefilter(total, p1, p2, i_tail, j_tail, n):
    # The two five-letter tails and the fresh six are mixed.
    for i1, j1 in orientations(1 ^ n):
        for a in orientations(1 ^ i1 ^ i_tail):
            for b in orientations(1 ^ j1 ^ j_tail):
                if not admitted((*a, *b, p1, p2), total):
                    return False
    return True


def main():
    for s in (0, 1):
        for ports in product((0, 1), repeat=3):
            assert triple(s, ports) == (sum(ports) % 2 == (1 ^ s) and min(ports) == 0)
        children = {(a,b) for a,b in product((0,1),repeat=2) if triple(s,(1,a,b))}
        assert children == ({(0,0)} if not s else {(0,1),(1,0)})

    for s, p1, p2, i, j, n in product((0,1), repeat=6):
        expected = (s == 1 or p1 != p2) and (p1 ^ p2 ^ i ^ j ^ n) == (1 ^ s)
        assert prefilter(s,p1,p2,i,j,n) == expected

    # The old P1 is fixed on omitting the first final service. The second
    # instead toggles P2 and one J name. Each alone requires the old parity odd.
    for s, old, i, j, n, w in product((0,1), repeat=6):
        first = all(prefilter(s,p1,old,i ^ t,j,n) for p1,t in orientations(1 ^ w))
        other = all(prefilter(s,old,p2,i,j ^ t,n) for p2,t in orientations(1 ^ w))
        expected = s == 1 and (old ^ i ^ j ^ n ^ w) == 1
        assert first == other == expected

    print("Checked the eight retained port vectors at each entrance, all 64 three-step rows, and both alternative fourth services on 64 settings.")


if __name__ == "__main__":
    main()
