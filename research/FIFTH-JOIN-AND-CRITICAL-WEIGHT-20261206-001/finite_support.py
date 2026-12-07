"""Weigh the exact labelled prefix that supplied the known fourth-level witness."""
import gzip
import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research/ROUGH-WEAVE-20261206-001A"))
from accretion import Growth

WITNESS = next((ROOT / "proofs/ROUGH-CLOSING-WEIGHTS-20261206-001W").glob("*/history.json"))
WEIGHTS = (Fraction(1), Fraction(374, 100), Fraction(8))


def measure():
    witness = json.loads(WITNESS.read_text())
    source = ROOT / witness["source"]
    assert hashlib.sha256(source.read_bytes()).hexdigest() == witness["source_sha256"]
    with gzip.open(source, "rt") as stream:
        rows = json.load(stream)["knots"]

    growth = Growth()
    assert list(growth.knots[0]) == rows[0]
    paths = {weight: Fraction(1) for weight in WEIGHTS}
    fresh_count = old_count = 0
    for encoded in rows[1:]:
        knot = tuple(encoded)
        fresh_slots, old_slots = len(growth.fresh), len(growth.close)
        fresh = knot[-1] == len(growth.incident)
        if fresh:
            assert knot[:2] in growth.fresh.index
            fresh_count += 1
        else:
            assert knot in growth.close.index
            old_count += 1
        for weight in WEIGHTS:
            paths[weight] *= (1 if fresh else weight) / (fresh_slots + weight * old_slots)
        growth.write(knot)
        if len(growth.incident) == 320:
            break
    assert (len(growth.incident), len(growth.knots), len(growth.fresh), fresh_count, old_count) == (320, 397, 241, 317, 79)
    assert all(paths.values())

    def log10(probability):
        return math.log10(probability.numerator) - math.log10(probability.denominator)

    return {
        "source": witness["source"],
        "compressed_source_sha256": witness["source_sha256"],
        "physical_knots_including_seed": len(growth.knots),
        "fresh_births": fresh_count,
        "old_closings": old_count,
        "final_selvage": len(growth.fresh),
        "event": "The entire named and ordered native lower prefix of this witness, conditional on its seed.",
        "weights": {
            str(weight): {
                "log10_path_probability": log10(probability),
                "log10_ratio_to_weight_one": log10(probability / paths[Fraction(1)]),
                "exact_positive_fraction_sha256": hashlib.sha256(str(probability).encode()).hexdigest(),
            } for weight, probability in paths.items()
        },
    }


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
