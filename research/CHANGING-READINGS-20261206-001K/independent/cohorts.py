"""Count the exact original cohorts for the five written upper knots, without SAT."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
SEAL = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
SOURCE = ("artifacts/GROWN-RECURSION-20261205-001J/"
          "GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json")
SOURCE_HASH = "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
RELEVANT = (0, 1, 10, 11, 21)
UPPER = ((0, 11, 27), (0, 27, 28), (1, 10, 29), (1, 29, 30), (11, 27, 29))
CUTS = ((0, 11, 21), (1, 11, 21))
BIT_PAIRS = frozenset(product((0, 1), repeat=2))
MASK = (1 << 27) - 1


def enumerate_lower(laws):
    """Branch on original values and propagate each mixed-value requirement."""
    masks = [sum(1 << name for name in law) for law in laws]
    order = sorted(range(27), key=lambda name: -sum(name in law for law in laws))

    def walk(zero, one):
        while True:
            previous = zero | one
            for law in masks:
                if law & zero and law & one:
                    continue
                unknown = law & ~(zero | one)
                if not unknown:
                    return
                if unknown.bit_count() == 1:
                    if law & zero:
                        one |= unknown
                    else:
                        zero |= unknown
            if zero | one == previous:
                break
        if previous == MASK:
            yield one
            return
        next_bit = next(1 << name for name in order if not (previous >> name & 1))
        yield from walk(zero | next_bit, one)
        yield from walk(zero, one | next_bit)

    return set(walk(0, 0))


def expected_lost(a, b, c, d, _e):
    # The closing can exclude a reading only when both intermediate values
    # must equal d. With a != d, the first part forces this exactly at 28 = a.
    # With b != d, the second part forces it at 30 = b if c = d, and at
    # both values of 30 if c = b. Otherwise one intermediate can oppose d.
    if a == d or b == d:
        return set()
    if c == d:
        return {(1 - d, 1 - d)}
    return {(1 - d, 0), (1 - d, 1)}


def direct_uppers(original):
    """Try all assignments to the four grown names at fixed relevant originals."""
    before, after = set(), set()
    for grown in product((0, 1), repeat=4):
        values = dict(zip(RELEVANT + (27, 28, 29, 30), original + grown, strict=True))
        holds = [0 < sum(values[v] for v in law) < 3 for law in UPPER]
        if all(holds[:-1]):
            before.add((grown[1], grown[3]))
            if holds[-1]:
                after.add((grown[1], grown[3]))
    return before, after


def count(base):
    truth = {}
    for bits in product((0, 1), repeat=5):
        before, after = direct_uppers(bits)
        assert before == BIT_PAIRS and before - after == expected_lost(*bits)
        truth[bits] = (before, after)
    summary = {}
    for label, cut in zip(("intact", "omit_A", "omit_B"), (None, *CUTS), strict=True):
        states = enumerate_lower([law for law in base if law != cut])
        assert {(MASK ^ state) for state in states} == states
        assert all(all(0 < sum(state >> v & 1 for v in law) < 3 for law in base if law != cut) for state in states)
        pair_counts, fixed_equal_pair_counts, original_patterns = Counter(), Counter(), Counter()
        signed = {"0011": {"before": set(), "after": set()}, "1100": {"before": set(), "after": set()}}
        projected_before, projected_after = set(), set()
        for state in states:
            bits = tuple(state >> name & 1 for name in RELEVANT)
            before, after = truth[bits]
            a, b, c, d, e = bits
            original_patterns["".join(map(str, bits))] += 1
            pair_counts[f"4_to_{len(after)}"] += 1
            projected_before.update(f"{d}{e}{r}{s}" for r, s in before)
            projected_after.update(f"{d}{e}{r}{s}" for r, s in after)
            if d == e:
                fixed_equal_pair_counts[f"4_to_{len(after)}"] += 1
                sign = f"{d}{e}{1-d}{1-d}"
                target_pair = (1 - d, 1 - d)
                signed[sign]["before"].add(state)
                restored = target_pair in after
                assert restored == {None: False, CUTS[0]: a == d, CUTS[1]: b == d}[cut]
                if restored:
                    signed[sign]["after"].add(state)
        summary[label] = {"omitted": cut, "total_originals": len(states),
                          "fixed_complete_original_read_pair_counts": pair_counts,
                          "fixed_complete_original_read_pair_counts_at_equal_11_21": fixed_equal_pair_counts,
                          "five_original_bit_pattern_counts": original_patterns,
                          "target_before": sorted(projected_before), "target_after": sorted(projected_after),
                          "signed_cohorts": {word: {phase: {"count": len(pool), "example_original_hex": hex(min(pool)) if pool else None}
                                                    for phase, pool in row.items()} for word, row in signed.items()}}
    return summary


if __name__ == "__main__":
    raw = subprocess.check_output(["git", "show", f"{SEAL}:{SOURCE}"], cwd=ROOT)
    assert sha256(raw).hexdigest() == SOURCE_HASH
    donor = json.loads(raw)
    base = [tuple(law) for law in donor["base"]]
    assert all(base.count(cut) == 1 for cut in CUTS)
    assert sha256(json.dumps(base, separators=(",", ":")).encode()).hexdigest() == donor["base_sha256"]
    result = {"source": {"path": SOURCE, "seal": SEAL, "sha256": SOURCE_HASH, "base_sha256": donor["base_sha256"]},
              "upper": UPPER, "original_bits": RELEVANT, "target": (11, 21, 28, 30),
              "case_count": 32, "cohorts": count(base), "new_draws": 0}
    print(json.dumps(result, indent=2, sort_keys=True))
