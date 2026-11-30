"""Rebuild the finite odds from the nine amplitudes, retaining the other named words."""

import argparse
import itertools
import json
import resource
import time
from collections import defaultdict
from pathlib import Path

import sympy as sp


Q = sp.Rational
WORDS = ((1, 1), (0, 1), (1, 0))
OUTPUTS = tuple(itertools.product((0, 1), repeat=2))
KERNELS = {
    "mixed_01": [0, 1, 0, 0],
    "equal": [1, 0, 0, 1],
    "next_11_left": [Q(1, 3), Q(1, 3), 0, 0],
    "next_11_right": [Q(1, 3), 0, Q(1, 3), 0],
    "pooled_roots": [Q(1, 3), Q(1, 6), Q(1, 6), 0],
    "disconnected": [Q(2, 7)] * 4,
}


def next_receiver(root, accepts):
    kernel = []
    for y in OUTPUTS:
        fresh = [word for word in OUTPUTS if len(set((y[root], *word))) > 1]
        kernel.append(Q(sum(accepts(word) for word in fresh), len(fresh)))
    return kernel


def source(phase):
    return {
        (a, b): (phase if a[0] != a[1] else 1)
        * (2 if a == b == (1, 1) else 1) / sp.sqrt(12)
        for a, b in itertools.product(WORDS, repeat=2)
    }


def squared(value):
    return sp.expand_complex(value * sp.conjugate(value)).simplify()


def input_density(psi):
    block = sp.zeros(2)
    for (a, b), x in psi.items():
        for (c, d), y in psi.items():
            if b == d and a[1] == c[1]:
                block[a[0], c[0]] += x * sp.conjugate(y)
    return block.applyfunc(sp.simplify)


def transfer(phase):
    return sp.Matrix([[0, 1], [phase, 1], [phase, -1], [phase, 0]]) / sp.sqrt(3)


def born_words(psi, lift, tag_overlap=1, keep_whole_word=False):
    # t0=(1,0), t1=(conjugate(gamma),sqrt(1-|gamma|^2)).
    tags = ((1, 0), (sp.conjugate(tag_overlap), sp.sqrt(1 - squared(tag_overlap))))
    destinations = defaultdict(int)
    for (a, b), amp in psi.items():
        incoming, unused = a
        for y in range(len(OUTPUTS)):
            for t, weight in enumerate(tags[incoming]):
                # The partner's word and the other sibling bit are always retained.
                old_record = (a, b) if keep_whole_word else None
                key = (y, t, unused, b, old_record)
                destinations[key] += amp * lift[y, incoming] * weight
    out = [sum(squared(amp) for dest, amp in destinations.items() if dest[0] == y)
           for y in range(len(OUTPUTS))]
    assert sum(out) == 1
    return sp.Matrix(out)


def cross_effects(z):
    singleton = ((0, Q(1, 3)), (Q(1, 3), Q(1, 3)), (Q(1, 3), Q(1, 3)), (Q(1, 3), 0))
    effects = [sp.Matrix([[p, sp.conjugate(c)], [c, q]])
               for (p, q), c in zip(singleton, [0, z, -z, 0])]
    assert sum(effects, sp.zeros(2)) == sp.eye(2)
    assert all(sp.simplify(e.det()) >= 0 for e in effects)
    return effects


def check_case(phase, lift_phase, gamma):
    psi = source(phase)
    rho = input_density(psi)
    assert rho == sp.Matrix([[Q(1, 4), phase/3], [sp.conjugate(phase)/3, Q(3, 4)]])
    lift = transfer(lift_phase)
    assert (lift.H * lift).applyfunc(sp.simplify) == sp.eye(2)
    words = born_words(psi, lift, gamma)
    effects = cross_effects(sp.simplify(gamma * lift_phase / 3))
    via_effects = sp.Matrix([sp.simplify(sp.trace(e * rho)) for e in effects])
    assert words == via_effects
    return words


def check_symmetry():
    raw_swap = sp.eye(4)
    raw_swap.row_swap(1, 2)
    lift = transfer(1)
    signed_swap = sp.diag(-1, 1, 1, 1) * raw_swap
    assert raw_swap * lift != lift
    assert signed_swap**2 == sp.eye(4)
    assert signed_swap * lift == lift * sp.diag(1, -1)
    effects = cross_effects(Q(1, 3))
    for y, swapped in enumerate((0, 2, 1, 3)):
        assert sp.diag(1, -1) * effects[y] * sp.diag(1, -1) == effects[swapped]
    all_positive = lift.applyfunc(abs)
    assert (all_positive.H * all_positive)[0, 1] == Q(2, 3)


def check_selection(words):
    # Admit only word 01 and return a fair ordinary bit on each admitted launch.
    joint_yes = words[1] / 2
    joint_no = words[1] / 2
    reject = 1 - words[1]
    assert joint_yes + joint_no + reject == 1
    if words[1] > 0:
        assert joint_yes / (joint_yes + joint_no) == Q(1, 2)


def full():
    check_symmetry()
    plus, minus = source(1), source(-1)
    assert {w: squared(a) for w, a in plus.items()} == {w: squared(a) for w, a in minus.items()}
    assert sum(sp.conjugate(a) * minus[w] for w, a in plus.items()) == 0
    assert next_receiver(0, lambda w: w == (1, 1)) == KERNELS["next_11_left"]
    assert next_receiver(1, lambda w: w == (1, 1)) == KERNELS["next_11_right"]
    assert next_receiver(0, lambda w: w[0] == w[1]) == [Q(1, 3)] * 4
    bit_kernel = next_receiver(0, lambda w: w[0])
    output = {}
    for name, lift_phase, gamma in [("real", sp.S.One, sp.S.One),
                                    ("quarter", sp.I, sp.S.One),
                                    ("complex_partial_tag", (3+4*sp.I)/5, (1+sp.I)/2),
                                    ("full_input_tag", sp.S.One, sp.S.Zero)]:
        rows = {}
        for phase in (sp.S.One, -sp.S.One, sp.I, -sp.I):
            words = check_case(phase, lift_phase, gamma)
            rows[str(phase)] = {k: sp.simplify(sp.Matrix(values).dot(words))
                                for k, values in KERNELS.items()}
            rows[str(phase)]["next_fresh_bit_left"] = sp.Matrix(bit_kernel).dot(words)
            check_selection(words)
        output[name] = {p: {k: str(v) for k, v in row.items()} for p, row in rows.items()}
        if name == "real":
            assert rows["1"]["mixed_01"] == Q(5, 9) and rows["-1"]["mixed_01"] == Q(1, 9)
            assert rows["1"]["next_11_left"] == Q(29, 108) and rows["-1"]["next_11_left"] == Q(13, 108)
            assert rows["1"]["next_11_right"] == rows["-1"]["next_11_left"]
            assert rows["1"]["next_fresh_bit_left"] == Q(65, 108)
            assert rows["-1"]["next_fresh_bit_left"] == Q(49, 108)
            assert rows["1"]["equal"] == rows["-1"]["equal"] == Q(1, 3)
            assert rows["1"]["pooled_roots"] == rows["-1"]["pooled_roots"] == Q(7, 36)
        if name in ("quarter", "full_input_tag"):
            assert rows["1"] == rows["-1"]
        assert rows["1"]["disconnected"] == rows["-1"]["disconnected"] == Q(2, 7)
    full_tag = [born_words(source(p), transfer(1), keep_whole_word=True)
                for p in (sp.S.One, -sp.S.One)]
    assert full_tag[0] == full_tag[1] == sp.Matrix([Q(1, 4), Q(1, 3), Q(1, 3), Q(1, 12)])
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    cap = 512 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    start = time.perf_counter()
    result = list(map(str, check_case(sp.S.One, sp.S.One, sp.S.One))) if args.pilot else full()
    seconds = time.perf_counter() - start
    kernel_status = Path("/proc/self/status").read_text().splitlines()
    own_peak = next(int(line.split()[1]) for line in kernel_status if line.startswith("VmHWM:"))
    print(json.dumps({"checks": result, "seconds": seconds, "peak_kib": own_peak}, indent=2))
