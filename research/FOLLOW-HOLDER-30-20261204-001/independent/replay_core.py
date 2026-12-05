"""Independent replay of the saved holder-30 branch and exact original-word timelines."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195, Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR_SCOPE = "LOWER-AND-REPEAT-20261204-001"
PRIOR = ROOT / "research" / PRIOR_SCOPE / "independent"
sys.path.insert(0, str(PRIOR))
from followup_audit import FOLLOWUP_SEAL, FOLLOWUP_SHA
from lower import INPUTS, admitted, atomic_record, clauses, exact, model, names, pins, require
from replication import ARTIFACT as OLD_ARTIFACT, git, git_bytes, independent_raw, prefix_gates, ref, setup
from transfer_core import solo_formula
from referee import projected_holder, signed_twins
sys.path.pop(0)


HOLDER = 30
ANCHOR = 198
HORIZON = 600
SEED = 202612040900000
RAW_OFFSET = 753
FULL_INPUT_MASK = (1 << len(INPUTS)) - 1
SCOPE = HERE.parent.name


def restore_archived():
    selection_receipt, chosen, base, stream = setup()
    archive = json.loads(git_bytes(OLD_ARTIFACT / "replication/followup.json", FOLLOWUP_SEAL, FOLLOWUP_SHA))
    selected = exact.raw_knots(chosen["births"])
    attained = exact.raw_knots(archive["births"])
    require(archive["terminal_birth"] == len(attained) == ANCHOR and archive["holder"] == HOLDER and archive["seed"] == SEED
            and attained[:len(selected)] == selected and exact.raw_knots(archive["base"]) == base
            and archive["complete_seed_counts"]["raw_offers"] == RAW_OFFSET and len(base) == 33 and tuple(archive["trigger_knot"]) == attained[-1],
            "The established raw branch must end at the one sealed birth 198")
    raw = ref(archive["new_offers"], FOLLOWUP_SEAL)
    raw["refusals"] = ref(archive["refusals"], FOLLOWUP_SEAL)["records"]
    suffix = attained[len(selected):]
    replay = independent_raw(stream, suffix, raw, len(selected), 570)
    setup_counts = selection_receipt["complete_raw_setup_replay"][0]["draw_replay"]["draw_and_disposition_counts"]
    full_counts = dict(Counter(setup_counts) + Counter(replay["draw_and_disposition_counts"]))
    full_counts = {key: full_counts.get(key,0) for key in archive["complete_seed_counts"]}
    require(tuple(stream.roster) == base + attained and exact.stamp(stream.roster) == archive["stage_sha256"]
            and full_counts == archive["complete_seed_counts"] and full_counts["raw_offers"] == RAW_OFFSET,
            "The raw replay does not restore the exact full 198-stage context and seed state")
    return stream, base, attained, {"sealed_archive_sha256": FOLLOWUP_SHA, "stage_sha256": archive["stage_sha256"],
            "raw_setup_draws": 570, "raw_endpoint_followup_draws": 183, "archived_raw_rng_consumed": RAW_OFFSET,
            "next_raw_position": RAW_OFFSET + 1, "seed_state_sha256": exact.stamp(stream.rng.getstate()), "archived_raw_counts": full_counts,
            "old_followup_verified": replay, "old_followup_prefix_gates": prefix_gates(base + selected, suffix, len(selected))}


def baseline_identity(base, births):
    before = projected_holder(base + births[:-1], HOLDER)
    after = projected_holder(base + births, HOLDER)
    prior = json.loads((OLD_ARTIFACT / "replication/endpoint_census.json").read_bytes())["observations"]
    rows = [[key, m, after.get(key, 0)] for key, m in sorted(before.items())]
    require(prior["source_sha256"] == FOLLOWUP_SHA and before.keys() == after.keys()
            and exact.stamp(rows) == prior["ordered_projection_sha256"] and len(after) == 754 and Counter(after.values()) == {1:317, 2:317, 3:120},
            "The exact starting cohort on 198 does not match the prior scientific endpoint")
    return after


def holder_boundary(base, prefix, suffix):
    held = base + prefix
    cold = exact.reading_disagreement(held, INPUTS, HOLDER)
    require(cold is not None, "The archived holder is already globally determined")
    signed_twins(cold, held, HOLDER)
    end = held + suffix
    latest = exact.reading_disagreement(end, INPUTS, HOLDER)
    if latest is not None:
        change = signed_twins(latest, end, HOLDER)
        return {"determining_birth": None, "first_post_determination_use": None, "terminal_ambiguous_pair_hex": latest,
                "terminal_pair_original_word_hex": hex(int(latest[0],16) & FULL_INPUT_MASK), "terminal_pair_different_names": [x for x in names(end) if change >> x & 1]}
    lo, hi = 1, len(suffix)
    while lo < hi:
        mid = (lo + hi) // 2
        if exact.reading_disagreement(held + suffix[:mid], INPUTS, HOLDER) is None:
            hi = mid
        else:
            lo = mid + 1
    earlier, trigger = held + suffix[:lo - 1], suffix[lo-1]
    witness = exact.reading_disagreement(earlier, INPUTS, HOLDER)
    require(witness is not None and exact.reading_disagreement(earlier + (trigger,), INPUTS, HOLDER) is None
            and set(trigger) <= set(names(earlier)), "The asserted first determining law is not an all-old transition at adjacent prefixes")
    signed_twins(witness, earlier, HOLDER)
    with Cadical195(bootstrap_with=list(clauses(earlier + (trigger,)))) as solver:
        require(all(solver.solve(assumptions=pins((HOLDER,), str(i))) for i in (0,1)), "Determination was assigned on an empty or constant domain")
    later = next((i for i,k in enumerate(suffix[lo:], ANCHOR + lo + 1) if HOLDER in k), None)
    return {"determining_birth": ANCHOR + lo, "determining_knot": trigger, "first_post_determination_use": later,
            "using_knot": suffix[later-ANCHOR-1] if later else None, "opposing_pair_just_before_hex": witness}


def validate_end(clock, suffix, determination, later_use):
    require(0 < len(suffix) <= HORIZON and (determination, later_use) == (clock["determining_birth"], clock["first_post_determination_use"])
            and len(suffix) + ANCHOR == (later_use if later_use is not None else ANCHOR + HORIZON), "The actual stream stops later or earlier than the frozen end")
    if later_use is not None:
        require(determination is not None and later_use > determination, "The determining birth itself is not an eligible later use")


def cohort_transition(before, after, scope):
    pairs = Counter((before.get(raw, 0), after.get(raw, 0)) for raw in scope)
    require(all(not b & ~a for a,b in pairs), "The later prefix creates a new holder sign or previously impossible original input")
    return [[a,b,n] for (a,b),n in sorted(pairs.items())]


def sign_timeline(start, suffix, prior, endpoint):
    """Find the exact first absent accepted prefix for each originally feasible sign."""
    latest = ANCHOR + len(suffix)
    first_guard = max(names(start + suffix)) + 2
    active = tuple(first_guard + i for i in range(len(suffix)))
    formula = list(clauses(start))
    for i, (guard, law) in enumerate(zip(active, suffix, strict=True)):
        formula.extend((-guard, *rule) for rule in clauses((law,)))
        if i:
            formula.append((-guard, active[i-1]))
    result = []
    witnesses = []
    calls = 0
    with Glucose3(bootstrap_with=formula) as solver:
        for raw, start_mask in sorted(prior.items()):
            paired = [None, None]
            end = endpoint.get(raw, 0)
            for bit in (0, 1):
                if not start_mask & (1 << bit):
                    paired[bit] = ANCHOR
                    continue
                fixed = pins(INPUTS, exact.as_word(raw, INPUTS)) + pins((HOLDER,), str(bit))
                def feasible(time):
                    nonlocal calls
                    calls += 1
                    chosen = () if time == ANCHOR else (active[time-ANCHOR-1],)
                    return solver.solve(assumptions=fixed + chosen)

                if end & (1 << bit):
                    require(feasible(latest), "A reported surviving original sign has no terminal completion")
                    if start_mask == 3:
                        final = start + suffix
                        state = model(solver) & ((1 << (max(names(final)) + 1)) - 1)
                        require(state & FULL_INPUT_MASK == raw and (state >> HOLDER) & 1 == bit and all(admitted(state, law) for law in final),
                                "A direct signed survivor model fails full raw validation")
                        witnesses.append({"original": raw, "holder_sign": bit, "last_feasible_birth": latest, "full_state_hex": hex(state), "lost": False})
                    continue
                lo, hi = ANCHOR + 1, latest
                while lo < hi:
                    mid = (lo + hi) // 2
                    if feasible(mid):
                        lo = mid + 1
                    else:
                        hi = mid
                require(not feasible(lo) and feasible(lo-1), "The recorded one-sign loss fails its neighboring SAT boundary")
                earlier = start + suffix[:lo-ANCHOR-1]
                require(set(suffix[lo-ANCHOR-1]) <= set(names(earlier)), "A newly introduced distinction is credited with removing an older input and sign")
                if start_mask == 3:
                    state = model(solver) & ((1 << (max(names(earlier)) + 1)) - 1)
                    require(state & FULL_INPUT_MASK == raw and (state >> HOLDER) & 1 == bit and all(admitted(state, law) for law in earlier),
                            "A last-feasible lost-sign model fails full raw validation")
                    witnesses.append({"original": raw, "holder_sign": bit, "last_feasible_birth": lo-1, "full_state_hex": hex(state), "lost": True})
                paired[bit] = lo
            result.append([raw, start_mask, *paired, end])
    return {"columns": ["raw_original", "mask_at_198", "first_absent_0", "first_absent_1", "terminal_mask"],
            "rows": result, "ordered_rows_sha256": exact.stamp(result), "already_absent_before_observation_marker": ANCHOR,
            "full_state_witnesses_for_the_120_open_initial_words": witnesses, "incremental_sat_assumption_queries": calls}


def classify_solo(stage, terminal_masks):
    pairs, solo_cnf = solo_formula(stage, HOLDER)
    rows = []
    with Cadical195(bootstrap_with=solo_cnf) as solver:
        for raw in sorted(w for w, mask in terminal_masks.items() if mask == 3):
            if solver.solve(assumptions=pins(INPUTS, exact.as_word(raw, INPUTS))):
                zero = model(solver)
                pair = (zero, zero ^ (1 << HOLDER))
                signed_twins(pair, stage, HOLDER)
                require(zero & FULL_INPUT_MASK == raw and (zero >> HOLDER) & 1 == 0,
                        "The two signed models must preserve every distinction except the holder")
                states = list(map(hex, pair))
            else:
                states = None
            rows.append({"word": raw, "solo_full_pair_hex": states})
    classifications = {r["word"]: r["solo_full_pair_hex"] is not None for r in rows}
    require(all(classifications[w] is classifications.get(w ^ FULL_INPUT_MASK) for w in classifications),
            "Original-word complementation does not preserve solo-change feasibility")
    solo_count = sum(classifications.values())
    return {"counts": {"solo": solo_count, "needs_other_names": len(classifications) - solo_count},
            "required_unlike_partner_pairs": pairs, "terminal_open_word_classifications": rows}


def solo_obstruction(base, births):
    cycle = (5, 22, 10, 37, 55)
    needed = [tuple(sorted((a,b,HOLDER))) for a,b in zip(cycle, cycle[1:] + cycle[:1], strict=True)]
    dates = [births.index(law) + 1 for law in needed]
    first = max(dates)
    require(len(cycle) % 2 == 1 and len(cycle) == len(set(cycle)) and first < ANCHOR,
            "The finite list does not certify incompatible partner differences before the anchor")
    previous = base + births[:first-1]
    _, formula = solo_formula(previous, HOLDER)
    with Cadical195(bootstrap_with=formula) as solver:
        require(solver.solve(), "The odd-cycle completion is later than the first global solo obstruction")
        raw = model(solver)
        opposing = (raw, raw ^ (1 << HOLDER))
        signed_twins(opposing, previous, HOLDER)
    _, formula = solo_formula(base + births[:first], HOLDER)
    with Cadical195(bootstrap_with=formula) as solver:
        require(not solver.solve(), "A completion satisfies every partner difference in the odd cycle")
    return {"first_global_solo_impossibility": first, "first_holder_birth": next(i for i,law in enumerate(births, 1) if HOLDER in law),
            "partner_disequality_odd_cycle": cycle, "forcing_knots_in_cycle_order": [[i,k] for i,k in zip(dates,needed,strict=True)],
            "explicit_solo_pair_at_preceding_birth_hex": list(map(hex, opposing))}


def original_report(base, prefix, suffix, clock):
    baseline = baseline_identity(base, prefix)
    ending = base + prefix + suffix
    masks = projected_holder(ending, HOLDER)
    cohort_transition(baseline, masks, baseline.keys() | masks.keys())
    ages = sign_timeline(base + prefix, suffix, baseline, masks)
    original_open = {raw for raw, m in baseline.items() if m == 3}
    middle = {"whole_original_domain": cohort_transition(baseline, masks, baseline), "initially_open_120": cohort_transition(baseline,masks,original_open)}
    disappeared = [r for r in ages["rows"] if r[1] == 3 and r[-1] == 0]
    first_loss_histogram = sorted(Counter(min(a,b) for _,_,a,b,m in disappeared if a != b).items())
    erased_after_resolution = sum(n for _,n in first_loss_histogram)
    named = {0x003a53f, 0x003a53f ^ FULL_INPUT_MASK}
    determination = clock["determining_birth"]
    if determination is not None:
        full = prefix + suffix
        pre = projected_holder(base + full[:determination-1], HOLDER)
        post = projected_holder(base + full[:determination], HOLDER)
        middle["determining_birth_full_domain"] = cohort_transition(pre, post, baseline)
    return {"feasible_at_198_and_endpoint": [len(baseline), len(masks)], "open_at_endpoint": sum(m == 3 for m in masks.values()),
            "cohort_transitions": middle, "exact_first_sign_loss_ledger": ages, "terminal_solo_or_joint": classify_solo(ending, masks),
            "archived_solo_obstruction": solo_obstruction(base, prefix),
            "initially_open_then_erased": {"total": len(disappeared), "both_signs_lost_at_same_birth": len(disappeared) - erased_after_resolution,
                                           "temporarily_resolved_then_erased": erased_after_resolution,
                                           "first_resolution_histogram_among_erased_inputs": first_loss_histogram},
            "earlier_named_words": [[hex(raw), a, absent0, absent1, b] for raw,a,absent0,absent1,b in ages["rows"] if raw in named]}


def calibrate():
    _, base, prefix, info = restore_archived()
    opening = baseline_identity(base, prefix)
    check = holder_boundary(base, prefix, ())
    require(check["determining_birth"] is None and len(opening) == 754, "The saved stage calibration fails")
    atomic_record(HERE / "baseline.json", {"raw_replay": info, "baseline_holder_sign_counts": dict(Counter(opening.values())),
                                           "baseline_word_identities_sha256": exact.stamp(sorted(opening.items())), "global_opposition": check})
    print(HERE / "baseline.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("calibrate",))
    parser.parse_args()
    calibrate()
