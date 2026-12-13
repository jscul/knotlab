"""Check the nine-six comparison using the physical allowed-word relation."""

import argparse
import importlib.util
from fractions import Fraction
from itertools import combinations
from pathlib import Path


REFERENCE = Path(__file__).resolve().parents[2] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("comparison_physical_reference", REFERENCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def predicted_survival(age):
    z = Fraction(16, 15)
    f = Fraction(1)
    for _ in range(age):
        f *= (2 + 1 / z) / 3
        z += 1 / (3 * z)
    z_next = z + 1 / (3 * z)
    f_next = f * (2 + 1 / z) / 3
    near = 2 * f**2 / (3 * z) * (2 + (1 + z) / z_next) / 3
    far = 2 * f_next**2 / (3 * z_next)
    return near, far


def check(age, whole):
    state, _ = R.opening()
    groups = [R.ROOT]
    next_name = 1000
    for _ in range(age + 2):
        children = []
        for group in groups:
            for pair in zip(group[::2], group[1::2]):
                birth = R.step("double", pair, next_name)
                next_name += 6
                state, _ = R.write(state, birth)
                children.append(birth.output)
        groups = children
    stride = 3**age
    a1, a2, b1, b2, c1 = (groups[i * stride][0] for i in (0, 1, 3, 4, 6))
    diagram, missing = R.missing_diagram(state)
    denominator = diagram.count(missing, state.live)
    near, far = predicted_survival(age)
    for pair, survival in (((b1, b2), near), ((b1, c1), far)):
        d, u = R.FIRST.count_pair(diagram, missing, state.live, denominator, *pair)
        assert u == Fraction(1, 2) and d == (1 - survival) / 2
        assert d < Fraction(1, 2)
    for target, expected in ((b2, True), (c1, False)):
        requests = (R.step("first", (a1, b1), next_name),
                    R.step("second", (a2, target), next_name + 6))
        for first, second in (requests, requests[::-1]):
            after_first, _ = R.write(state, first)
            after_second, _ = R.attempt(after_first, second)
            assert (after_second is not None) == expected
    print(f"age={age} names={len(state.live)} h_near={near} h_far={far} joint=[True,False]")
    if whole:
        matrix, _ = R.FIRST.measurements(state)
        correspondence = {i: i for i in state.live}
        for j in range(stride):
            for left, right in zip(groups[4 * stride + j], groups[6 * stride + j]):
                correspondence[left], correspondence[right] = right, left
        compared = changed = 0
        for i, j in combinations(state.live, 2):
            d, u = matrix.value(i, j)
            other_d, other_u = matrix.value(correspondence[i], correspondence[j])
            assert u == other_u
            assert (d < Fraction(1, 2)) == (other_d < Fraction(1, 2))
            if d != other_d:
                assert {1 - 2 * d, 1 - 2 * other_d} == {near, far}
                changed += 1
            compared += 1
        assert changed > 0
        print(f"all_pairs={compared} changed_d={changed} changed_u=0 changed_single_offers=0")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("age", type=int, choices=(0, 1))
    parser.add_argument("--whole", action="store_true")
    args = parser.parse_args()
    check(args.age, args.whole)
