"""Reconstruct the selected width-twenty lower comparisons over rationals."""

import json
from fractions import Fraction as F
from math import comb
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_tables(name):
    data = json.loads((ROOT / "sizes" / name).read_text())
    return {(s, active): rows for s, active, rows in data}


def schedules():
    claims = json.loads((ROOT / "checks" / "obstruction.json").read_text())
    prices = claims["integer"]
    tests = claims["tests"]
    assert len(tests) == 32 and set(tests) == set(prices) and min(prices.values()) > 0
    all_rows = read_tables("through20.json")
    special = read_tables("intact20.json")
    checks = {}
    for name, test in tests.items():
        s = int(name[1:])
        internal = name[0] in "VR"
        if test[0] == "row":
            group = (s, int(internal))
            row = all_rows[group][test[1]]
            assert (row in special[group]) == (name[0] in "FR")
            checks[name] = row
    return prices, tests, checks


def one_row(name, test, row, x):
    s = int(name[1:])
    internal = name[0] in "VR"

    def amount(size, active, intact=False):
        if active and size <= 8:
            return F(0)
        if intact:
            key = ("R" if active else "F") + str(size)
            if key in x:
                return x[key]
        return x[("V" if active else "U") + str(size)]

    if test[0] == "ordinary":
        assert test[1] == ("R" if internal else "F") + str(s)
        return x[test[1]]
    if test[0] != "row":
        parts = test[1]
        assert sum(parts) == s+4 and s in (2, 4, 22, 24)
        assert min(parts) >= 2 and all(q % 2 == 0 for q in parts)
        if not internal:
            assert test[0] == "exterior" and max(parts) >= 6
            return F(s, s+8) * sum(amount(q, False) for q in parts)
        assert test[0] == "internal" and test[2] in parts and test[2] >= 8
        marked = parts.index(test[2])
        return F(comb(s-6, 2), comb(s, 2)) * sum(
            amount(q, i == marked) for i, q in enumerate(parts)
        )

    total = F(0)
    assert sum(n for _, n in row) == comb(s - 6*internal, 2)
    for (loss, old, new, external), n in row:
        assert bool(old) == internal and old+new+sum(external) == s+4
        parts = tuple(q for q in [old, new, *external] if q)
        old_i = 0 if old else None
        new_i = (1 if old else 0) if new else 0
        common = list(parts)
        if old_i is not None:
            common[old_i] -= 6
        common[new_i] -= 6
        assert min(common) >= 0 and loss == (sum(q > 0 for q in common) >= 2)

        if old != 6:
            total += n * sum(amount(q, i == old_i, i == new_i) for i, q in enumerate(parts))
        current = parts[new_i]
        if loss and current != 6:
            for i, q in enumerate(parts):
                cost = amount(q, i == new_i, i == old_i)
                if i != new_i and current > 8:
                    touch = 12 - F(30, current-1)
                    cost *= (q + current + 8 - touch) / (q + current)
                total += n * cost
    denominator = comb(s, 2)
    return total / denominator * (1 if internal else F(s, s+8))


def main():
    x, tests, rows = schedules()
    # Evaluate the operators at exact rational basis vectors, including the zeros.
    matrix = {}
    for name, test in tests.items():
        m = {
            k: one_row(name, test, rows.get(name), {key: F(key == k) for key in x})
            for k in x
        }
        assert min(m.values()) >= 0
        matrix[name] = m
    ratios = {
        name: sum(a*x[key] for key, a in m.items()) / x[name]
        for name, m in matrix.items()
    }
    assert min(ratios.values()) > F(1027, 1000)
    # Every one of the 32 entries depends by positive coefficients on every other.
    for start in x:
        seen = {start}
        pending = [start]
        while pending:
            current = pending.pop()
            for k, positive in matrix[current].items():
                if positive > 0 and k not in seen:
                    seen.add(k)
                    pending.append(k)
        assert seen == set(x)
    print("minimum", min(ratios, key=ratios.get), min(ratios.values()))
    for k in ("U2", "U4", "U22", "U24", "V22", "V24", "U16", "V14", "F14", "R12", "U20", "R20"):
        print(k, ratios[k])


if __name__ == "__main__":
    main()
