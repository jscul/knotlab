"""Verify the candidate count by unions of singleton closures and summarize all returns."""

from collections import Counter
from hashlib import sha256
import json

from search_least import HERE, CLOSURE, LOSS_BIRTH, NINE, SEED, closed_sets, physical_inputs, save


def descendants(tape, root):
    removed = []
    missing = set()
    for birth, (x, y, *issued) in enumerate(tape[1:], 1):
        if birth == root or x in missing or y in missing:
            removed.append(birth)
            missing.update(issued)
    return frozenset(removed)


def main():
    path = HERE / "search_all.json"
    raw = path.read_bytes()
    search = json.loads(raw)
    tape_data = json.loads((HERE / "search_tape.json").read_bytes())
    tape, inside, parents = physical_inputs(tape_data)
    position = {t: i for i, t in enumerate(inside)}

    def bitset(numbers):
        return sum(1 << position[t] for t in numbers)

    def births(mask):
        return [t for t in inside if 1 << position[t] & mask]

    single = {t: bitset(descendants(tape, t)) for t in inside}
    joins = {0}
    for mask in single.values():
        joins |= {s | mask for s in joins}
    scanned = closed_sets(inside, parents, len(inside))
    assert len(joins) == len(scanned) == search["all_closed_sets"] == search["sets_tested"]
    assert joins == {bitset(s) for s in scanned}
    count_by_size = Counter(s.bit_count() for s in joins)
    assert count_by_size == {int(n): sum(values.values()) for n, values in
                             search["closed_sets_by_size_and_generators"].items()}
    assert all(bitset(r["omitted"]) in joins for r in search["legal_restorations"])
    assert len(search["any_restoration_but_illegal"]) == 0
    # All three probes survive every candidate: their distinct physical names
    # were never spent and were issued outside all twenty-six inside births.
    probes = {n for pair in search["losses"] for n in pair}
    assert probes.isdisjoint(n for pair in tape_data["inputs"] for n in pair)
    assert probes.isdisjoint(n for t in inside for n in tape[t][2:])

    records = {bitset(r["omitted"]):r for r in search["legal_restorations"]}
    assert all(all(r["replay"]["before"]) and all(r["replay"]["after"]) for r in records.values())
    positives = set(records)
    inclusion_min = []
    for s in sorted(positives, key=lambda m: (m.bit_count(), m)):
        if not any(smaller & s == smaller for smaller in inclusion_min):
            inclusion_min.append(s)
    contains_min = {s for s in joins if any(m & s == m for m in inclusion_min)}
    antichain = [{"births": births(m), "generators": records[m]["generators"],
                  "closed_proper_subsets": sum(s != m and s & m == s for s in joins)}
                 for m in inclusion_min]
    for mask, rec in records.items():
        generated = 0
        for t in rec["generators"]:
            generated |= single[t]
        assert generated == mask
    least_size = min(s.bit_count() for s in positives)
    least = [r for r in antichain if len(r["births"]) == least_size]
    tested_below = sum(cnt for n,cnt in count_by_size.items() if n < least_size)
    common = set.intersection(*(set(r["omitted"]) for r in records.values()))
    at_most_three = Counter(s.bit_count() for s, r in records.items() if len(r["generators"]) <= 3)
    low_size = {n: sum(v for k, v in hist.items() if int(k) <= 3)
                for n, hist in search["closed_sets_by_size_and_generators"].items()}
    output = {"seed": SEED, "loss_birth": LOSS_BIRTH, "closure": CLOSURE,
              "one_based_births": True, "three_losses": search["losses"],
              "all_probed_names_always_present": True, "all_three_losses_have_same_successful_sets": True,
              "verified_by_unions_of_singleton_closures": len(joins),
              "closed_by_size": dict(sorted(count_by_size.items())),
              "successful_by_size": dict(sorted(Counter(s.bit_count() for s in positives).items())),
              "total_successful": len(positives), "least_size": least_size,
              "closed_subsets_below_least_size": tested_below, "least": least,
              "published_nine_replayed": bitset(NINE) in positives,
              "inclusion_minimal_successes": antichain,
              "common_omissions_for_all_returns": sorted(common),
              "closed_supersets_of_minima_that_did_not_restore": len(contains_min - positives),
              "effective_single_generators": {t: births(mask) for t, mask in single.items()
                                              if mask in positives},
              "closed_sets_with_up_to_three_generators_by_size": low_size,
              "returns_with_up_to_three_generators_by_size": dict(sorted(at_most_three.items())),
              "search_all_sha256": sha256(raw).hexdigest()}
    save(HERE / "search_summary.json", output)
    keys = ("total_successful", "least_size", "closed_subsets_below_least_size", "least",
            "common_omissions_for_all_returns", "closed_supersets_of_minima_that_did_not_restore")
    print({k: output[k] for k in keys})
    print("Inclusion minima:", len(antichain))


if __name__ == "__main__":
    main()
