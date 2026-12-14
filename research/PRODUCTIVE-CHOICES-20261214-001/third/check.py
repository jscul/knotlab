"""Project named knots by their physical incidence. All groups are exchangeable by construction."""

import argparse
from collections import Counter
from itertools import product
import json
from math import comb, prod
from pathlib import Path
import os
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]


def names(prefix, count):
    return tuple(f"{prefix}{i}" for i in range(1, count + 1))


R, A, B, C, F = (names(name, size) for name, size in
                  (("r", 5), ("a", 6), ("b", 6), ("c", 6), ("f", 6)))
SEED = ("x", "y", "z") + R
FIRST = ("x", "y") + A
REUSE = ("x", "z") + B
TWO_REUSES = ("x", "y") + B
INSIDE = A[:2] + C
READER = (R[0], B[0]) + F


class Projection:
    """Enumerate hidden words once. Intersect their exact local acceptance masks."""

    def __init__(self, holders, expose_x=False, constants=True):
        all_names = sorted(set().union(*holders))
        incidence = {a: tuple(i for i, h in enumerate(holders) if a in h)
                     for a in all_names}
        self.visible = [a for a in all_names
                        if len(incidence[a]) == 1 or (expose_x and a == "x")]
        hidden = [a for a in all_names if a not in self.visible]
        counts = Counter(incidence[a] for a in self.visible)
        self.groups = list(counts)
        self.sizes = tuple(counts[g] for g in self.groups)
        self.incidence = incidence
        n = len(holders)
        self.masks = [[0] * 9 for _ in holders]
        self.full = (1 << (1 << len(hidden))) - 1
        for index, row in enumerate(product(range(2), repeat=len(hidden))):
            weight = [0] * n
            for a, bit in zip(hidden, row):
                for i in incidence[a]:
                    weight[i] += bit
            for i, d in enumerate(weight):
                for v in range(9 - d):
                    total = d + v
                    if total % 2 or (constants and total in (0, 8)):
                        self.masks[i][v] |= 1 << index

    def possible(self, counts):
        weight = [0] * len(self.masks)
        for signature, count in zip(self.groups, counts):
            for i in signature:
                weight[i] += count
        mask = self.full
        for table, count in zip(self.masks, weight):
            mask &= table[count]
        return bool(mask)

    def missing_word(self, values):
        assert set(values) == set(self.visible)
        sums = Counter()
        for a, bit in values.items():
            sums[self.incidence[a]] += bit
        return not self.possible([sums[g] for g in self.groups])

    def audit(self):
        holes = set()
        missing = 0
        for counts in product(*(range(size + 1) for size in self.sizes)):
            if not self.possible(counts):
                holes.add(counts)
                missing += prod(comb(s, c) for s, c in zip(self.sizes, counts))
        k2 = all(counts[:i] + (value + 1,) + counts[i+1:] not in holes
                 for counts in holes for i, value in enumerate(counts))
        return dict(names=len(self.visible), grouped_inputs=prod(s+1 for s in self.sizes),
                    missing=missing, K=[missing > 0, k2, missing < (1 << len(self.visible))])

    def nonempty_fibers(self, inside):
        inner = {self.incidence[a] for a in inside}
        assert all((self.incidence[a] in inner) == (a in inside) for a in self.visible)
        fibers = {}
        for counts in product(*(range(size + 1) for size in self.sizes)):
            if not self.possible(counts):
                row = tuple(c for c, g in zip(counts, self.groups) if g in inner)
                outside = tuple(c for c, g in zip(counts, self.groups) if g not in inner)
                fibers.setdefault(row, set()).add(outside)
        return len({frozenset(outside) for outside in fibers.values()})


def knotlab(names_, allowed, trivial_full=False):
    # For a full truth table use a tautological clause. Otherwise exclude each absent row.
    clauses = []
    for row in product(range(2), repeat=len(names_)):
        if not allowed(row):
            clauses.append(" ".join(("~" if b else "") + a for a, b in zip(names_, row)))
    assert bool(clauses) != trivial_full
    cnf = ";".join(clauses) if clauses else f"{names_[0]} ~{names_[0]}"
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
               "--loops", *names_[:-1], "--contact", names_[-1], "--json"]
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools"))
    report = json.loads(subprocess.check_output(command, cwd=ROOT, env=env))
    return [report[key] for key in ("binding", "loss_on_erasure", "coexistence")]


def fill(group, bits):
    return dict(zip(group, bits, strict=True))


def check_responses(before, after, constants):
    labels = ("0000", "1111", "0011", "0001")
    result = {}
    for word in labels:
        inside = fill(A[2:], map(int, word)) | fill(C, (1, 0, 0, 0, 0, 0))
        answers = []
        for k in range(2):
            pins = inside | fill(R[1:], (0, 0, 1, 1)) | fill(B[1:], (k,) * 5)
            if constants:
                assert any(before.missing_word(pins | {"x": x, "r1": r, "b1": b})
                           for x, r, b in product(range(2), repeat=3))
            for p in range(2):
                receipt = fill(F, (1, 1-p, 0, 0, 0, 0))
                if any(after.missing_word(pins | {"x": x} | receipt) for x in range(2)):
                    answers.append((k, p))
        result[word] = answers
    return result


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--pilot", action="store_true")
    pilot = args.parse_args().pilot
    stages = {}
    for label, roster, expose, verdict in [
        ("seed", (SEED,), False, [True, True, True]),
        ("first", (SEED, FIRST), False, [True, True, True]),
        ("one_hidden_reuse", (SEED, FIRST, REUSE), False, [False, True, True]),
        ("two_hidden_reuses", (SEED, FIRST, TWO_REUSES), False, [True, False, True]),
        ("third_exposed", (SEED, FIRST, REUSE), True, [True, True, True]),
        ("closed_set_grown", (SEED, FIRST, REUSE, INSIDE), True, [True, True, True]),
        ("further_payment", (SEED, FIRST, REUSE, INSIDE, READER), True, [True, True, True]),
        ("then_hide_x", (SEED, FIRST, REUSE, INSIDE, READER), False, [False, True, True]),
    ]:
        if pilot and label not in ("seed", "third_exposed"):
            continue
        stages[label] = Projection(roster, expose).audit()
        assert stages[label]["K"] == verdict, label
    checks = {"eight_place_law": knotlab(names("v", 8),
              lambda w: sum(w) % 2 or sum(w) in (0, 8))}
    assert all(checks["eight_place_law"])
    result = {"stages": stages, "knotlab": checks}
    if not pilot:
        early = (SEED, FIRST, REUSE)
        mixed_tails = fill(R[1:], (0, 0, 1, 1)) | fill(A[1:], (1, 0, 0, 0, 0)) | fill(B, (1, 1, 0, 0, 0, 0))
        shown = ("x", "r1", "a1")
        exposed = Projection(early, True)
        checks["three_free_named_bits_at_third_use"] = knotlab(
            shown, lambda bits: not exposed.missing_word(mixed_tails | fill(shown, bits)))
        hidden = Projection(early)
        shown = ("a1", "r1", "b1")
        pins = {v: 0 for v in hidden.visible if v not in shown}
        checks["three_free_named_bits_with_x_hidden"] = knotlab(
            shown, lambda bits: not hidden.missing_word(pins | fill(shown, bits)), True)
        two = Projection((SEED, FIRST, TWO_REUSES))
        shown = ("z", "r1", "b1")
        pins = fill(R[1:], (0, 0, 1, 1)) | fill(A, (1, 1, 0, 0, 0, 0)) | fill(B[1:], (0, 0, 0, 0, 0))
        checks["three_free_named_bits_two_reuses"] = knotlab(
            shown, lambda bits: not two.missing_word(pins | fill(shown, bits)))
        assert checks["three_free_named_bits_at_third_use"] == [True, True, True]
        assert checks["three_free_named_bits_with_x_hidden"] == [False, True, True]
        assert checks["three_free_named_bits_two_reuses"] == [True, False, True]
        controls = {}
        fibers = {}
        for constants in [True, False]:
            prefix = early + (INSIDE,)
            before = Projection(prefix, True, constants)
            after = Projection(prefix + (READER,), True, constants)
            label = "standard" if constants else "pure_odd"
            controls[label] = check_responses(before, after, constants)
            fibers[label] = [stage.nonempty_fibers(set(A[2:] + C)) for stage in (before, after)]
        assert controls["standard"] == {"0000": [(0, 0)], "1111": [(1, 0)],
                    "0011": [(0, 0), (1, 0)], "0001": [(0, 1), (1, 1)]}
        assert all(values == list(product(range(2), repeat=2))
                   for values in controls["pure_odd"].values())
        assert fibers == {"standard": [4, 4], "pure_odd": [2, 2]}
        result["distinct_nonempty_full_exterior_fibers_before_and_after"] = fibers
        result["receipt_responses"] = controls
        children = tuple(names(f"u{i}_", 6) for i in range(4))
        roster = (SEED,) + tuple(SEED[2*i:2*i+2] + child for i, child in enumerate(children))
        union = Projection(roster)
        disconnected = union.nonempty_fibers(set(children[0] + children[1]))
        assert disconnected == 3
        result["ordinary_disconnected_two_child_union"] = disconnected
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
