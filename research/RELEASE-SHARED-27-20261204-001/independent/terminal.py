"""Verify the terminal continuation of the sealed single-draw milestone."""

import argparse
from collections import Counter
import gzip
import json

from pysat.solvers import Cadical195

from endpoint import (ARTIFACT, HERE, INPUTS, ROOT, atomic_record, compare_domains, exact, projected_holder, projected_port,
                      require, signed_twins)
from milestone import (MARK, MARK_COMMIT, MARK_SHA, checked_seal, cohort_from_875, git, historical_ledger,
                       load_milestone, scopes)
from selection_audit import failed_offer, match_trace_row, prefix_gates
from semantic_gate import admitted, clauses, model, pins
from stream import AFTER_WINDOW, BASE_BIRTH, HOLDER, Stream, restore_draws


FOLLOWUP = ARTIFACT / "stream/followup.json"
FOLLOWUP_SHA = "c3974655971c44566ab55394618161085b3f9a139b54730f3783c621421ec2e8"
FOLLOWUP_COMMIT = "8805fbe6521a8a5275bb5c07c7648dd7b09aca53"


def load_terminal():
    marker, base, marked = load_milestone()
    git("merge-base", "--is-ancestor", MARK_COMMIT, FOLLOWUP_COMMIT)
    require(not git("ls-tree", MARK_COMMIT, "--", str(FOLLOWUP.relative_to(ROOT))), "The follow-up record predates its stated milestone seal")
    checked_seal(MARK, FOLLOWUP_COMMIT, MARK_SHA)
    record = json.loads(checked_seal(FOLLOWUP, FOLLOWUP_COMMIT, FOLLOWUP_SHA))
    full = exact.raw_knots(record["births"])
    hit = marker["milestone_birth"]
    require((record["milestone_seal_commit"], record["milestone_stage_sha256"], record["milestone_birth"], record["milestone_knot"],
             record["branch_seed"], record["branch_rng_started_after"], record["branch"], record["holder"],
             record["committed_selected_record"]["sha256"]) ==
            (MARK_COMMIT, marker["prefix_stage_sha256"], hit, marker["milestone_knot"], marker["branch_seed"], BASE_BIRTH,
             marker["branch"], HOLDER, MARK_SHA), "The terminal record diverges from its committed prospective choice")
    require(full[:hit] == marked and exact.raw_knots(record["base"]) == base
            and (exact.stamp(base), exact.stamp(full), exact.stamp(base + full))
            == tuple(record[k] for k in ("base_sha256", "births_sha256", "stage_sha256")),
            "The terminal roster inserts, omits or reorders frozen prior laws")
    return marker, record, base, marked, full


def checked_attachment(reference):
    path = ROOT / reference["file"]
    raw = checked_seal(path, FOLLOWUP_COMMIT, reference["sha256"])
    return json.loads(gzip.decompress(raw) if path.name.endswith(".gz") else raw)


def stop_positions(base, full, mark):
    end = base + full
    opposing = exact.reading_disagreement(end, INPUTS, HOLDER)
    if opposing is not None:
        signed_twins(opposing, end, HOLDER)
        return {"first_determination": None, "first_later_use": None, "terminal_independent_opposition": opposing}
    lo, hi = mark, len(full)
    while lo < hi:
        mid = (lo + hi) // 2
        if exact.reading_disagreement(base + full[:mid], INPUTS, HOLDER) is None:
            hi = mid
        else:
            lo = mid + 1
    just_before = base + full[:lo - 1]
    preceding = exact.reading_disagreement(just_before, INPUTS, HOLDER)
    require(preceding is not None and exact.reading_disagreement(just_before + (full[lo - 1],), INPUTS, HOLDER) is None,
            "The first functional stage does not bracket the actual opposing-pair boundary")
    signed_twins(preceding, just_before, HOLDER)
    use = next((i for i, law in enumerate(full[lo:], lo + 1) if HOLDER in law), None)
    return {"first_determination": lo, "first_later_use": use, "opposition_just_before_determination": preceding}


def timeline(record, base, full):
    mark = record["milestone_birth"]
    result = stop_positions(base, full, mark)
    det, use = result["first_determination"], result["first_later_use"]
    require((det, use) == (record["determined_at"], record["use"]) and (not use or det is not None and use > det)
            and record["terminal_birth"] == len(full) == (use or mark + AFTER_WINDOW)
            and record["max_additional_accepted_births"] == AFTER_WINDOW
            and record["additional_accepted_births"] == len(full) - mark,
            "The continuation did not stop at its first eligible later use or its one 600-birth cap")
    incidences = []
    for birth, law in enumerate(full[mark - 1:], mark):
        if HOLDER not in law:
            continue
        before, after = bool(det and birth > det), bool(det and birth >= det)
        incidences.append((birth, list(law), before, after))
    claimed = [(r["birth"], r["knot"], r["determined_before"], r["determined_after"]) for r in record["incidences_from_milestone"]]
    require(incidences == claimed, "An actual incident knot is missing, misplaced or misclassified after the marker")
    reported = checked_attachment(record["stage_evidence"])
    require([r[0] for r in reported["rows"]] == list(range(mark, len(full) + 1)), "The signed prefix ledger is incomplete")
    prior_pairs = 0
    for birth, width, pair in reported["rows"]:
        stage = base + full[:birth]
        require(width == exact.names(stage)[-1] + 1 and (pair is None) == bool(det and birth >= det),
                "A signed prefix has the wrong raw width, termination or determination status")
        if pair is not None:
            signed_twins(pair, stage, HOLDER)
            require(tuple((int(state, 16) >> HOLDER) & 1 for state in pair) == (0, 1), "An opposing pair reverses the raw holder signs")
            prior_pairs += 1
    require(record["determination_proof"] is None if det is None else record["determination_proof"] is not None,
            "The reported determination proof status contradicts the independent clock")
    for birth, row in record["milestone_and_endpoint"].items():
        stage = base + full[:int(birth)]
        require(exact.stamp(stage) == row["stage_sha256"] and len(stage) == row["knots"], "A snapshot does not match the exact prior roster")
        if row["opposition"]:
            signed_twins(row["states_hex"], stage, HOLDER)
            require((int(row["states_hex"][0], 16) & ((1 << len(INPUTS)) - 1)) == int(row["original_hex"], 16),
                    "A snapshot's common original-input identity differs")
    return result | {"observed_holder_incidences": incidences, "opposing_prefix_pairs_verified": prior_pairs,
                     "eligible_controls": use is not None}


def raw_resume(marker, record, base, marked, full):
    mark = marker["milestone_birth"]
    seed = marker["branch_seed"]
    origin = base + marked[:-1]
    stream = Stream(origin, seed)
    first = stream.draw()
    require(first.knot == marked[-1] and not first.repeat and first.omits_27_at_126,
            "Resuming the selected seed fails to reproduce its accepted first raw draw")
    version, bits, gaussian = stream.rng.getstate()
    require([version, list(bits), gaussian] == marker["fallback_selection"]["rng_state_after_first_draw"],
            "Resuming from the mark changes the exact committed random state")
    stream.accept(first)
    raw = checked_attachment(record["ordered_post_milestone_offers"])
    trace = raw["rows"]
    require((raw["seed"], raw["rng_started_after_birth"], raw["raw_offset"], raw["last_preceding_accepted_birth"])
            == (seed, BASE_BIRTH, 1, mark) and raw["raw_sha256_compact_json"] == exact.stamp(trace),
            "The post-mark raw trace changed its existing RNG state, offset or order")
    suffix = full[mark:]
    totals, reason_counts = Counter(), Counter()
    selected_refusals = []
    for j, offer, verdict, matched in restore_draws(stream, suffix, len(trace)):
        absolute = mark + matched + (verdict != "accepted")
        row = trace[j - 1]
        match_trace_row(j + 1, absolute, offer, verdict, row)
        totals[verdict] += 1
        reason_counts[verdict + "_" + str(row[-1])] += 1
        if verdict == "rejected" and HOLDER in offer.knot:
            selected_refusals.append({"raw_offer": j + 1, "next_birth": absolute, "knot": offer.knot,
                                      "independent_defect": failed_offer(tuple(stream.roster), offer.knot)})
    require(tuple(stream.roster) == base + full, "The resumed draws do not construct its ordered terminal roster")
    observed = {"raw_offers": len(trace), "repeat_offers": totals["repeat"], "accepted_births": totals["accepted"],
                "rejected_offers": totals["rejected"], "accepted_fresh": reason_counts["accepted_fresh"],
                "accepted_word_scan": reason_counts["accepted_word_scan"],
                "rejected_three_held_laws": reason_counts["rejected_three_held_laws"], "rejected_word_scan": reason_counts["rejected_word_scan"]}
    require(observed == raw["counts"] == record["after_milestone_counts"], "The reconstructed draw counts differ from the saved trace")
    return {"same_rng_state_after_mark": True, "traced_draws": observed, "rejected_offers_containing_126_retested": selected_refusals,
            "other_rejections_not_retested": totals["rejected"] - len(selected_refusals)}


def freedom(stage, projected, compared_partners=(28, 87)):
    incident = [law for law in stage if HOLDER in law]
    pairs = [tuple(x for x in law if x != HOLDER) for law in incident]
    open_words = {word for word, mask in projected.items() if mask == 3}
    height = max(exact.names(stage)) + 1
    cnf = list(clauses(stage))
    for a, b in pairs:
        cnf.extend(((a + 1, b + 1), (-a - 1, -b - 1)))
    cnf.append((-HOLDER - 1,))
    solo = []
    representative = None
    roles = (*compared_partners, HOLDER)
    with Cadical195(bootstrap_with=cnf) as solver:
        for raw in sorted(open_words):
            pinned = pins(INPUTS, exact.as_word(raw, INPUTS))
            if solver.solve(assumptions=pinned):
                a = model(solver)
                b = a ^ (1 << HOLDER)
                require(signed_twins((a, b), stage, HOLDER) == 1 << HOLDER and not a & (1 << HOLDER)
                        and b.bit_length() <= height, "The proposed solo model differs on a different raw name")
                solo.append(raw)
                if representative is None:
                    representative = [hex(a), hex(b)]
    more = []
    with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
        for raw in sorted(open_words - set(solo)):
            fixed = pins(INPUTS, exact.as_word(raw, INPUTS))
            witnesses = {}
            for word in exact.ALL3:
                if solver.solve(assumptions=fixed + pins(roles, word)):
                    state = model(solver)
                    require(all(admitted(state, law) for law in stage) and exact.as_word(state, roles) == word
                            and state & ((1 << len(INPUTS)) - 1) == raw, "The independent two-companion table has an invalid raw completion")
                    witnesses[word] = hex(state)
            left = [w for w in witnesses if w[-1] == "0"]
            right = [w for w in witnesses if w[-1] == "1"]
            require(left and right, "An open input is missing a holder sign in its complete table")
            distance = min(sum(a != b for a,b in zip(u[:-1], v[:-1], strict=True)) for u in left for v in right)
            changed_every_pair = [name for i, name in enumerate(compared_partners) if all(u[i] != v[i] for u in left for v in right)]
            more.append({"raw_input": raw, "original_hex": f"0x{raw:07x}", "table_names": roles, "allowed_words": sorted(witnesses),
                         "minimum_changed_partners": distance, "changed_in_every_opposite_pair": changed_every_pair,
                         "full_witnesses": witnesses})
    return {"incident_partner_pairs": pairs, "open_inputs": len(open_words), "solo_inputs": len(solo),
            "solo_original_word_identities": solo, "example_solo_pair": representative, "companion_inputs": more}


def word_audit(record, base, full):
    mark, terminal = record["milestone_birth"], len(full)
    all_old = historical_ledger()
    saved = cohort_from_875(all_old)
    found = {i: projected_holder(base + full[:i], HOLDER) for i in (BASE_BIRTH, mark, terminal)}
    require(found[BASE_BIRTH] == saved, "The post-mark input accounting does not begin at the archived exact domain")
    rows = {"columns": ["raw_original_input", "mask_at_875", "mask_at_milestone", "mask_at_terminal"],
            "rows": [[k, mask, found[mark].get(k, 0), found[terminal].get(k, 0)] for k, mask in sorted(saved.items())]}
    assessed = {str(age): freedom(base + full[:age], found[age]) for age in (mark, terminal)}
    occurrences = []
    for item in record["incidences_from_milestone"][1:]:
        age = item["birth"]
        old, new = base + full[:age - 1], base + full[:age]
        law = full[age - 1]
        words_before, words_after = projected_holder(old, HOLDER), projected_holder(new, HOLDER)
        raw_before, raw_after = projected_port(old, law), projected_port(new, law)
        require(tuple(raw_before) == exact.ALL3 and tuple(raw_after) == exact.NAE3, "An actual new incident law disagrees with the eight-to-six port projection")
        occurrences.append({"birth": age, "law": law, "input_transition": compare_domains(words_before, words_after),
                            "raw_words_before": list(raw_before), "raw_words_after": list(raw_after),
                            "eligible_reading_use": item["determined_before"]})
    return {"at_mark": compare_domains(saved, found[mark]), "at_terminal": compare_domains(saved, found[terminal]),
            "mark_to_terminal": compare_domains(found[mark], found[terminal]),
            "fixed_cohorts_at_mark": scopes(all_old, saved, saved, found[mark]), "fixed_cohorts_at_end": scopes(all_old, saved, saved, found[terminal]),
            "companion_and_solo_replay": assessed, "exact_original_word_masks": rows, "actual_raw_occurrences": occurrences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("clock", "words"))
    args = parser.parse_args()
    marker, record, base, marked, full = load_terminal()
    if args.part == "clock":
        result = {"timeline": timeline(record, base, full), "raw_replay": raw_resume(marker, record, base, marked, full),
                  "prefixes": prefix_gates(base + marked, full[len(marked):], len(marked))}
    else:
        result = word_audit(record, base, full)
    path = HERE / ("terminal_" + args.part + ".json")
    atomic_record(path, {"terminal_committed_sha256": FOLLOWUP_SHA, "selection_commit": MARK_COMMIT,
                         "terminal_commit": FOLLOWUP_COMMIT, "independent": result})
    print(path)


if __name__ == "__main__":
    main()
