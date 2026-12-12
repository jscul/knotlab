"""Check every type of two-name flip at a fixed original exterior of each parity."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations_with_replacement, product
from math import comb
from pathlib import Path


path = Path(__file__).resolve().parents[2] / "UNANNOUNCED-BIRTH-20261212-001/review/check.py"
spec = spec_from_file_location("backward_weights", path)
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
start = ({(w,): 1 << (w % 2) if 0 < w < 6 else 0 for w in range(7)}, (6,))


def offered(rows, sizes, a, b, q):
    for w, mask in rows.items():
        if not mask & (1 << q):
            continue
        for u, v in product((0, 1), repeat=2):
            if a == b:
                if u + v > w[a] or 2 - u - v > sizes[a] - w[a]:
                    continue
            elif any(val > w[i] or 1 - val > sizes[i] - w[i] for i, val in ((a, u), (b, v))):
                continue
            changed = list(w)
            changed[a] += 1 - 2 * u
            changed[b] += 1 - 2 * v
            if rows[tuple(changed)] & (1 << q):
                return True
    return False


def counts(state):
    rows, sizes = state
    answer = [0, 0]
    for a, b in combinations_with_replacement(range(len(sizes)), 2):
        n = comb(sizes[a], 2) if a == b else sizes[a] * sizes[b]
        if n:
            for q in (0, 1):
                if offered(rows, sizes, a, b, q):
                    answer[q] += n
    return tuple(answer)


def step(state, a, b):
    return previous.write(*state, a, b)


def carrier(state, i):
    rows, _ = state
    for q, expected in ((0, {2, 4}), (1, {1, 2, 3, 4, 5})):
        assert {w[i] for w, mask in rows.items() if mask & (1 << q)} == expected


def main(pilot):
    first = step(start, 0, 0)
    prefix = step(first, 0, 1)
    assert counts(start) == (15, 15) and counts(first) == (45, 45)
    assert counts(prefix) == (91, 91)
    if pilot:
        return
    split = step(prefix, 0, 2)
    terminal = step(split, 0, 0)
    assert counts(split) == (121, 153) and counts(terminal) == (135, 231)
    carrier(terminal, 4)
    second = step(first, 0, 0)
    one_cross = step(second, 0, 1)
    assert counts(second) == (91, 91) and counts(one_cross) == (81, 153)
    carrier(one_cross, 2)
    third = step(second, 0, 0)
    rows, _ = third
    patterns = [{tuple(x % 2 for x in w[1:]) for w, m in rows.items() if m & (1 << q)} for q in (0, 1)]
    assert patterns == [{p for p in product((0, 1), repeat=3) if sum(p) == 1},
                        {p for p in product((0, 1), repeat=3) if sum(p) % 2 == 0}]
    both = step(third, 1, 2)
    assert counts(third) == (153, 153) and counts(both) == (135, 231)
    carrier(both, 3)
    print("repeated block", counts(prefix), counts(split), counts(terminal))
    print("early second double", counts(second), counts(one_cross))
    print("three doubles", counts(third), counts(both))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    main(parser.parse_args().pilot)
