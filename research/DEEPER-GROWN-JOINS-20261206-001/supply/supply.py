"""Read the sealed lower catalogue and, when activated, rank its raw payer supply."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from gzip import decompress
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
CATALOGUE = Path("artifacts/CHANGING-READINGS-20261206-001B/CHANGING-READINGS-20261206-001B-E001_separate_parts/lower_support.json.gz")
CATALOGUE_REVISION = "bb1aa8210f80c704e516892b87a8229e55831878"
CATALOGUE_SHA256 = "aadc616dbabc0580fe238123adad70bb2f17753909eb1ef9741501499145d22a"
ARCHIVE = Path("artifacts/WEIGHTED-PASSING-20261205-001A/WEIGHTED-PASSING-20261205-001A-E001_sampling/families")
ARCHIVE_REVISION = "0f709a270c4041c04c4294622c688d5f18342c05"
J_DONOR = Path("artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json")
J_REVISION = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_SHA256 = "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
J_RAW_HELD_PAIRS_PUBLISHED = 76


def require(check, reason):
    if not check:
        raise ValueError(reason)


def digest(body):
    return sha256(json.dumps(body, separators=(",", ":")).encode()).hexdigest()


def sealed(revision, path, expected):
    blob = check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    require(sha256(blob).hexdigest() == expected, f"Closed artifact at {revision}:{path} has a different hash")
    return json.loads(decompress(blob) if Path(path).suffix == ".gz" else blob)


def published_frame():
    old = sealed(CATALOGUE_REVISION, CATALOGUE, CATALOGUE_SHA256)["evidence"]
    rows = old["closed_lower_frame"]
    order = [(label, i) for label in ("defensive", "stratified") for i in range(128)]
    require([(row["method"], row["index"]) for row in rows] == order, "The archived donor order changed")
    for (arm, idx), row in zip(order, rows, strict=True):
        ref = row["source"]
        require(row["enrolled"] is True and ref["revision"] == ARCHIVE_REVISION
                and ref["path"] == str(ARCHIVE / arm / f"root-{idx}.json.gz"), "A donor row is outside the published lower frame")
    return old


def lower_roster(raw, expected=None):
    require(raw and all(tuple(k) == tuple(sorted(set(k))) and len(k) == 3 for k in raw), "Invalid original knot roster")
    require(len(raw) == len({tuple(k) for k in raw}), "A lower roster repeats an identical written knot")
    if expected is not None:
        require(digest(raw) == expected and {v for k in raw for v in k} == set(range(27)), "The enrolled native lower changed")
    return tuple(map(tuple, raw))


def pair_donors(roster):
    census = defaultdict(list)
    for i, knot in enumerate(roster):
        for pair in combinations(knot, 2):
            census[pair].append(i)
    require(sum(map(len, census.values())) == 3 * len(roster), "Lost pair incidence")
    return {p: tuple(census[p]) for p in sorted(census)}


def raw_supply(roster):
    donors = pair_donors(roster)
    by_count = Counter(map(len, donors.values()))
    d = Counter(v for p in donors for v in p)
    # These are ordered choices of disjoint old paying pairs, without directing either pair.
    disjoint = len(donors) * (len(donors) - 1) - sum(deg * (deg - 1) for deg in d.values())
    return {"distinct_written_lower_knots": len(roster), "distinct_held_original_pairs_H": len(donors),
            "pair_counts_by_distinct_lower_donors": dict(sorted(by_count.items())),
            "ordered_disjoint_pair_choices": disjoint,
            "pairs_with_two_or_more_distinct_lower_donors": sum(n for k, n in by_count.items() if k >= 2)}


def load_j():
    j = sealed(J_REVISION, J_DONOR, J_SHA256)
    require(j["group"] == 0 and j["outcome"] == "selected", "Published J lower selection changed")
    return lower_roster(j["base"], j["base_sha256"]), j["base_sha256"]


def lower_for(row):
    ref = row["source"]
    doc = sealed(ref["revision"], ref["path"], ref["sha256"])
    require(doc["bias"] == row["method"] and doc["family"] == row["index"]
            and doc["lower"]["status"] == "enrolled", "The archived enrolled donor is not the referenced lower")
    return lower_roster(doc["real_start"], row["roster_sha256"])


def inventory(old):
    return {"published_frame": str(CATALOGUE), "revision": CATALOGUE_REVISION, "sha256": CATALOGUE_SHA256,
            "enrolled_count": len(old["closed_lower_frame"]), "record_order": "defensive 0–127, then stratified 0–127",
            "archived_old_four_birth_recipe_counts": old["method_counts"],
            "J_published_H": J_RAW_HELD_PAIRS_PUBLISHED,
            "fallback_order_if_released": "descending H; ties by published record position; a written roster identical to J is ineligible"}


def rank_released_frame(old):
    """Rank raw syntax only. Calling this does not observe any candidate joins."""
    j, j_hash = load_j()
    j_values = raw_supply(j)
    require(j_values["distinct_held_original_pairs_H"] == J_RAW_HELD_PAIRS_PUBLISHED, "Known J H changed")
    rows = []
    for order, row in enumerate(old["closed_lower_frame"]):
        base = lower_for(row)
        row_values = raw_supply(base)
        differs_from_j = sorted(base) != sorted(j)
        rows.append({"record_position": order, "method": row["method"], "index": row["index"],
                     "source": row["source"], "roster_sha256": row["roster_sha256"],
                     "eligible_for_fallback": differs_from_j, **row_values})
    ranked = sorted(rows, key=lambda row: (-row["distinct_held_original_pairs_H"], row["record_position"]))
    hist = Counter(row["distinct_held_original_pairs_H"] for row in rows)
    return inventory(old) | {"J_raw_supply": {"source_sha256": J_SHA256, "roster_sha256": j_hash, **j_values},
                             "H_histogram": dict(sorted(hist.items())), "ranked_raw_supply": ranked,
                             "first_eligible_by_published_order_on_H_ties": next((r for r in ranked if r["eligible_for_fallback"]), None),
                             "scientific_candidates_evaluated": 0, "new_physical_draws": 0}


def self_test():
    roster = lower_roster(((0, 1, 2), (0, 1, 3), (2, 4, 5)))
    data = raw_supply(roster)
    old = pair_donors(roster)
    brute_disjoint = sum(not (set(p) & set(q)) for p in old for q in old)
    require(data == {"distinct_written_lower_knots": 3, "distinct_held_original_pairs_H": 8,
                     "pair_counts_by_distinct_lower_donors": {1: 7, 2: 1},
                     "ordered_disjoint_pair_choices": brute_disjoint,
                     "pairs_with_two_or_more_distinct_lower_donors": 1}, "Inconsistent raw-supply fixture")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", choices=("inventory", "rank", "self-test"), default="inventory")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.action == "self-test":
        self_test()
    else:
        frame = published_frame()
        result = inventory(frame) if args.action == "inventory" else rank_released_frame(frame)
        if args.output:
            with args.output.open("x") as f:
                json.dump(result, f, indent=2)
                f.write("\n")
        else:
            print(json.dumps(result, indent=2))
