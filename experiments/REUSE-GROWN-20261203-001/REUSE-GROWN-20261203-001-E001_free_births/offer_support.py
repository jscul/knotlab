"""Check that each recorded witness is in the support of both offer weightings."""
import itertools
import json
import math

from job import ARTIFACTS


def check(record, stop):
    base = [tuple(knot) for knot in record["base"]]
    held = {name for knot in base for name in knot}
    pairs = {pair for knot in base for pair in itertools.combinations(sorted(knot), 2)}
    knots = set(base)
    log_chances = {0.6: 0.0, 0.9: 0.0}
    new_births = 0
    smallest_offering_pair_count = 3

    for knot in map(tuple, record["births"][:stop]):
        possible_pairs = set(itertools.combinations(sorted(knot), 2))
        eligible = len(possible_pairs & pairs)
        fresh = sorted(set(knot) - held)
        assert eligible and knot not in knots and len(set(knot)) == 3
        assert not fresh or fresh == [max(held) + 1]
        if fresh:
            new_births += 1
            assert eligible == 1
        for old_probability in log_chances:
            if fresh:
                chance = (1 - old_probability) / len(pairs)
            else:
                chance = eligible * old_probability / (len(pairs) * len(held))
            assert 0 < chance <= 1
            log_chances[old_probability] += math.log10(chance)
        smallest_offering_pair_count = min(smallest_offering_pair_count, eligible)
        held.update(knot)
        pairs.update(possible_pairs)
        knots.add(knot)

    return {
        "birth": stop,
        "fresh_thirds": new_births,
        "old_thirds": stop - new_births,
        "minimum_positive_offering_pairs": smallest_offering_pair_count,
        "log10_probability_of_this_exact_sequence_with_no_redraw": log_chances,
    }


if __name__ == "__main__":
    receipts = {}
    for filename in ("all_600_witness_prefixes.json", "all_600_alternate_weight_prefixes.json"):
        receipts.update(json.loads((ARTIFACTS / "independent" / filename).read_text()))
    witnesses = {"grown": "h0078", "plain": "h0029", "alternate_weight": "h1227"}
    answer = {}
    for name, case in witnesses.items():
        record = json.loads((ARTIFACTS / f"witness_{name}.json").read_text())
        assert receipts[case]["failed"] == [] and receipts[case]["individual_prefixes"] == 600
        assert receipts[case]["source_sha256"] == record["births_sha256"]
        answer[case] = [check(record, step) for step in record["using_births_one_based"]]
    (ARTIFACTS / "offer_support.json").write_text(json.dumps(answer, indent=2) + "\n")
    print("Every recorded witness has positive offer probability under each weighting and passes every individual prefix.")
