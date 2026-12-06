"""Reconcile the complete released physical and signed before/after records."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
from subprocess import run

from clock389 import ARTIFACTS, checked_trace, frozen_inputs, path
from origin389 import GROUPS, MARK, Q, R, ROOT, S, S_WORDS, STAGE_SHA, WORDS, digest, git_bytes, origin, read_at, require, save
from chronology370 import names, native_pairs
from payment381 import audit_layout
from read389 import GUARDS, MODES, TEN, liveness, old_source_sign, scan
from relations370 import FLIP, Project, blocked, held, literal_state, mask, obeys, word
from replay385 import NATIVE, equal
from source389 import ROLE, ROUTES, omit
from transfer381 import ORIGINAL_MASK


RENAMED = NATIVE | {"omit_65": "bare_X", "fresh_true_65": "framed_X_true", "fresh_null_65": "framed_X_neutral"}
RESTORED = {"omit_65": "remove_65", "fresh_null_65": "remove_65", "bare_K": "remove_58",
            "fresh_null": "remove_58", "omit_D": "omit_D", "omit_J": "omit_J"}
LOGICAL = ("aligned_sign", "all_intact_siblings", "immediate_only_S", "fixed_h_and_44_switch_46",
           "older_58_only_R", "lower_only_Q", "introducing_only_Q")


def exact_model(h, roster, axis=(), value="", *, scope=None):
    v = int(h, 16)
    bound = mask(names(roster)) if scope is None else scope
    require(v & ~bound == 0, "An issued state assigns a name not yet held")
    literal_state(v, roster, axis, value)
    return v


def check_lift(private, lifted, physical, full_names):
    v = exact_model(lifted, private.paid)
    require(word(v, private.names(full_names)) == word(physical, full_names), "The issued lift changes some real bit")


def signed_tables(raw, cuts, issued, live, target, totals):
    full_names = sorted(names(raw))
    scope = mask(full_names)
    for label, record in issued.items():
        role = RENAMED.get(label, label)
        b = live.get(role)
        prior = raw if ROLE[role] == "intact" else cuts[ROLE[role]][0]
        require((b is not None) == record["paid_reached"], "An issued signed table revives a stopped branch")
        if b is not None:
            require(b.bare == prior, "An issued signed table changes another physical law")
            audit_layout(b)
        for mode, sheet in record["target"].items():
            loc = MODES[mode]
            with Project(prior, blocked(*loc) if loc else ()) as direct:
                equal(sorted(direct.table(target)), sorted(sheet["raw"]), "exact literal target word table")
            totals["tables"] += 1
            for s, witness in sheet["raw"].items():
                x = exact_model(witness, prior, target, s, scope=scope)
                require(loc is None or word(x, loc[0]) not in loc[1], "A claimed raw table fails the sole source exclusion")
                totals["states"] += 1
                if b is not None:
                    check_lift(b, sheet["lifts_of_raw_witnesses"][s], x, full_names)
                    totals["states"] += 1
            if b is not None:
                axis = b.names(target)
                paid_loc = None if loc is None else (b.names(loc[0]), loc[1])
                with Project(b.paid, blocked(*paid_loc) if paid_loc else ()) as fitted:
                    equal(sorted(fitted.table(axis)), sorted(sheet["paid"]), "exact paid target word table")
                totals["tables"] += 1
                for s, witness in sheet["paid"].items():
                    x = exact_model(witness, b.paid, axis, s)
                    require(paid_loc is None or word(x, paid_loc[0]) not in paid_loc[1], "A paid table fails the sole reimposition")
                    totals["states"] += 1


def gates_of(actual, sign):
    groups = actual["signed_literal_cuts"]
    siblings = actual["intact_original_siblings"][sign]["all_have_sibling"]
    local = actual["same_original_mates_65"][sign]["counts"]
    older = actual["older_same_original_mates_58"][sign]["counts"]
    aligned = old_source_sign(actual["axes"], sign, "remove_65") is not None
    gates = {"aligned_sign": aligned, "all_intact_siblings": siblings,
             "immediate_only_S": aligned and groups["remove_65"]["exclusive_S_only"], "fixed_h_and_44_switch_46": local["strict_same_h_mate"] > 0,
             "older_58_only_R": aligned and groups["remove_58"]["exclusive_R_only"], "lower_only_Q": aligned and groups["omit_D"]["exclusive_Q_only"],
             "introducing_only_Q": aligned and groups["omit_J"]["exclusive_Q_only"], "older_fixed_h_and_46_switch_44": older["strict_same_h_mate"] > 0,
             "older_released_h_and_fixed_46_switch_44": older["strict_but_h_released"] > 0}
    raw = all(gates[k] for k in LOGICAL)
    strong = raw and gates["older_fixed_h_and_46_switch_44"]
    a, t = actual["status"]["paid_14"], actual["status"]["paid_10"]
    return gates | {"raw_primary": raw, "stronger_raw": strong, "all_fourteen_paid": a, "governing_ten_paid": t,
                    "primary": raw and a, "ten_only_complete": raw and t and not a, "stronger_primary": strong and a}


def certificate_siblings(claim, own, stage, axes, sign, live, total):
    codes = {"same": "sibling", "changed_retained": "requires_retained_grown_change", "erased": "erased"}
    full_names = sorted(names(stage))
    equal(claim["grown_assignment_order"], own["grown_assignment_order"], "grown option order of the complete-original siblings")
    equal({r["original_input"]: r["class"] for r in claim["rows"]}, {u: codes[k] for u, k in own["by_original"].items()},
          "exact complete-original sibling, retained reversal or erasure classes")
    for r in claim["rows"]:
        u = r["original_input"]
        prior = exact_model(r["before"], stage[:-1], axes, sign)
        require(prior & ORIGINAL_MASK == int(u, 16), "The old physical model changes its alleged original input")
        equal(sorted(own["witnesses"][u]["intact_grown_options"]), sorted(r["intact_grown_assignments"]), "all signed grown assignments per complete original")
        total["states"] += 1
        for w, text in r["intact_grown_assignments"].items():
            x = exact_model(text, stage, own["grown_assignment_order"], w)
            require(x & ORIGINAL_MASK == int(u, 16), "An intact grown-option witness changes the initial original word")
            total["states"] += 1
        if r["after_sibling"] is not None:
            x = exact_model(r["after_sibling"], stage, axes, own["sibling"])
            require(x & ORIGINAL_MASK == int(u, 16), "A paid sibling changes an original input")
            total["states"] += 1
            for role, model in r.get("paid_true_sibling_lifts", {}).items():
                check_lift(live[RENAMED.get(role, role)], model, x, full_names)
                total["states"] += 1


def certificate_returns(issued, own, stage, cuts, axes, sign, live, totals):
    full_names = sorted(names(stage))
    scope = mask(full_names)
    source_aligned = old_source_sign(axes, sign, "remove_65") is not None
    for role, claim in issued.items():
        native_role = RENAMED.get(role, role)
        marked = RESTORED[role]
        local, gone = cuts[marked]
        should = own["literal_complete_original_restorations"][marked][sign]
        equal(sorted(should), sorted(claim["originals"]), "complete-original restoration under the designated single cut")
        source_axes, _ = ROUTES[marked]
        aligned = old_source_sign(axes, sign, marked) if source_aligned else None
        require(claim["expected_source_word"] == aligned and claim["count"] == len(should) and len(gone) == 1,
                "An issued restoration uses the opposite source orientation or removes another law")
        tagged = own["signed_literal_cuts"][marked]
        exclusive = tagged["exclusive_" + GUARDS[marked]]
        equal(claim["reimposing_source_blocks_all"], exclusive, "reimposition of the relevant earlier reading alone")
        equal(claim["aligned_only"], aligned is not None and exclusive, "all returning states use the aligned source sign")
        equal(claim["paid_reached"], native_role in live, "signed restoration chronology")
        for u, details in claim["originals"].items():
            true = exact_model(details["raw"], local, axes, sign, scope=scope)
            require(true & ORIGINAL_MASK == int(u, 16) and not obeys(true, (mask(gone[0]),)),
                    "The signed original assignment does not require its claimed literal omission")
            equal((word(true, S), word(true, R), word(true, Q)), (details["S"], details["R"], details["Q"]), "the witnessed earlier readings")
            totals["states"] += 1
            if native_role in live:
                paid = live[native_role]
                admitted = exact_model(details["paid_model"], paid.paid, paid.names(axes), sign)
                require(admitted & ORIGINAL_MASK == int(u, 16), "A matched paid original differs in its complete original word")
                check_lift(paid, details["paid_lift"], true, full_names)
                totals["states"] += 2
        if claim.get("aligned_bypass") is not None:
            bypass = exact_model(claim["aligned_bypass"], local, axes, sign, scope=scope)
            require(word(bypass, source_axes) != aligned, "A claimed bypass satisfies the aligned source sign")
            totals["states"] += 1


def certificate_switch(issued, mates, stage, axes, sign, slot, live, cuts, total, recent):
    moving, anchor, h = (46, 44, axes[slot]) if recent else (44, 46, axes[slot])
    original = {n: sign[axes.index(n)] for n in (moving, anchor, h)}
    ordered = (46, 44, h)
    target = tuple(original[n] if n != moving else original[n].translate(FLIP) for n in ordered)
    formerly = tuple(original[n] for n in ordered)
    maps = {r["original_input"]: r for r in issued["rows"]}
    equal(sorted(maps), sorted(mates["originals_and_intact_options"]), "all returning originals with their exact switch alternatives")
    source = "remove_65" if recent else "remove_58"
    truth, null = ("framed_X_true", "framed_X_neutral") if recent else ("framed_true", "framed_neutral")
    full_names = sorted(names(stage))
    counts = Counter()
    for u, row in maps.items():
        allowed = mates["originals_and_intact_options"][u]["allowed_46_44_h"]
        bits = tuple(tuple(w) for w in allowed)
        outcomes = {"intact_fixed_h_and_reversed": target in bits,
                    "intact_released_h_and_reversed": any(b[:2] == target[:2] for b in bits),
                    "intact_released_h_without_reversal": any(b[:2] == formerly[:2] for b in bits)}
        restored = exact_model(row["restoration"], cuts[source][0], axes, sign, scope=mask(full_names))
        require(restored & ORIGINAL_MASK == int(u, 16), "A saved fixed-original switch starts at another original")
        total["states"] += 1
        for key, possible in outcomes.items():
            equal(row[key] is not None, possible, "fixed or released holder switch")
            if row[key] is not None:
                x = exact_model(row[key], stage)
                read = tuple(word(x, ordered))
                require(x & ORIGINAL_MASK == int(u, 16) and read in bits, "A saved switch fails exact original identity or the intact stage")
                if key == "intact_fixed_h_and_reversed":
                    require(read == target, "A fixed-h witness changes the held anchor")
                else:
                    require(read[:2] == (target if key == "intact_released_h_and_reversed" else formerly)[:2],
                            "A released-h witness fails its named reversal probe")
                total["states"] += 1
        for role, text, raw in ((null, row.get("paid_null_restoration"), restored),
                                (truth, row.get("paid_true_fixed_h_and_reversed"),
                                 None if row["intact_fixed_h_and_reversed"] is None else int(row["intact_fixed_h_and_reversed"], 16))):
            if text is not None:
                check_lift(live[role], text, raw, full_names)
                total["states"] += 1
        released = outcomes["intact_released_h_and_reversed"]
        counts.update(fixed_h_admits_reversal=outcomes["intact_fixed_h_and_reversed"], released_h_admits_reversal=released,
                      released_h_requires_reversal=released and not outcomes["intact_released_h_without_reversal"])
    equal(counts, issued["counts"], "per-sign held-g and released-holder reversal counts")


def read_exact(case, births, actual, claim, before_paid, after_paid, total):
    for key in ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "words"):
        equal(actual[key], claim[key], "exact loss identity and chronology")
    require(claim["canonical"]["is_knot"] and actual["native_K1_K3"]["is_knot"], "A canonical proof result differs")
    stage, cuts = omit(case, births)
    pre_stage, pre_cuts = omit(case, births[:-1])
    axes, slot = actual["axes"], actual["slot"]
    signed_tables(pre_stage, pre_cuts, claim["paid_and_literal_tables"]["before"], before_paid, axes, total)
    signed_tables(stage, cuts, claim["paid_and_literal_tables"]["after"], after_paid, axes, total)
    gates = {}
    for s in actual["words"]:
        peer = claim["signed"][s]
        gates[s] = gates_of(actual, s)
        equal(gates[s], peer["gates"], "all signed evidence gates, including the stronger older variant")
        equal(old_source_sign(axes, s, "remove_65"), peer["source_sign"], "source alignment of the measured word")
        certificate_siblings(peer["intact_siblings"], actual["intact_original_siblings"][s], stage, axes, s, after_paid, total)
        certificate_returns(peer["restorations"], actual, stage, cuts, axes, s, after_paid, total)
        for recent, received, local in ((True, "immediate_65_fixed_originals", "same_original_mates_65"),
                                        (False, "older_58_fixed_originals", "older_same_original_mates_58")):
            certificate_switch(peer[received], actual[local][s], stage, axes, s, slot, after_paid, cuts, total, recent)
    both = {k: all(r[k] for r in gates.values()) for k in next(iter(gates.values()))}
    equal(both, claim["gates"], "the paired-sign result")
    require(both["primary"] == claim["primary"] == actual["status"]["primary_14"], "A witnessed primary class differs")
    total["exact_candidate_certificates"] += 1
    return both, gates


def compare_fork(case, claim):
    require(claim["start"] == MARK and claim["fork_stage_sha256"] == STAGE_SHA, "An issued reading ran from a different physical fork")
    equal(sorted(RENAMED.get(x, x) for x in claim["primary_paid_roles"]), sorted(case["roots"]), "all fourteen enrolled chronological roles")
    equal(sorted(RENAMED.get(x, x) for x in claim["governing_ten_roles"]), sorted(TEN), "the original governing seven and three matched new roles")
    equal({k: digest(case["roots"][RENAMED.get(k, k)].arm.paid) for k in claim["initial_paid_stage_sha256"]},
          claim["initial_paid_stage_sha256"], "independently constructed fourteen ordered root rosters")
    equal(sorted(claim["control_roles"]), sorted(claim["primary_paid_roles"]), "the complete list of declared omissions")
    for label, entry in claim["control_roles"].items():
        name = RENAMED.get(label, label)
        erased = tuple(case["stage"][i] for i in entry["omitted_ordered_indices"])
        equal(erased, entry["omitted_physical_knots"], "frozen role's omission identities")
        equal(tuple(k for k in case["stage"] if k not in erased), case["roots"][name].arm.bare, "physical laws retained in the role")
        require(entry["required_for_all_fourteen_stop"] and entry["governing_ten"] == (name in TEN),
                "A paid arm was silently moved into or out of the governing comparisons")
    policy = claim["configuration"]
    for k, v in (("S", S), ("Q", Q), ("R", R), ("S_words", S_WORDS), ("Q_words", WORDS), ("R_words", WORDS), ("slots", (1, 3))):
        equal(policy[k], v, "the exact marked source readings and retained slots")


def source_open(row):
    result = {}
    for label, cut in RESTORED.items():
        values = row[cut]["source_signs"]
        result[label] = [old_source_sign(S, s, cut) for s in values]
        result[label].sort()
    return result


def check_payments(live, expected, step, law, total):
    for label, proposal in step["arms"].items():
        role = RENAMED.get(label, label)
        ex = expected["paid_moves"][role]
        equal(ex["passes"], proposal["passes"], "per-prefix exact-paid role decision")
        if role not in live:
            require(proposal["reason"] == "already_stopped" and proposal["first_failure"]["birth"] == ex["stopped_at"],
                    "A failed paid history continues or changes its earliest refusal")
            continue
        arm = live[role]
        candidate = arm.names(law)
        pairs = sorted(set(combinations(candidate, 2)) & native_pairs(arm.paid))
        sponsors = [{"held_pair": pair, "third": next(iter(set(candidate) - set(pair))),
                     "donors": [{"index": i, "knot": k} for i, k in enumerate(arm.paid) if set(pair) < set(k)]}
                    for pair in pairs]
        equal(sponsors, proposal["aliases"], "exactly available payers and their complete sponsorship")
        equal((candidate, ex["payer"], ex["before_sha256"], ex["uses_recorded_payer"]),
              (proposal["mapped_knot"], proposal["required_payer"], proposal["before_sha256"], proposal["drawn_used"]),
              "the translated actual payer and its submitted whole-stage law")
        attempted = arm.paid + (candidate,)
        if "gate" in proposal:
            gate = proposal["gate"]
            equal((gate["ordered_stage_sha256"], gate["passes"]), (digest(attempted), ex["passes"]), "the ordered whole-stage gate")
            if not gate["passes"]:
                t, w = tuple(gate["missing_triple"]), gate["missing_word"]
                require(set(t) <= names(attempted) and (t not in attempted or len(set(w)) == 2), "The rejected paid proposal cites an unrequired word")
                with Project(attempted) as solver:
                    require(solver.obtain(t, w) is None, "An issued paid rejection cites an allowed ternary word")
        if ex["passes"]:
            live[role] = arm.append(law)
        else:
            del live[role]
        total["live_paid_attempts"] += 1


def certify(case, suffix, own, issued):
    compare_fork(case, issued)
    live = {k: v.arm for k, v in case["roots"].items()}
    totals = Counter(dict.fromkeys(issued["tally"], 0))
    signed_totals = Counter(dict.fromkeys(issued["signed_tally"], 0))
    evid = Counter()
    source_before = source_open(liveness(case, case["births"]))
    first_closes = {}
    candidates, independent_losses = {}, {}
    for row in issued["losses"]:
        candidates.setdefault(row["birth"], []).append(row)
    for row in own["exact_losses"]:
        independent_losses.setdefault(row["birth"], []).append(row)
    require(candidates.keys() == independent_losses.keys(), "An issued exact candidate is absent from the independently reconstructed ages")
    for i, (own_event, shown, step, law) in enumerate(zip(own["prefixes"], issued["prefixes"], issued["retained_steps"], suffix, strict=True), 1):
        older, age = dict(live), MARK + i
        require(own_event["birth"] == shown["birth"] == step["birth"] == age, "The read or paid histories differ in absolute age")
        equal((own_event["law"], own_event["payer"]), (shown["knot"], shown["payer"]), "the physical law and paid pair at each prefix")
        equal((own_event["law"], own_event["payer"]), (step["knot"], step["payer"]), "the chronology of the translated payout")
        equal(own_event["eligible"], shown["eligible_holders"], "all strictly later actual uses of fresh distinctions")
        equal(own_event["panels"], shown["panels"], "all exact signed word masks, including zero-loss readings")
        equal((own_event["14"], own_event["14"], own_event["10"]), (shown["all_primary_paid"], shown["all_fourteen_paid"], shown["governing_ten_paid"]),
              "fourteen and ten chronological gate counts")
        source_after = source_open(own_event["source_liveness"])
        equal(source_before, shown["source_signs_open_before"], "availability of each earlier source sign before the next write")
        equal(source_after, shown["source_signs_open"], "availability of each earlier source sign after the write")
        for label, supported in source_after.items():
            if not supported:
                first_closes.setdefault(label, age)
        totals.update(physical_births=1, watched_holder_births=bool(own_event["eligible"]), paid_births=own_event["14"],
                      all_fourteen_paid_births=own_event["14"], governing_ten_paid_births=own_event["10"],
                      panels=len(own_event["panels"]), changed=sum(bool(r["words_lost"]) for r in own_event["panels"]),
                      exact=len(independent_losses.get(age, ())), viable_source_sign_births=all(source_after.values()),
                      paid_and_source_sign_births=all(source_after.values()) and own_event["14"])
        check_payments(live, own_event, step, law, evid)
        all_births = case["births"] + suffix[:i]
        for a, b in zip(independent_losses.get(age, ()), candidates.get(age, ()), strict=True):
            by_pair, by_sign = read_exact(case, all_births, a, b, older, live, evid)
            totals.update(by_pair)
            for sign in by_sign.values():
                signed_totals.update(sign)
        source_before = source_after
    equal(first_closes, issued["source_word_first_closed"], "first source-sign closures")
    for label, first in issued["first_failures"].items():
        independent = own["first_failed_paid_comparisons"].get(RENAMED.get(label, label))
        equal(first is None, independent is None, "first permanent comparison refusal status")
        if first:
            equal((first["birth"], first["required_payer"], first["mapped_knot"], first["before_sha256"]),
                  (independent["birth"], independent["payer"], independent["law"], independent["before_sha256"]), "first refusal and exact translated offer")
    equal(totals, issued["tally"], "chronological and scientific tally")
    equal(signed_totals, issued["signed_tally"], "every signed scope and its candidate count")
    return totals, signed_totals, evid, first_closes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    parser.add_argument("--through", choices=GROUPS, type=int, required=True)
    options = parser.parse_args()
    release, through = options.seal, options.through
    stops = [read_at(release, path(g, "stop")) for g in range(through + 1)]
    design, code = stops[0]["design_seal"], stops[0]["code_seal"]
    inputs = frozen_inputs(design, code, release)
    case = origin()
    totals, signed_totals, evidence_counts = Counter(), Counter(), Counter()
    findings = []
    for g, stop in enumerate(stops):
        require(stop["code_seal"] == code and stop["design_seal"] == design, "An opened seed changes the executable or registered design")
        physical = read_at(release, path(g, "physical"))
        suffix, payers, clock = checked_trace(case, g, physical, stop)
        own = scan(case, suffix, payers)
        claim = read_at(release, path(g, "readings"))
        require(claim["end"] == stop["end"] and claim["decision"] == stop["winner"], "The issued signed and physical stopping times differ")
        count, signed, evid, closures = certify(case, suffix, own, claim)
        win = own["chosen"]
        if win:
            winning, = [r for r in own["exact_losses"] if r["axes"] == win["axes"] and r["birth"] == win["birth"]]
            win = win | {"all_fourteen_paid": True, "governing_ten_paid": True, "stronger_older": winning["status"]["stronger_14"]}
        equal(win, stop["winner"], "first verified signed and paid stop")
        require(win is None or g == through, "A later seed was opened after the verified first witness")
        verdict = clock["dispositions"]
        count.update(new_offers=clock["raw_draws"], accepted=len(suffix), rejected=verdict.get("rejected", 0), repeated_offers=verdict.get("repeat", 0),
                     streams=1, new_distinctions=len(names(case["stage"] + suffix)) - 48,
                     births_with_exact_loss=len({r["birth"] for r in own["exact_losses"]}))
        for_rollup = [{k: r[k] for k in ("birth", "knot", "payer", "axes", "holder_birth", "words", "status")}
                      | {"same_original_mates_65": {s: v["counts"] for s, v in r["same_original_mates_65"].items()},
                         "older_same_original_mates_58": {s: v["counts"] for s, v in r["older_same_original_mates_58"].items()}}
                      for r in own["exact_losses"]]
        input_bytes = {path(g, kind): sha256(git_bytes(release, path(g, kind))).hexdigest() for kind in ("physical", "readings", "stop")}
        saved = save(f"stream-{g}-referee.json.gz", {"seal": release, "clock": clock, "archive_sha256": input_bytes, "stop": stop,
                     "all_independent_readings": own, "verified_count": count, "signed_count": signed, "certified_evidence_counts": evid}, compressed=True)
        findings.append({"group": g, "stop": stop, "counts": count, "evidence": saved, "closures": closures,
                         "first_paid_refusals": own["first_failed_paid_comparisons"], "exact": for_rollup})
        totals.update(count)
        signed_totals.update(signed)
        evidence_counts.update(evid)
        print(g, dict(count), dict(evid), saved, flush=True)
    summary = f"{ARTIFACTS}/summary.json"
    if run(["git", "cat-file", "-e", f"{release}:{summary}"], cwd=ROOT, capture_output=True).returncode == 0:
        presented = read_at(release, summary)
        if presented["streams_reached"] == len(stops):
            equal(totals, presented["counts"], "published aggregate")
            equal(signed_totals, presented["signed_counts"], "published aggregate by sign")
    print(save("replay_referee.json", {"science_seal": release, "design_seal": design, "executed_code_seal": code,
                                     "frozen_inputs": inputs, "counts": totals, "signed_tallies": signed_totals,
                                     "issued_evidence_instances": evidence_counts, "streams": findings, "no_new_raw_draws": True}))


if __name__ == "__main__":
    main()
