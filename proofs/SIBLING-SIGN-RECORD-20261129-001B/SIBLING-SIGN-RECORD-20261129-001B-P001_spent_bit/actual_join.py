"""Exact two-paid-bit control for the first join of the fixed 001 founder."""

import argparse
import json
from itertools import product

from sympy import I, Matrix, Rational, conjugate, diag, eye, re, zeros


Q = Rational
WORDS = ((1, 1), (0, 1), (1, 0))
PAID = tuple(product(range(2), repeat=2))
HALF = Q(1, 2)


def paid_pair(sign):
    """Columns label both retained second holdings; rows label the two paid bits."""
    amplitudes = zeros(4)
    for first_word, second_word in product(WORDS, repeat=2):
        a, a_old = first_word
        b, b_old = second_word
        coefficient = 2 if first_word == second_word == (1, 1) else 1
        if a != a_old:
            coefficient *= sign
        amplitudes[PAID.index((a, b)), PAID.index((a_old, b_old))] = coefficient
    return amplitudes * amplitudes.H / 12


def effect(z):
    write_one = diag(1, HALF, HALF, 0)
    write_one[1, 2], write_one[2, 1] = z, conjugate(z)
    return write_one


def record_copy(state, place):
    return Matrix(4, 4, lambda r, c: state[r, c] if PAID[r][place] == PAID[c][place] else 0)


def permutation(relabel):
    matrix = zeros(4)
    for col, value in enumerate(PAID):
        matrix[PAID.index(relabel(*value)), col] = 1
    return matrix


def score(observable, states):
    return [(observable * state).trace() for state in states]


def exact_check(pilot):
    states = [paid_pair(sign) for sign in (1, -1)]
    assert all(state.trace() == 1 and state.is_positive_semidefinite for state in states)
    diagonal = [Q(1, 12), Q(1, 6), Q(1, 6), Q(7, 12)]
    assert all(list(state.diagonal()) == diagonal for state in states)
    assert [s[1, 2] for s in states] == [Q(1, 12), -Q(1, 12)]
    base = Q(1, 4)
    assert score(effect(0), states) == [base, base]
    result = {"paid_order": PAID, "paid_probabilities": diagonal,
              "mixed_paid_cross": [s[1, 2] for s in states], "ordinary_write_one": [base, base]}
    if pilot:
        return result

    swap = permutation(lambda a, b: (b, a))
    flip = permutation(lambda a, b: (1 - a, 1 - b))
    cases = {}
    for z in (0, HALF, -HALF, I * HALF, (3 + 4*I) / 10):
        one = effect(z)
        zero = eye(4) - one
        assert one.is_positive_semidefinite and zero.is_positive_semidefinite
        assert list(one.diagonal()) == [1, HALF, HALF, 0]
        rates = score(one, states)
        assert rates == [base + re(z) / 6, base - re(z) / 6]
        assert all(score(one, [record_copy(s, p) for s in states]) == [base, base] for p in (0, 1))
        assert swap.T * one * swap == effect(conjugate(z))
        assert eye(4) - flip.T * one * flip == effect(-conjugate(z))
        cases[str(z)] = rates

    invalid = effect(Q(2, 3))
    assert not invalid.is_positive_semidefinite and not (eye(4) - invalid).is_positive_semidefinite
    forbidden = effect(0)
    forbidden[0, 1] = forbidden[1, 0] = Q(1, 20)
    assert not (eye(4) - forbidden).is_positive_semidefinite
    # With a supplied bit h, complement transports h to 1-h as it flips the written answer.
    flagged = [effect(HALF), effect(-HALF)]
    assert all(swap.T * one * swap == one for one in flagged)
    assert flip.T * flagged[1] * flip == eye(4) - flagged[0]
    assert score(flagged[1], [flip * s * flip.T for s in states]) == [1 - p for p in cases[str(HALF)]]
    result.update({"write_one_by_z": cases, "copy_either_input_at_every_z": [base, base],
                   "complemented_flag_write_one": [1 - p for p in cases[str(HALF)]],
                   "invalid_controls_rejected": ["radius 2/3", "cross entry on deterministic row"]})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(exact_check(args.pilot), indent=2, default=str))
