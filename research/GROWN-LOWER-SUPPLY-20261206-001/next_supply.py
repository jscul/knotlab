"""Can two of the recorded eight-cause spellings even offer sixteen causes?

This is a comparison of existing records on the identical lower. No upper
offers are made. The one-common-original comparison uses the finite-depth
recipe already tested, and is a necessary screen only for that recipe.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
import gzip
import json
from pathlib import Path


HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]
STUDY = HOME.name + "D"
ARCHIVE = ROOT / "artifacts" / STUDY / (STUDY + "-E001_older_words")


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)


@dataclass(frozen=True)
class Spelling:
    cuts: frozenset
    measured: frozenset
    name: str
    paid: bool


def older_conflict(measured, lower_rows):
    """Two disjoint measured pairs can force one hidden original both ways."""
    forcing_pairs = defaultdict(list)
    for row in lower_rows:
        outside = row - measured
        if len(outside) != 1:
            continue
        pairs = forcing_pairs[next(iter(outside))]
        pair = row & measured
        for previous in pairs:
            if pair.isdisjoint(previous):
                return {
                    "hidden": next(iter(outside)),
                    "first_measured_pair": sorted(previous),
                    "second_measured_pair": sorted(pair),
                }
        pairs.append(pair)
    return None


def summarize(spellings, lower_rows):
    union_sizes = Counter()
    sole_common_original = 0
    without_old_knot = 0
    without_short_conflict = 0
    example = None
    blocked_example = None
    for a, b in combinations(spellings, 2):
        width = len(a.cuts | b.cuts)
        union_sizes[width] += 1
        if width == 16 and len(a.measured & b.measured) == 1:
            sole_common_original += 1
            union = a.measured | b.measured
            if all(not row <= union for row in lower_rows):
                without_old_knot += 1
                conflict = older_conflict(union, lower_rows)
                if conflict is None:
                    without_short_conflict += 1
                    if example is None:
                        example = [a.name, b.name]
                elif blocked_example is None:
                    blocked_example = {"pair": [a.name, b.name], "in_original_indices": conflict}
    return {
        "spellings": len(spellings),
        "pairs": sum(union_sizes.values()),
        "pairs_by_number_of_different_causes": dict(sorted(union_sizes.items())),
        "sixteen_causes": union_sizes[16],
        "sixteen_causes_and_one_common_measured_original": sole_common_original,
        "also_free_of_entire_written_original_knots": without_old_knot,
        "also_free_of_a_one_hidden_two_knot_conflict": without_short_conflict,
        "first_pair_after_all_four_screens": example,
        "first_two_knot_obstruction_after_the_first_three_screens": blocked_example,
    }


def main():
    by_roster = defaultdict(list)
    lower_rows = {}
    physical_keys = set()
    for path in sorted(ARCHIVE.glob("sample_distance_stream-*-full-*.json.gz")):
        receipt = read(path)
        candidate, = receipt["passing_candidates"]
        assert receipt["original_projection"]["status"] == "full"
        cuts = frozenset(row["lower_index"] for row in candidate["cut_originals_hex"])
        pins = frozenset(axis for axis, _ in candidate["signed_original_pins"])
        roster = receipt["roster_id"]
        key = roster, tuple(candidate["physical_variant_indices"])
        assert len(cuts) == 8 and key not in physical_keys
        physical_keys.add(key)
        lower_rows.setdefault(roster, tuple(frozenset(row) for row in receipt["base"]))
        a, b = key[1]
        paid_path = ARCHIVE / "paid_native" / f"{roster}-{a}-{b}.json.gz"
        paid = paid_path.is_file() and read(paid_path)["paid_top"]
        by_roster[roster].append(Spelling(cuts, pins, path.name, paid))
    result = {
        roster: {
            "all_original_panel_full": summarize(group, lower_rows[roster]),
            "verified_paid": summarize([row for row in group if row.paid], lower_rows[roster]),
        }
        for roster, group in sorted(by_roster.items())
    }
    assert sum(len(group) for group in by_roster.values()) == 881
    (HOME / "next_supply.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
