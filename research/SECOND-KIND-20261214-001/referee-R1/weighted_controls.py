"""Falsifier for the counter and a literal empty-fiber witness."""

from itertools import combinations, product
import json
from random import Random

from weighted_fibers import PartTables, Sample, State, mask


def literal_witness():
    """Vary the six paid bits in the physical knots, independent of tables."""
    tape = ((1, 2), (3, 9), (15, 16))
    knots = [mask(range(1, 9))]
    for birth, paid in enumerate(tape, start=1):
        knots.append(mask((*paid, *range(6 * birth + 3, 6 * birth + 9))))
    paid = [mask(combo) for r in range(7) for combo in combinations((1, 2, 3, 9, 15, 16), r)]
    outside = (4, 5, 6, 7, 8, 10, 11, 12, 13, 14)
    outside_words = [mask(n for n, value in zip(outside, bits) if value)
                     for bits in product((0, 1), repeat=len(outside))]

    def fits(word):
        return all((word & knot).bit_count() in (0, 1, 3, 5, 7, 8) for knot in knots)

    def fiber(inside_ones):
        inside_word = mask(inside_ones)
        return [o for o in outside_words if not any(fits(o | inside_word | p) for p in paid)]

    sample = Sample(Random(0))
    for x, y in tape:
        sample.pay(x, y)
    part, = sample.state.parts
    inside = tuple(range(17, 27))
    assert part.names == frozenset((*inside, *outside))
    assert sample.inside_births[2] == 1 and 2 not in sample.crossed
    empty_even, nonempty_even, nonempty_odd = fiber(()), fiber((21, 22)), fiber((17, 21, 22))
    even_witness, odd_witness = [4, 10, 11], [4, 10]
    assert not empty_even and mask(even_witness) in nonempty_even
    assert mask(odd_witness) in nonempty_odd and set(nonempty_even).isdisjoint(nonempty_odd)
    return {"paid_pairs": tape, "root_birth": 2, "inside_names": inside,
            "outside_names": outside, "empty_even_inside_ones": [],
            "nonempty_even_inside_ones": [21, 22], "even_outside_witness_ones": even_witness,
            "literal_even_nonempty_fiber_size": len(nonempty_even),
            "nonempty_odd_inside_ones": [17, 21, 22], "odd_outside_witness_ones": odd_witness,
            "literal_odd_nonempty_fiber_size": len(nonempty_odd),
            "diagram_count": PartTables(part).fibers(mask(inside))}


def main():
    seed_part, = State.seed().parts
    layout = PartTables(seed_part)
    cut = mask(range(1, 5))
    actual = layout.fibers(cut)
    expected = layout.literal(cut)
    assert actual == expected == (4, (3, 1), False), (actual, expected)
    print(json.dumps({"initial_eight_names_split_four_and_four": actual,
                      "literal_cross_root_control": literal_witness()}, indent=2))


if __name__ == "__main__":
    main()
