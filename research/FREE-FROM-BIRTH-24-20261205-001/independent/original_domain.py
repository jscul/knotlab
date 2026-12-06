"""Compare exact intact original domains on the two saved target births."""

from collections import Counter

from fixed383 import fixed, read_at, require, save
from near58 import AGE, GROUP, K, SEAL
from paid_paths import all_arms, candidate_roster, raw_arm
from paired_reader import cut_rosters
from payment381 import audit_layout, matched_N
from relations370 import Project, digest, held, literal_state, mask, obeys, word
from repeat_as_intermediate import R as R58, T as T58, SIGNS as SIGNS58, stopped_tape
from source_parent import MARK as SOURCE99, parent as parent_99
from transfer381 import ORIGINALS


ORIGINAL_MASK = mask(ORIGINALS)
SEAL_114 = "893320812319eeeca43a27f781730c11c1330d80"


def originals(project, axes, value):
    """Block complete original assignments only, allowing the grown values to vary freely."""
    found = {}
    while (state := project.obtain(axes, value)) is not None:
        u = state & ORIGINAL_MASK
        require(u not in found, "The exact distinct-original comparison repeats an original assignment")
        found[u] = state
        project.sat.add_clause([-lit for lit in held(ORIGINALS, word(u, ORIGINALS))])
    return found


def compare(neutral, intact, target, holder_slot, signs, Q, R, older, immediate):
    bare, framed, frame_ids, lift = neutral["bare"], neutral["paid"], neutral["map"], neutral["lift"]
    original_anchors = tuple(v for i, v in enumerate(target) if i != holder_slot and v in ORIGINALS)
    retained_grown = tuple(v for i, v in enumerate(target) if i != holder_slot and v not in ORIGINALS)
    cases = {}
    immediate_ids = {}
    for lost in signs:
        with Project(bare) as off, Project(framed) as private, Project(intact) as active:
            returns = originals(off, target, lost)
            privates = originals(private, frame_ids(target), lost)
            require(returns and set(returns) == set(privates) and active.obtain(target, lost) is None,
                    "The neutral matched case changes its complete original projection or the target was not lost")
            immediate_ids[lost] = set(returns)
            rows = {}
            intact_joint = Counter()
            forced_retained = 0
            paired, erased = None, None
            for u, removed in sorted(returns.items()):
                pins = held(ORIGINALS, word(u, ORIGINALS))
                kept = active.obtain((), "", pins)
                inserted = lift(removed)
                require(obeys(inserted, tuple(map(mask, framed))) and word(inserted, frame_ids(target)) == lost
                        and inserted & ORIGINAL_MASK == u, "A fixed raw restoration lacks its complete private extension")
                require(not obeys(removed, (mask(immediate),)), "A returned immediate-cut state obeys the deleted law")
                raw_hex = literal_state(removed, bare, target, lost)
                record = {"intact_has_any_extension": kept is not None, "restored_Q": word(removed, Q), "restored_R": word(removed, R)}
                if kept is not None:
                    require(kept & ORIGINAL_MASK == u and obeys(kept, tuple(map(mask, intact)))
                            and word(kept, original_anchors) == word(removed, original_anchors),
                            "The intact witness changes the full original input or one of its retained anchors")
                    record.update(intact_Q=word(kept, Q), intact_R=word(kept, R))
                    if retained_grown:
                        g, = retained_grown
                        h = target[holder_slot]
                        support = tuple(w for w in ("00", "01", "10", "11") if active.obtain((g, h), w, pins) is not None)
                        require(support and word(kept, (g, h)) in support, "The projected intact pair omits an exact actual model")
                        intact_joint[support] += 1
                        record["intact_retained_grown_then_holder"] = support
                        g_old = word(removed, (g,))
                        forced_retained += all(w[0] != g_old for w in support)
                    if paired is None:
                        paired = {"original_input": hex(u), "complete_after_omission": raw_hex, "complete_intact": hex(kept),
                                  "complete_private_neutral": hex(inserted), "omitted_target_word": lost,
                                  "intact_target_word": word(kept, target), "retained_original_anchor_values": word(removed, original_anchors),
                                  **record}
                elif erased is None:
                    erased = {"original_input": hex(u), "complete_after_omission": raw_hex, "complete_private_neutral": hex(inserted),
                              "intact_at_this_complete_original": "UNSAT", **record}
                rows[hex(u)] = record
            live = sum(r["intact_has_any_extension"] for r in rows.values())
            cases[lost] = {"restoring_originals": len(rows), "also_present_intact": live, "excluded_from_intact": len(rows) - live,
                           "every_intact_extension_changes_retained_grown": forced_retained,
                           "intact_joint_counts": [{"allowed_words": a, "full_originals": c} for a, c in sorted(intact_joint.items())],
                           "per_original": rows, "complete_same_original_pair": paired, "complete_cut_only_example": erased,
                           "private_neutral_identical_original_ids": sorted(map(hex, privates))}
    a, b = signs
    require({u ^ ORIGINAL_MASK for u in immediate_ids[a]} == immediate_ids[b], "The full returned cohorts fail complementation")
    ancestor = {}
    for label, roster in older.items():
        report = {}
        for s in signs:
            with Project(roster) as cut, Project(intact) as full:
                got = originals(cut, target, s)
                survivors = [u for u in got if full.obtain((), "", held(ORIGINALS, word(u, ORIGINALS))) is not None]
            report[s] = {"returned": len(got), "also_present_intact": len(survivors), "complete_original_ids_sha256": digest(sorted(got))}
        ancestor[label] = report
    return {"target_axes": target, "omitted_immediate_law": immediate, "retained_original_anchors": original_anchors,
            "retained_grown": retained_grown, "both_signs": cases, "older_omissions": ancestor}


def case_58():
    root = fixed()
    births, payers, tape = stopped_tape(root)
    lower = root["base"]
    prior = lower + births[:K - 1]
    repeat = {"birth": K, "knot": births[K - 1]}
    matched, receipt = matched_N(prior, births[K - 1], payers[K - 1], root["source"], repeat, R58)
    require(matched is not None and receipt["first_success"]["anchors"] == (0, 10), "The established local K-matched source differs")
    off = matched["fresh_null"]
    for law in births[K:AGE]:
        off = off.append(law)
    audit_layout(off)
    cuts = {k: r for k, (r, _) in cut_rosters(lower, births, AGE, root["source"], repeat).items()}
    require(off.bare == cuts["omit_K"], "The neutral K fork changes the physical M or a retained suffix knot")
    older = {k: v for k, v in cuts.items() if k != "omit_K"}
    checked = compare({"bare": off.bare, "paid": off.paid, "map": off.names, "lift": off.lift}, lower + births, T58, 2, SIGNS58,
                      root["source"]["axes"], R58, older, births[K - 1])
    return checked | {"seal": SEAL, "terminal_birth": AGE, "only_read_recorded_prefix": tape["terminal_roster_sha256"],
                      "matched_anchors": receipt["first_success"]["anchors"]}


def case_114():
    root = parent_99()
    scope = "FREE-TWO-GENERATION-20261205-001"
    path = f"artifacts/{scope}/{scope}-E001_free/physical/group-1.json"
    stream = read_at(SEAL_114, path)
    require(stream["terminal_absolute_birth"] == 114 and stream["decision"]["axes"] == [60, 1, 45, 10],
            "The earlier transfer stops at another fixed reading")
    suffix = tuple(map(tuple, stream["births"]))
    current = root["births"] + suffix
    before, full = root["base"], root["base"] + current
    matched = all_arms()[0]["fresh_null"]
    private = candidate_roster(matched, suffix)
    raw = raw_arm(before, current, "omit_99")
    matched.verify(raw, private, truth_table=True)
    older = {k: raw_arm(before, current, k) for k in ("omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J")}
    result = compare({"bare": raw, "paid": private, "map": matched.mapped, "lift": matched.lift_bits}, full, (60, 1, 45, 10),
                     0, ("0000", "1111"), (0, 1, 6, 10), (0, 1, 45, 10), older, current[SOURCE99 - 1])
    return result | {"seal": SEAL_114, "terminal_birth": 114, "physical_stage_sha256": digest(full),
                     "matched_anchors": (4, 8)}


if __name__ == "__main__":
    rows = {"B383_birth_58": case_58(), "B379_birth_114": case_114()}
    for label, row in rows.items():
        print(label, {s: [x["also_present_intact"], x["restoring_originals"], x["every_intact_extension_changes_retained_grown"],
                           x["intact_joint_counts"]] for s, x in row["both_signs"].items()})
    print(save("original_domain_referee.json", {"new_draws": 0, "comparison": rows,
             "filter_test": "Restricting originals while preserving the entire intact original domain can remove only cut-only originals."}))
