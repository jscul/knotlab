"""Audit all eight width-51 spread receipts in physical original labels."""

import gzip
from hashlib import sha256
from itertools import product
import json

from lower_supply import ARTIFACTS, BITS, HERE, ROOT, Snapshot, complement, merged, validate_receipt


def readout(snapshot, candidate):
    assert candidate["family"] == "CC" and candidate["relative_sign"] == 1
    checked = validate_receipt(snapshot, candidate)
    parents = checked["parents"]
    shared, common_bit = candidate["shared_public"]
    shared = snapshot.labels[shared]
    all_roles = []
    source_words = []
    for physical, archived in zip(parents, candidate["parents"], strict=True):
        assert physical["kind"] == "C" and archived["output_value_at_canonical_signed_pins"] == 0
        assert shared in physical["public"]
        for public, word, feeds in physical["sources"]:
            total, absent, proper = snapshot.leaf_table(tuple(public), tuple(feeds))
            source_words.append({"raw_public": public, "raw_feeds": feeds, "before": total,
                                 "omitted": absent, "proper_counts_after": proper})
            all_roles.extend(feeds)
        physical["archive_parent_id"] = archived["parent_id"]
    cuts = [cut for p in parents for cut in p["cuts"]]
    assert len(set(cuts)) == len(all_roles) == 8
    all_donors = {pair: snapshot.donors[tuple(sorted(pair))] for pair in all_roles}
    cross_parent_payers = all(donors - {cut} for donors, cut in product(all_donors.values(), cuts))
    fixed = snapshot.pins(candidate["signed_original_pins"])
    released = []
    for sign in BITS:
        fixed_sign = complement(fixed, sign)
        intact = snapshot.physical_state(candidate["complete_originals_hex"][sign])
        assert all(intact >> h & 1 == 1 ^ sign for _, h in all_roles)
        assert all(not snapshot.permits(merged(fixed_sign, ((h, sign),))) for _, h in all_roles)
        returns = []
        for slot, archived in enumerate(candidate["cut_originals_hex"]):
            cut = archived["lower_index"]
            crossed = tuple(i for i in range(len(all_roles)) if i != slot)
            archived_state = snapshot.physical_state(archived["states_hex"][sign])
            archived_crossed = [i for i in crossed if (archived_state >> all_roles[i][1] & 1) == sign]
            all_crossed_pins = merged(fixed_sign, ((h, sign if i == slot else 1 ^ sign)
                                                    for i, (_, h) in enumerate(all_roles)))
            actual_return = snapshot.witness(all_crossed_pins, cut, True)
            returns.append({"cut_index": cut, "physical_birth": cut + 1, "raw_knot": snapshot.roster[cut],
                            "raw_archived_state_hex": hex(archived_state), "other_hidden_roles_changed": archived_crossed,
                            "all_other_hidden_held_state_hex": None if actual_return is None else hex(actual_return)})
        released.append({"raw_pins": fixed_sign, "raw_archived_intact_hex": hex(intact), "individual_returns": returns})
    return {"rank": candidate["rank"], "case_id": candidate["case_id"], "shared_raw_public": (shared, common_bit),
            "parents": parents, "literal_leaf_readings": source_words,
            "original_root_payers_survive_every_individual_cut": cross_parent_payers,
            "raw_root_payer_donor_births": [{"raw_pair": pair, "physical_births": sorted(i+1 for i in donors)}
                                           for pair, donors in all_donors.items()], "both_signs": released}


def main():
    archive = ARTIFACTS / "growth-0.json"
    spread = ARTIFACTS / "spread_0_51.json.gz"
    lower_bytes = archive.read_bytes()
    chronicle = json.loads(lower_bytes)
    results = json.loads(gzip.decompress(spread.read_bytes()))
    frozen = results["source_receipt"]
    assert frozen["path"] == str(archive.relative_to(ROOT))
    assert frozen["sha256"] == sha256(lower_bytes).hexdigest()
    row, = (item for item in chronicle["snapshots"] if item["original_n"] == frozen["target"] == 51)
    snapshot = Snapshot(row)
    try:
        assert len(snapshot.roster) == row["birth_count"] == frozen["birth_count"] == 152
        assert list(snapshot.labels) == frozen["physical_name_for_original_index"]
        assert row["physical_roster_sha256"] == frozen["physical_roster_sha256"]
        assert list(map(list, snapshot.roster)) == chronicle["all_retained_raw_knots"][:row["birth_count"]]
        assert results["base"] == row["roster"] and results["base_sha256"] == row["roster_sha256"]
        assert [item["rank"] for item in results["passing_candidates"]] == list(range(1, 9))
        cases = [readout(snapshot, candidate) for candidate in results["passing_candidates"]]
    finally:
        snapshot.close()
    receipt = {"source_receipt": frozen, "spread_receipt": str(spread.relative_to(ROOT)),
               "spread_sha256": sha256(spread.read_bytes()).hexdigest(), "cases": cases}
    (HERE / "lower_positive.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(len(cases), "cases in both signs with eight individually verified original deletions each")


if __name__ == "__main__":
    main()
