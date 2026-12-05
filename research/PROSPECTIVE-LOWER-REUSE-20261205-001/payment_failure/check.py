"""Audit the family of possible payments at group 6 birth 24 using only written knots."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from survivors import check as check_survivors


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = "PROSPECTIVE-LOWER-REUSE-20261205-001"
DATA = ROOT / "artifacts" / SCOPE / (SCOPE + "-E001_fresh_growth")
SEAL = "205ebdbc6c475c4e595f9eeefed7f463042c886f"
FILES = {
    "donors/group-6.json": "a5532abf856733b41af26ee6832effd3d2e5843e3ca0c40cc2eb0363e64494f3",
    "later/group-6.json": "ca03939119758d50c988e36307324dbeba96151303bdcbc0504706f017cc6f27",
    "source-control/group-6.json.gz": "e2adbd8c0537ee0ff89a2d3834371f34446b8219bfb41cd572d7d4c7246de107",
    "summary/group-6.json": "1a32c62e5067dd5f6438513a309cb40d43a71df0a0c239b1a2d49b699ccc06e3",
}


def read(name):
    raw = (DATA / name).read_bytes()
    assert sha256(raw).hexdigest() == FILES[name]
    return json.loads(gzip.decompress(raw) if name.endswith(".gz") else raw)


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def pairs(roster):
    return {p for k in roster for p in combinations(sorted(k), 2)}


def public_pairs(roster, private):
    """Drop private identities, then undo the reserved three-name gap in the paid numbering."""
    def undo(x):
        return x if x < private[0] else x - 3
    return {tuple(map(undo, p)) for p in pairs(roster) if not set(p).intersection(private)}


def main():
    source = read("source-control/group-6.json.gz")
    saved = read("later/group-6.json")
    summary = read("summary/group-6.json")
    base = tuple(map(tuple, read("donors/group-6.json")["base"]))
    births = tuple(map(tuple, saved["births"][:62]))
    chosen = source["funded"]["selection"]
    old = summary["source"]
    q, m, d = tuple(old["quartet"]), births[0], base[1]
    assert old["source_birth"] == 1 and old["starting_index"] == 1 and tuple(old["source_knot"]) == m
    assert (q, m, d) == ((0, 8, 9, 21), (8, 10, 18), (0, 11, 22))
    b24 = births[23]
    assert b24 == (11, 22, 26) and set(b24).isdisjoint(m) and len(base) == 32
    actual_offers = [e for e in saved["accepted_events"] if e["birth"] <= 24]
    assert [(e["birth"], tuple(e["knot"])) for e in actual_offers] == list(enumerate(births[:24], 1))
    assert (actual_offers[-1]["raw_draw"], tuple(actual_offers[-1]["held_pair"]), actual_offers[-1]["third"]) == (68, (11, 22), 26)
    lower = base[:1] + base[2:]
    paid_candidates = list(combinations(b24, 2))
    actual_pre = base + births[:23]
    cut_pre = lower + births[:23]
    origins = [("starting", j) for j in range(len(base))] + [("birth", j) for j in range(1, 24)]
    lookup = []
    for p in paid_candidates:
        donors = [{"origin": tag, "index": i, "knot": k} for (tag, i), k in zip(origins, actual_pre, strict=True)
                  if set(p) <= set(k)]
        lookup.append({"payer": p, "intact_donors": donors, "donors_after_D_removed": [
            a for a in donors if (a["origin"], a["index"]) != ("starting", 1)]})
    assert lookup[0]["intact_donors"] == [{"origin": "starting", "index": 1, "knot": d}]
    assert not any(v["intact_donors"] for v in lookup[1:])
    assert not any(v["donors_after_D_removed"] for v in lookup)

    # All syntax-eligible sources, including any that their own whole-stage or intermediate
    # payment tests might disqualify. A necessary-payment obstruction on this set covers all.
    first = pairs(base)
    compare = pairs(cut_pre)
    private = (27, 28, 29)
    r, p, new_q = private
    shifted = tuple(tuple(v if v < r else v + 3 for v in k) for k in births[1:23])
    templates = []
    for h in m:
        for t in (v for v in m if v != h):
            for c in range(27):
                first_pair = tuple(sorted((t, c)))
                if c in set(m) | set(q) or first_pair not in first:
                    continue
                four = ((t, c, r), (c, r, p), (r, p, new_q), (p, new_q, h))
                assert first_pair in pairs(lower)
                assert public_pairs(four, private) == {first_pair}
                # This branch retains true M. The private substitution is confined to the D-repaid branch.
                paid_cut_pre = lower + four + (m,) + shifted
                pub = public_pairs(paid_cut_pre, private)
                assert pub == compare and not pub.intersection(paid_candidates)
                templates.append({"h": h, "t": t, "c": c, "only_real_sponsor_pair": first_pair,
                                  "available_birth24_payers": sorted(pub.intersection(paid_candidates))})
    assert len(templates) == 22 and len({tuple(z["only_real_sponsor_pair"]) for z in templates}) == 11
    assert any((z["h"], z["t"], z["c"]) == (chosen["h"], chosen["t"], chosen["c"]) for z in templates)
    # This also rules out rescuing the identical roster by nominating another historical payer.
    earlier_donors = []
    for index, event in enumerate(actual_offers[:23]):
        previous = lower + births[:index]
        payer = tuple(event["held_pair"])
        assert payer in pairs(previous)
        earlier_donors.append({"birth": index + 1, "drawn_pair": payer, "still_held_in_lower_cut": True})
    assert summary["paid_endpoint"]["omit_starting"]["first_unpaid_birth"] == 24
    surviving = check_survivors(base, births)
    assert surviving["passes"] and surviving["original_sets_complement"]
    for word in ("0100", "1011"):
        signed = surviving["readouts"][word]
        assert signed["original_input_count"] == signed["same_input_survivor_count"] == 68
        assert signed["lost_word_after_state_hex"] is None and not signed["missing_same_input_sibling_hex"]
    return {"kind": "post_stop_payment_explanation", "group": 6, "result_seal": SEAL, "files_sha256": FILES,
            "source_quartet": q, "source_M": m, "source_birth": 1, "D": d, "D_original_index": 1,
            "stopped_prefixes": {"payment_through_birth": 24, "survival_through_birth": 62},
            "historical_birth24": actual_offers[-1], "pre24_intact_sha256": stamp(actual_pre),
            "pre24_omit_D_sha256": stamp(cut_pre), "pre24_pair_donors": lookup,
            "all_earlier_original_payments_survive_D_removal": earlier_donors,
            "prospectively_selected_coordinates": {k: chosen[k] for k in ("h", "t", "c", "replaced")},
            "ordered_templates_before_whole_stage_checks": templates,
            "number_of_syntactically_eligible_templates": len(templates),
            "counts_by_h": dict(Counter(z["h"] for z in templates)),
            "distinct_first_public_pairs": sorted({z["only_real_sponsor_pair"] for z in templates}),
            "could_fund_birth24_in_omit_D": 0, "extra_public_pairs_supplied_in_omit_D": [],
            "condition_for_a_different_control": "Supply at least one of (11,22), (11,26), (22,26) in an earlier retained "
                   "knot after erasing D; independently prove lawful payment, gates, and matched real-state extensions.",
            "same_input_survival_at_birth62": surviving}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    result = main()
    path = HERE / "receipt.json"
    encoded = json.dumps(result, indent=2) + "\n"
    if args.verify:
        assert path.read_text() == encoded
    else:
        path.write_text(encoded)
    print("0 of", len(result["ordered_templates_before_whole_stage_checks"]),
          "could fund birth 24; the exact signed survival census is in", path.name)
