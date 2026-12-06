"""Read the next helper-free pair of births using only the canonical birth-66 rosters."""

from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
I = "GROWN-RECURSION-20261205-001I"
I_SEAL = "b97c22714f"
I_FILE = f"research/{I}/independent/census66_referee.json.gz"
I_SHA = "b4f09be66f007aaf2c428cc7019cb393e9b1f2a016aee885e5b5000ea1e1e058"
SOURCE_AXES = (45, 48, 44, 46)
SOURCE_WORDS = ("0000", "1111")
RETAINED = (45, 44, 46)
RETIRING = 48
EARLIER_HOLDER = 47
INCOMING = 49
ORIGINAL_CEILING = 27
READINGS = tuple(f"{i:03b}" for i in range(8))

sys.path.insert(0, str(ROOT / "research" / I / "independent"))
from source398 import W, W_WORDS, matched_N, opening, origin
from chronology370 import native_pairs
from pilot394 import fresh_obstruction, spellings
from relations370 import FLIP, Project, blocked, digest, git_bytes, held, require, word
from retained_originals import gate


def sealed_paths():
    blob = git_bytes(I_SEAL, I_FILE)
    require(sha256(blob).hexdigest() == I_SHA, "The I source collection does not match its independent receipt")
    report = json.loads(gzip.decompress(blob))
    expected = list(product(((1, 47), (19, 47)), (44, 45, 46)))
    observed = []
    for item in report["qualified"]:
        close = item["fully_checked_closing"]
        require(not item["observed_draw"] and tuple(close["payer"]) == (47, 48)
                and item["all_grown_closing_knot"] and len(close["panels"]) == 1
                and all(x["passes"] for x in close["payments"].values()), "An archived winner changes its legal undrawn status")
        panel = close["panels"][0]
        require(tuple(panel["axes"]) == SOURCE_AXES and tuple(panel["words"]) == SOURCE_WORDS,
                "One of the six archived histories has a different final reading")
        observed.append((tuple(item["intro"]["pair"]), close["third"]))
    require(observed == expected, "The full six preexisting source records do not match their registered order")
    return report["qualified"]


@cache
def source66():
    candidates = sealed_paths()
    base = opening()
    representative = candidates[0]
    historical = tuple(map(tuple, representative["physical_laws"]))
    paid = (tuple(representative["intro"]["pair"]), tuple(representative["fully_checked_closing"]["payer"]))
    require(historical == ((1, 47, 48), (44, 47, 48)) and paid == ((1, 47), (47, 48)),
            "The canonical b66 does not use the first independent I spelling")
    stage = base["stage"] + historical
    compare = {k: a.clone() for k, a in base["arms"].items()}
    for birth, (law, payer) in enumerate(zip(historical, paid, strict=True), 65):
        require(all(a.write(birth, law, payer, exact=True)["passes"] for a in compare.values()),
                "A fixed archived write did not pass every inherited paid history")
    r = representative["fully_checked_closing"]
    require(digest(stage[:-1]) == r["payments"]["physical"]["before_sha256"] and tuple(r["knot"]) == stage[-1] and len(stage) == 100,
            "The b66 roster does not reproduce the archived ordered physical gate")
    old = origin()
    matched, local = matched_N(stage[:-1], historical[-1], paid[-1], old["source"], old["repeated"], SOURCE_AXES)
    require(matched is not None and local["first_success"]["rank"] == 2
            and local["first_success"]["anchors"] == (0, 10), "The omitted-66 source cannot reproduce its registered private match")
    arms = {k: a.arm for k, a in compare.items()}
    arms |= {"omit_66": matched["omit_N"], "fresh_true_66": matched["fresh_true"], "fresh_null_66": matched["fresh_null"]}
    require(len(arms) == 23 and all(gate(a.paid)["passes"] for a in arms.values()), "An existing comparison lacks its whole-stage receipt")
    require(arms["physical"].bare == stage and arms["omit_66"].bare == arms["fresh_null_66"].bare == stage[:-1],
            "The latest matched neutral is supposed to remove exactly the last known knot")
    return base, stage, arms, local, historical


def value(word3, new_value):
    return word3[:1] + new_value + word3[1:]


def lift_panel(board, retained_word, new_value, added_pairs, old_pins=()):
    """An old model extends iff each named pair has an endpoint opposite the fresh value."""
    other = new_value.translate(FLIP)
    for chosen in product(*added_pairs):
        pinned = list(old_pins) + held(chosen, other * len(chosen))
        witness = board.obtain(RETAINED, retained_word, pinned)
        if witness is not None:
            return witness
    return None


def incoming_table(board, *added_pairs):
    return {value(r, s) for r in READINGS for s in "01" if lift_panel(board, r, s, added_pairs) is not None}


def intro_payments(arms, pair):
    checks = {}
    for label, arm in arms.items():
        mapped = arm.names(pair)
        donors = spellings(arm.paid).get(mapped, ())
        missing = fresh_obstruction(arm.paid, mapped) if donors else ()
        checks[label] = {"passes": bool(donors) and not missing, "donor_indices": donors, "fresh_required_word_obstructions": missing}
    return checks


def closing_spellings(before, opening, endpoints):
    available = native_pairs(before) | {(a, INCOMING) for a in opening}
    return tuple(p for p in combinations((*endpoints, INCOMING), 2) if p in available)


def previous_positive(base, historical):
    """Reproduce the known I result and its newest signed return without adding a knot."""
    intro, closing = historical[0][:2], historical[1][:2]
    prior = base["stage"]
    with Project(prior) as intact:
        require(len(incoming_table(intact, intro)) == 16
                and set(value(r, s) for r in READINGS for s in "01") - incoming_table(intact, intro, closing) == set(SOURCE_WORDS),
                "The old-model calculation cannot reproduce the positive licensed birth 66")
    raw = base["arms"]["omit_64"].arm.bare
    align = dict(zip(SOURCE_WORDS, W_WORDS, strict=True))
    witnesses = {}
    for v, expected in align.items():
        retained_word, fresh = v[:1] + v[2:], v[1]
        with Project(raw) as bare, Project(raw, blocked(W, (expected,))) as exclude:
            restored = lift_panel(bare, retained_word, fresh, (intro, closing))
            require(restored is not None and lift_panel(exclude, retained_word, fresh, (intro, closing)) is None
                    and word(restored, W) == expected, "The archived positive does not return through its correctly aligned old word")
            witnesses[v] = {"before_existing_witness": hex(restored), "source_word": expected}
    return {"all_six_archive_records": 6, "known_canonical_shapes": 1, "signed_omit_64_control": witnesses}


def forward_test(stage, arms):
    old_pairs = native_pairs(stage)
    paid_grown = sorted(pair for pair in old_pairs if pair[0] >= ORIGINAL_CEILING)
    grown_names = tuple(range(ORIGINAL_CEILING, INCOMING))
    bare_stage = arms["omit_66"].bare
    direct = {}
    shapes = []
    counts = Counter()
    with Project(stage) as intact, Project(bare_stage) as omit_latest:
        prior = {}
        for r in ("000", "111"):
            found = omit_latest.obtain(RETAINED, r)
            require(found is not None
                    and omit_latest.obtain(RETAINED, r, held((EARLIER_HOLDER,), r[0].translate(FLIP))) is None,
                    "The retained uniform sector no longer forces the older grown holder in the latest cut")
            prior[r] = {"forced_earlier_holder": EARLIER_HOLDER, "value": r[0], "existing_completion": hex(found),
                        "basis": {"older_reading": W, "older_excluded_word": r[:1] + r[0].translate(FLIP) + r[1:]}}
        for payer in paid_grown:
            initial = intro_payments(arms, payer)
            all_paid = all(row["passes"] for row in initial.values())
            before = incoming_table(intact, payer)
            counts.update(introductions=1, introductory_pair_omits_48=RETIRING not in payer,
                          whole_stage_legal_introductions=initial["physical"]["passes"], all_23_intro_payments=all_paid,
                          full_preclosing_readings=len(before) == 16, full_readings_with_all_23_intro_payments=len(before) == 16 and all_paid)
            row = {"intro_payer": payer, "old_donors": spellings(stage)[payer], "introduction": initial,
                   "preclosing_allowed": sorted(before), "uniform_zero_orientations": {}}
            direct[payer] = row
            if len(before) != 16:
                continue
            for s in "01":
                complement = s.translate(FLIP)
                forced = tuple(v for v in grown_names if lift_panel(intact, "000", s, (payer,), held((v,), complement)) is None)
                row["uniform_zero_orientations"][s] = {"forced_old_grown_values_equal_to_fresh": forced, "closing_partners": []}
                for endpoints in combinations(forced, 2):
                    spell = closing_spellings(stage, payer, endpoints)
                    if not spell:
                        continue
                    later = incoming_table(intact, payer, endpoints)
                    removed = tuple(sorted(before - later))
                    required = tuple(sorted((value("000", s), value("111", complement))))
                    detail = {"intro": payer, "closing_partners": endpoints, "closing_payers": spell, "lost": removed,
                              "all_23_intro_payable": all_paid, "closing_partners_wholly_within_retained": set(endpoints) <= set(RETAINED)}
                    row["uniform_zero_orientations"][s]["closing_partners"].append(detail)
                    counts.update(held_wholly_grown_closing_orientations=1, held_wholly_grown_closing_spellings=len(spell),
                                  extra_loss_when_both_partners_are_retained=set(endpoints) <= set(RETAINED))
                    if removed != required:
                        require(set(required) <= set(removed), "The old forced-partner condition missed a removed word")
                        continue
                    counts.update(exact_two_word_shapes=1, exact_shapes_without_retiring_in_intro=RETIRING not in payer,
                                  exact_shape_spellings=len(spell), exact_shapes_all_23_intro_payable=all_paid)
                    require(s == "0" and EARLIER_HOLDER in endpoints and len(set(endpoints) & set(RETAINED)) == 1,
                            "A shape survivor escapes the direct older-holder obstruction")
                    aligned = {}
                    for r, bit in (("000", s), ("111", complement)):
                        live_before = lift_panel(omit_latest, r, bit, (payer,), held((RETIRING,), r[0]))
                        after = lift_panel(omit_latest, r, bit, (payer, endpoints))
                        require(after is None, "A shaped old-name closing survives the newest literal deletion")
                        aligned[value(r, bit)] = {"required_old_66_word": value(r, r[0]),
                                                   "aligned_real_completion_before_close": None if live_before is None else hex(live_before),
                                                   "any_return_after_close": None}
                    paid_latest = closing_spellings(bare_stage, payer, endpoints) if initial["omit_66"]["passes"] else ()
                    common = tuple(p for p in spell if p in paid_latest)
                    counts.update(exact_shape_spellings_with_latest_intro_and_close_payer=len(common),
                                  shapes_with_no_return_in_latest_omission=1)
                    shapes.append(detail | {"same_actual_closing_payers_in_omit_66": common, "newest_signed_cut": aligned})
    require(counts["exact_two_word_shapes"] == counts["shapes_with_no_return_in_latest_omission"]
            and len(paid_grown) == counts["introductions"], "The source-only exhaustion leaves an unexamined physical support")
    return {"all_held_pairs": len(old_pairs), "grown_names": len(grown_names), "source_counts": dict(counts),
            "grown_introductions": tuple(direct.values()), "complete_target_shape_cases": shapes, "omit_66_uniform_preservation": prior,
            "eligible_immediate_helper_free_transfers": 0, "new_candidate_knots_written": 0, "new_proposals": 0}


def run():
    start = perf_counter()
    base, stage, arms, local, historical = source66()
    reconstructed = perf_counter()
    data = {"source_archive": {"commit": I_SEAL, "path": I_FILE, "sha256": I_SHA}, "source_stage_sha256": digest(stage),
            "fixed_historical_last_writes": historical, "newest_preparation": {"anchors": local["first_success"]["anchors"],
                                                                              "rank": local["first_success"]["rank"]},
            "prior_positive_control": previous_positive(base, historical), "no_helper_census": forward_test(stage, arms)}
    timing = {"source_reconstruction_s": reconstructed - start, "source_only_computation_s": perf_counter() - reconstructed}
    payload = {"evidence": data, "timing": timing}
    output = HERE / "source66.json.gz"
    raw = (json.dumps(payload, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    if output.exists():
        expected = json.loads(gzip.decompress(output.read_bytes()))["evidence"]
        require(expected == json.loads(raw)["evidence"], "The existing evidence changed")
    else:
        temporary = output.with_suffix(".tmp")
        temporary.write_bytes(gzip.compress(raw, mtime=0))
        temporary.replace(output)
    census = data["no_helper_census"]
    print(json.dumps({"path": str(output), "sha256": sha256(output.read_bytes()).hexdigest(),
                      "counts": census["source_counts"], "timing": timing}))


if __name__ == "__main__":
    run()
