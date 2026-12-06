"""Count physical knot histories and ideal raw spelling sequences from sealed marked paths."""

import argparse
from collections import Counter
from fractions import Fraction

from pilot394 import exact_fraction, output
from relations370 import read_at, require
from replay385 import equal


def pair_and_third(row):
    return tuple(row[0]), (tuple(row[1]), row[2])


def shortest(window):
    physical = Counter()
    offers = {}
    p = window["fresh_spellings"]
    for row in window["rows"]:
        born = row["introduction"]["offer"]
        start = tuple(born["knot"]), (tuple(born["held_pair"]), born["third"])
        before = row["next_use_menu"]
        for path in row["mark_preparations"]:
            stop = pair_and_third(path["choice"])
            key = start, stop
            require(key not in offers, "A distinct accepted raw history is counted twice")
            raw = Fraction(1, 10 * p) * Fraction(9, 10 * before["distinct_held_pairs"] * before["width"])
            equal(exact_fraction(raw), path["consecutive_raw_sequence_mass"], "every distinct raw pair/third history mass")
            offers[key] = raw
            physical[(start[0], stop[0])] += 1
    equal(exact_fraction(sum(offers.values(), Fraction())), window["qualified_consecutive_raw_sequence_mass"],
          "the registration's unique exact consecutive raw histories of one transfer")
    return offers, physical


def two_marks(archive):
    at_first, distinct_first = shortest(archive["first"])
    lookups = {(key[0][1][0], key[1]): key for key in at_first}
    reached, distinct_final = {}, Counter()
    counts = []
    for window in archive["second"]:
        payer, close = window["after_first_path"]
        prefix = lookups[tuple(payer), pair_and_third(close)]
        continuations, _ = shortest(window["sweep"])
        counted = Fraction()
        for extension, p in continuations.items():
            whole = prefix + extension
            require(whole not in reached, "Separate qualified readings duplicate a raw spelling sequence")
            reached[whole] = at_first[prefix] * p
            counted += p
            distinct_final[tuple(k[0] for k in whole)] += 1
        counts.append({"first_raw_spelling": prefix, "qualified_raw_extensions": len(continuations),
                       "mass_at_its_source": exact_fraction(counted)})
    equal(exact_fraction(sum(reached.values(), Fraction())), archive["second_source_sequence_mass"],
          "the registration's unique exact consecutive raw histories of two transfers")
    return at_first, distinct_first, reached, distinct_final, counts


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal", required=True)
    cli.add_argument("--artifact", required=True)
    args = cli.parse_args()
    file = read_at(args.seal, args.artifact)
    first, first_rosters, second, second_rosters, detail = two_marks(file)
    result = {"producer_seal": args.seal, "input": args.artifact, "same_fixed_source_at_birth": 58, "random_draws": 0,
              "one_transfer": {"distinct_raw_spelling_paths": len(first), "distinct_physical_knot_sequences": len(first_rosters),
                               "mass": exact_fraction(sum(first.values(), Fraction()))},
              "two_transfers": {"distinct_raw_spelling_paths": len(second), "distinct_physical_knot_sequences": len(second_rosters),
                                "mass": exact_fraction(sum(second.values(), Fraction())), "per_first_path": detail,
                                "first_distinct_path": min(second) if second else None},
              "weighting": "consecutive raw offers immediately following birth 58, under the ideal registered policy",
              "accepted_clock": "physical acceptance normalization was not measured"}
    print(output("weights_referee.json", result))
    print(result["one_transfer"], result["two_transfers"] | {"per_first_path": len(detail)})
