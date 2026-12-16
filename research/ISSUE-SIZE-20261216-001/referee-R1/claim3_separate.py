"""Claim 3: exhibit a finite continuation from the protected cut (1,2),(3,4),(5,11) at q=6
that the even start pays and the odd start refuses, built by the recipe the records give
(four.md: pair off odd-sized tracked groups and cross them; then a simultaneous free-class
test on all tracked groups; products.md: a free group of size n costs n-1 payments: spend
two of its names, put the rest and one fresh slot in the next free group)."""
import random
import sys
import mdd
from claim3 import cut


def free_test(groups_names, st_next_name):
    """yield payments implementing free-class tests on the given name groups in order;
    st_next_name: first name of the next issue (issues are consecutive blocks of 6)"""
    nxt = st_next_name
    seq = []
    for G in groups_names:
        F = list(G)
        while len(F) > 2:
            x, y = F[0], F[1]
            seq.append((x, y))
            F = F[2:] + [nxt]          # one slot of the issue just made
            nxt += 6
        seq.append((F[0], F[1]))
        nxt += 6
    return seq


def check_from(se, so, tracked, label):
    # pair off odd-sized tracked groups and cross each pair once
    seq = []
    odd = [g for g in tracked if se.size(g) % 2]
    nxt = se.nxt
    names = {g: list(se.groups[g]) for g in tracked}
    final_groups = []
    for a, b in zip(odd[::2], odd[1::2]):
        seq.append((names[a][0], names[b][0]))
        names[a] = names[a][1:]
        names[b] = names[b][1:]
        final_groups.append(list(range(nxt, nxt + 6)))
        nxt += 6
    groups = [names[g] for g in tracked] + final_groups
    assert all(len(G) % 2 == 0 for G in groups)
    seq += free_test(groups, nxt)
    a, b = se, so
    for k, (x, y) in enumerate(seq):
        le, lo = a.legal(x, y), b.legal(x, y)
        if not le:
            return f'{label}: even refuses step {k + 1} {(x, y)} (recipe not legal on even)'
        if not lo:
            return (f'{label}: continuation of {len(seq)} payments; even pays every step; '
                    f'odd refuses at step {k + 1} {(x, y)}; sequence {seq[:k + 1]}')
        a, b = a.pay(x, y), b.pay(x, y)
    return f'{label}: odd paid the whole sequence (no separation)'


if __name__ == '__main__':
    mg = mdd.M()
    se, _ = cut(mg, 0)
    so, _ = cut(mg, 1)
    tracked = sorted(se.groups)
    print(check_from(se, so, tracked, 'protected cut after (1,2),(3,4),(5,11)'))
    # also from later cuts reached by tracked-tracked crosses (z stays empty)
    rng = random.Random(3)
    for r in range(3):
        a, b = se, so
        tr = list(tracked)
        for k in range(4):
            g1, g2 = rng.sample([g for g in tr if a.size(g) >= 3], 2)
            x, y = a.groups[g1][0], b.groups[g2][0]
            U = a.gid
            a, b = a.pay(x, y), b.pay(x, y)
            tr = [g for g in tr if g in a.groups and a.size(g) >= 3] + [U]
            # shortened pairs leave the part; they are not tracked
        print(check_from(a, b, sorted(tr), f'cut after 4 further random crosses (run {r})'))
