"""Replay the signed original and earlier-source obligations of the sealed width-39 A/A case."""

import gzip
from hashlib import sha256
from itertools import product
import json

from pysat.solvers import Cadical195

from lower_supply import (ARTIFACTS, BITS, HERE, ROOT, Snapshot, all_feeds, complement,
                          leaf_pins, merged, naes, solve, source_rows, state_word, validate_receipt)


RANK = 6242023499


def hex_or_none(model):
    return None if model is None else hex(model)


def word_clause(pins):
    return tuple((v+1) * (1-2*b) for v, b in pins)


def old_source_reimposition(s, parents, fixed, slot, cut, sign):
    """Check the four literal first-source histories and each earlier projected relation."""
    feeds = tuple(source for parent in parents for source in parent["sources"])
    rev_leaf = slot // 2
    ends = tuple(s.new + 3*i + 2 for i in range(4))
    tape = tuple(row for i, leaf in enumerate(feeds) for row in source_rows(leaf[2], s.new + 3*i))
    lower = s.roster[:cut] + s.roster[cut+1:]
    wanted = merged(fixed, ((out, sign if i == rev_leaf else 1 ^ sign) for i, out in enumerate(ends)))
    blocked = []
    for leaf, output in zip(feeds, ends, strict=True):
        missing = merged(leaf_pins(leaf), ((output, 0),))
        blocked.append(tuple(word_clause(complement(missing, v)) for v in BITS))
    results = {}
    for label, extra in (("literal_four_sources", ()), ("reimpose_affected_older_reading", blocked[rev_leaf]),
                         ("reimpose_same_parent_crossed_older_reading", blocked[rev_leaf ^ 1]),
                         ("reimpose_erased_original", tuple(naes((s.roster[cut],))))):
        with Cadical195(bootstrap_with=naes(lower + tape) + list(extra)) as board:
            results[label] = any(solve(board, merged(wanted, ((v, b) for v in s.roster[cut]))) is not None for b in BITS)
    assert not results["reimpose_affected_older_reading"] and not results["reimpose_erased_original"]
    return results


def original_masks(snapshot, fixed, names, cut):
    words = []
    for bits in product(BITS, repeat=len(names)):
        test = merged(fixed, zip(names, bits, strict=True))
        if test is not None and any(snapshot.permits(merged(test, ((v, bit) for v in snapshot.roster[cut])), cut)
                                    for bit in BITS):
            words.append("".join(map(str, bits)))
    return words


def right_old_third_obstruction(snapshot, right, final, cut, sign):
    """Check every possible old closing original before and after the crossing."""
    old = complement(right["full"], sign)
    one, zero = 1 ^ sign, sign
    right_feeds = all_feeds(right)
    domains = {h: tuple(b for b in BITS if snapshot.permits(merged(final, ((h, b),)), cut)) for _, h in right_feeds}
    assert all(values == (one,) for values in domains.values())
    assert all(dict(final)[m] == one for m, _ in right_feeds)
    allowed = [q for q in snapshot.labels if snapshot.permits(merged(old, ((q, one),)))
               and not snapshot.permits(merged(old, ((q, zero),)))]
    can_reverse = [q for q in allowed if snapshot.permits(merged(final, ((q, zero),)), cut)]
    assert not can_reverse
    assert snapshot.witness(merged(final, ((right["dropped"], zero),)), cut, True) is None
    local = merged(old, ((h, zero if i == 1 else one) for i, (_, h) in enumerate(right_feeds)))
    local_witness = snapshot.witness(local, cut, True)
    assert local_witness is not None
    return {"right_hidden_domains_after_cut_under_combined_originals": domains,
            "all_possible_old_closing_originals_for_this_sign": allowed,
            "old_closing_originals_that_can_reverse_after_cut": can_reverse,
            "isolated_right_old_signed_return_raw_hex": hex(local_witness)}


def main():
    path = ARTIFACTS / "grouped_stream2_39_original_panels.json.gz"
    spread_bytes = path.read_bytes()
    doc = json.loads(gzip.decompress(spread_bytes))
    candidate, = (r for r in doc["passing_candidates"] if r["rank"] == RANK)
    assert candidate["family"] == "AA"
    source = doc["source_receipt"]
    archive = ROOT / source["path"]
    archive_bytes = archive.read_bytes()
    assert sha256(archive_bytes).hexdigest() == source["sha256"]
    chronicle = json.loads(archive_bytes)
    row, = (r for r in chronicle["snapshots"] if r["original_n"] == doc["n"] == 39)
    assert row["roster"] == doc["base"] and row["roster_sha256"] == doc["base_sha256"]
    s = Snapshot(row)
    try:
        assert list(s.labels) == source["physical_name_for_original_index"]
        assert list(map(list, s.roster)) == chronicle["all_retained_raw_knots"][:source["birth_count"]]
        assert len(s.roster) == source["birth_count"] == 101
        parents = validate_receipt(s, candidate)["parents"]
        canonical = s.pins(candidate["signed_original_pins"])
        roles = tuple(feed for parent in parents for feed in all_feeds(parent))
        drops = tuple(parent["dropped"] for parent in parents)
        mask_names = drops + tuple(h for _, h in roles)
        cut_ids = tuple(c for p in parents for c in p["cuts"])
        assert drops == (34, 33) and roles[5] == (33, 59) and cut_ids[5] == 4
        sign_rows = []
        for sign in BITS:
            fixed = complement(canonical, sign)
            old = merged(fixed, ((name, 1 ^ sign) for name in drops))
            original = s.physical_state(candidate["complete_originals_hex"][sign])
            cut_rows = []
            for slot, item in enumerate(candidate["cut_originals_hex"]):
                cut = item["lower_index"]
                assert cut == cut_ids[slot]
                archived = s.physical_state(item["states_hex"][sign])
                hidden = tuple((h, (i != slot) ^ sign) for i, (_, h) in enumerate(roles))
                strict = merged(old, hidden)
                local = merged(fixed, (hidden[slot], hidden[slot ^ 1]))
                old_lift = s.witness(strict, cut, True)
                masks = original_masks(s, fixed, mask_names, cut)
                archive_word = "".join(map(str, state_word(archived, mask_names)))
                assert archive_word in masks
                cut_row = {"lower_index": cut, "raw_knot": s.roster[cut], "raw_archived_hex": hex(archived),
                           "archived_bits_on_drops_then_hidden": archive_word, "all_true_cut_patterns": masks,
                           "old_drops_only_true_return": hex_or_none(s.witness(old, cut, True)),
                           "own_and_crossed_hidden_true_return": hex_or_none(s.witness(local, cut, True)),
                           "all_hidden_signs_true_return": hex_or_none(s.witness(merged(fixed, hidden), cut, True)),
                           "all_hidden_signs_and_old_drops_true_return": hex_or_none(old_lift),
                           "physical_four_source_and_reimposition": old_source_reimposition(s, parents, old, slot, cut, sign)}
                if slot == 5:
                    assert old_lift is None and cut_row["own_and_crossed_hidden_true_return"] is None
                    assert masks == ["0111111111" if sign == 0 else "1000000000"]
                    assert not cut_row["physical_four_source_and_reimposition"]["literal_four_sources"]
                    cut_row["right_old_closing_obstruction"] = right_old_third_obstruction(s, parents[1], fixed, cut, sign)
                else:
                    assert old_lift is not None
                    assert cut_row["physical_four_source_and_reimposition"]["literal_four_sources"]
                    assert cut_row["physical_four_source_and_reimposition"]["reimpose_same_parent_crossed_older_reading"]
                cut_rows.append(cut_row)
            sign_rows.append({"combined_original_pins": fixed, "raw_archived_intact_hex": hex(original), "cuts": cut_rows})
    finally:
        s.close()
    receipt = {"rank": RANK, "archive_sha256": sha256(spread_bytes).hexdigest(), "source": source, "physical_parents": parents,
               "physical_feeders_in_cut_order": roles, "physical_substituted_older_distinctions": drops,
               "true_cut_pattern_raw_name_order": mask_names, "both_signs": sign_rows}
    (HERE / "lower_39positive.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("Both signs checked: seven strict original lifts, one registered A closing obstruction")


if __name__ == "__main__":
    main()
