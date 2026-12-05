"""Exact raw-proposal weighting for the two sealed successful knots; a tiny exhaustive sampler check."""

from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from random import Random


ROOT = Path(__file__).resolve().parents[3]
B366 = "TWO-HIDDEN-LOWER-20261205-001"
B368 = "REUSE-LOWER-QUARTET-20261205-001"
OLD = "REUSE-GROWN-20261203-001"
OLD_GATE = "IMMEDIATE-JOINT-23-20261204-001"
GROWTH = ROOT / "experiments" / OLD / (OLD + "-E001_free_births") / "growth.py"
GATE = ROOT / "experiments" / OLD_GATE / (OLD_GATE + "-E001_one_birth") / "offers/word_gate.py"
FIRST = ROOT / "artifacts" / B366 / (B366 + "-E001_starting_knot")
SECOND = ROOT / "artifacts" / B368 / (B368 + "-E001_next_use")
M, N = (15, 19, 27), (2, 15, 28)
OLD_WEIGHT = Fraction(9, 10)


def load(path):
    spec = spec_from_file_location("offer_support_" + path.stem, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sealed(path, expected):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == expected
    return json.loads(gzip.decompress(data))


assert sha256(GROWTH.read_bytes()).hexdigest() == "c65a9038f334be8f11f32e128486fcb94f06481f604f0c72603cdc1319490539"
Held = load(GROWTH).Held


def weight(stage, law):
    held = Held(stage)
    ledger = {p for k in stage for p in combinations(k, 2)}
    assert list(sorted(ledger)) == held.pairs and law not in held.have and max(law) < held.n
    aliases = [(p, next(v for v in law if v not in p)) for p in combinations(law, 2) if p in ledger]
    return held, aliases, OLD_WEIGHT * len(aliases) / (len(ledger) * held.n)


class TinyDraw:
    """Enumerated equally weighted elementary choices for the independent 9/10 old-third law."""
    def __init__(self, pair_index, old_ticket, third):
        self.ij, self.coin, self.third = pair_index, old_ticket, third

    def choice(self, values):
        return values[self.ij]

    def random(self):
        return self.coin / 10

    def randrange(self, n):
        assert 0 <= self.third < n
        return self.third


def tiny():
    stage = ((0, 1, 2), (0, 1, 3), (0, 2, 4), (1, 3, 4))
    answer = []
    for law in ((0, 1, 4), (0, 2, 3)):
        h, aliases, predicted = weight(stage, law)
        counts = Counter(h.draw("pair", .9, TinyDraw(i, coin, z))
                         for i, coin, z in product(range(len(h.pairs)), range(10), range(h.n)))
        actual = Fraction(counts[law], counts.total())
        assert actual == predicted and counts[None] and any(k and h.n in k for k in counts)
        answer.append({"aliases": len(aliases), "hits": counts[law], "raw_choices": counts.total(),
                       "mass": str(actual)})
        stage += (law,)
    assert Fraction(answer[0]["hits"] * answer[1]["hits"],
                    answer[0]["raw_choices"] * answer[1]["raw_choices"]) == Fraction(3, 1250)
    return {"raw_draws": answer, "joint": "3/1250"}


def word_preimage(output):
    """One input word for the four public MT19937 tempering shifts."""
    for shift, left, mask in ((18, False, 0xffffffff), (15, True, 0xefc60000),
                              (7, True, 0x9d2c5680), (11, False, 0xffffffff)):
        fixed = output
        for _ in range(32 // shift + 1):
            mixed = (output << shift) & mask if left else output >> shift
            output = fixed ^ mixed
    return output


def cpython_path(stage, paths):
    """Exhibit actual Random outputs for just these two proposals, with no seed search."""
    rng = Random(0)
    version, storage, gauss = rng.getstate()
    untempered = list(storage[:-1])
    desired = []
    for pair_count, pair_index, n, third in paths:
        # First-attempt _randbelow, two words for random()=0, first-attempt randrange(n).
        desired.extend((pair_index << (32 - pair_count.bit_length()), 0, 0, third << (32 - n.bit_length())))
    untempered[1:9] = map(word_preimage, desired)
    rng.setstate((version, tuple(untempered) + (1,), gauss))
    held = Held(stage)
    for law in (M, N):
        assert held.draw("pair", .9, rng) == law
        held.add(law)
    assert rng.getstate()[1][-1] == 9


def main():
    parent = sealed(SECOND / "start.json.gz", "d671a35bab4f3daee2e15778766c45ba4cb1872378bfd6b2ea3e054a182d09a6")
    through27 = tuple(map(tuple, parent["base"] + parent["births"]))
    assert len(through27) == 59 and through27[-1] == M
    gates = (
        sealed(FIRST / "gates/rank-148.json.gz", "b091c7f4b6f7a3e51edcb30791235be743c15ce3b521d14eecf009d11c52663a"),
        sealed(SECOND / "gates/rank-130.json.gz", "bad8c0a2665c0cb8d63b855352ba3f1a0fb287e5f5ce24425b55c26b356595d1"),
    )
    gate_class = load(GATE).WordGate
    joint, paths, outcomes = Fraction(1), [], []
    for stage, law, issued in zip((through27[:-1], through27), (M, N), gates, strict=True):
        held, aliases, mass = weight(stage, law)
        assert [(tuple(a["held_pair"]), a["third"]) for a in issued["offer"]["aliases"]] == aliases
        assert tuple(issued["offer"]["knot"]) == law and gate_class(stage).verify(law, issued["gate"])["passes"]
        (pair, third), = aliases
        paths.append((len(held.pairs), held.pairs.index(pair), held.n, third))
        outcomes.append({"law": law, "old_names": held.n, "distinct_pairs": len(held.pairs), "aliases": aliases,
                         "donors": [k for k in stage if set(pair) <= set(k)], "mass": str(mass)})
        joint *= mass
    cpython_path(through27[:-1], paths)
    assert joint == Fraction(27, 453592000)
    # Under independent fair bits CPython's 53-bit fractions below the binary64 0.9 contain exactly this share.
    grid = Fraction.from_float(.9)
    assert (grid * (1 << 53)).denominator == 1 and grid == Fraction(8106479329266893, 9007199254740992)
    return {"outcomes": outcomes, "ideal_two_raw": str(joint), "one_in": float(1 / joint),
            "independent_uniform_bit_implementation_two_raw": str(joint * (grid / OLD_WEIGHT) ** 2),
            "actual_Random_state_path_verified": True, "tiny_exhaustion": tiny()}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
