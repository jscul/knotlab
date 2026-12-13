"""Independent missing-word control. Bit positions keep their physical indices."""
from itertools import combinations
from fractions import Fraction as F
import sys


def trials(X, names):
    return {pair for pair in combinations(names, 2)
            if any((w ^ (1 << pair[0]) ^ (1 << pair[1])) in X for w in X)}


def advance(X, pair, start):
    mask = sum(1 << i for i in pair)
    tails = [set(), set()]
    for old in X:
        if old ^ mask in X:
            tails[1 ^ ((old & mask).bit_count() % 2)].add(old & ~mask)
    return {tail | (fresh << start) for fresh in range(1, 63)
            for tail in tails[fresh.bit_count() % 2]}


def partitions(q, case):
    Q, A = list(range(6)), list(range(6, 12))
    X = {w for w in range(1, 63) if w.bit_count() % 2 == q}
    assert len(trials(X, Q)) == 15
    X = advance(X, (0, 1), 6)
    assert len(trials(X, Q[2:] + A)) == 45
    step = [(2, 3), (6, 7), (2, 6)][case]
    living = [i for i in range(2, 18) if i not in step]
    X = advance(X, step, 12)
    assert len(trials(X, living)) == 91
    # Every pair of real positions, grouped only for identical surviving roles.
    forms = {}
    for pair in combinations(living, 2):
        key = ''.join('QAB'[i // 6] for i in pair)
        forms.setdefault(key, []).append(pair)
    losing = {}
    for role, pairs in forms.items():
        pay = pairs[0]
        remain = [i for i in living if i not in pay]
        Y = advance(X, pay, 18)
        assert Y
        refused = set(combinations(remain, 2)) - trials(Y, remain)
        if refused:
            losing[role] = (len(pairs), len(refused))
    return losing


def main():
    outcomes = []
    for case in range(1 if '--pilot' in sys.argv else 3):
        both = [partitions(q, case) for q in range(2)]
        print(case, both)
        assert not both[1]
        outcomes.append(sum(cnt for cnt, _ in both[0].values()))
    if len(outcomes) < 3:
        return
    assert outcomes == [60, 0, 33]
    weights = [6, 15, 24]
    share = F(sum(n * v for n, v in zip(weights, outcomes)), 45*91)
    assert share == F(128, 455)
    half, four = F(1, 2), F(2, 5)
    next_action = F(18, 24)
    hazards = [60+31*next_action, 6*next_action+40*half+45*four,
               3*next_action+33+55*half]
    terminal = F(7, 32) * sum(n*v for n, v in zip(weights, hazards)) / (45*91)
    assert terminal == F(881, 6240)
    print("third share", share, "upper price", terminal)


if __name__ == "__main__":
    main()
