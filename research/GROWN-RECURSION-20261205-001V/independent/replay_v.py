"""Check V's complete sealed stage inventory using literal payers and old-state fibers."""

from argparse import ArgumentParser
from functools import cache
from itertools import product
import json
import os
import resource
from time import perf_counter

from source_v import (A, DESIGN, ODD_PARTNERS, EVEN_PARTNERS, RETAINED, OLD_AXES, OLD_MISSING, START_HOLDER, SOURCE_AXES,
                      PARENT, cohort, digest, fits, equal, pins, sat, read, word, width, pairs_in,
                      check_layout, checked_append, layout_names, literal, bad_old_state, save, source, sign_fibers, union_modes, require)


SCREEN = "3ca1a2db8a65f1dc6d91cfe3adbc53e63217fc10"
SELECTED = "a91ecbde6af4de303c7931a7517f0e922d618ce2"
DIRECTORY = f"research/{PARENT}V/finite"
ROSTER_BIRTH = 56
RULES = tuple(product(ODD_PARTNERS, EVEN_PARTNERS))
PROTECTED_ORIGINALS = {4, 12, 23, 24}
ORIG_MASK = (1 << 27) - 1
ALPHABET = tuple(f"{i:04b}" for i in range(16))


def holder(step):
    return START_HOLDER + step


def axis(step):
    return RETAINED + (holder(step),)


def read_axis(step):
    return (28, holder(step), 32, 35)


def older_name(role):
    return role[:-2] + "56" if role.endswith("_58") else role


def flip(bit):
    return "1" if bit == "0" else "0"


def lost(sign, rung):
    return sign * 3 + (flip(sign) if rung % 2 else sign)


def archive_name(display):
    return display[0] + display[3] + display[1:3]


def state_word(value, roster, axes, target, orig=None):
    state = int(value, 16)
    require(state < 1 << width(roster) and fits(state, roster) and word(state, axes) == target
            and (orig is None or state & ORIG_MASK == int(orig, 16)), "An issued full state violates its direct signed reading, roster, or complete original input")
    return state


def match_captured_gate(shown, current, checked):
    if "gate" not in shown:
        require(not checked["passes"] and not checked["donors"], "A sponsored write omits its independent gate verdict")
        return None
    gate_data = shown["gate"]
    equal(gate_data["passes"], checked["passes"], "independent unpinned whole-stage decision")
    after = current + (checked["law"],)
    if checked["passes"]:
        equal(gate_data["ordered_stage_sha256"], digest(after), "the complete checked stage was the declared chronological roster")
        return None
    probe, failed = tuple(gate_data["missing_triple"]), gate_data["missing_word"]
    require(probe not in after or len(set(failed)) == 2, "A purported gate defect is a required exclusion of a written knot")
    with sat(current) as before, sat(after) as trial:
        require(not trial.solve(assumptions=pins(probe, failed)), "A reported missing required word has a full countermodel")
        prior = None
        if max(probe) < width(current):
            require(before.solve(assumptions=pins(probe, failed)), "The missing word was already absent on the checked earlier stage")
            prior = hex(sum(1 << (v - 1) for v in before.get_model() if v > 0))
    return {"axes": probe, "word": failed, "before_state": prior}


def paid_write(shown, live, law, payer, age):
    require(len(law) == 3 and min(law) >= 27, "An original distinction participated in a registered physical tail write")
    equal((shown["birth"], shown["knot"], shown["specified_payer"], shown["third"], shown["observed_draw"]),
          (age, law, payer, next(v for v in law if v not in payer), False), "the predetermined all-grown spelling and birth")
    equal(sorted(shown["checks"]), sorted(live), "all active true, bare and neutral rosters at this write")
    outcomes, advanced, refused = {}, {}, {}
    for role, arm in live.items():
        stage = arm["roster"]
        charged = layout_names(payer, arm["shifts"])
        translated = layout_names(law, arm["shifts"])
        next_stage, verify = checked_append(stage, translated, charged)
        received = shown["checks"][role]
        equal((received["birth"], received["physical_knot"], received["drawn"], received["required_payer"], received["mapped_knot"],
               received["before_sha256"], received["aliases"], received["passes"], received["specified_payer_used"]),
              (age, law, payer, charged, translated, verify["before_sha256"], verify["alias_provenance"], verify["passes"], verify["passes"]),
              "the actual added law, donor indices and complete comparison chronology")
        gate_failure = match_captured_gate(received, stage, verify)
        if not verify["passes"]:
            refused[role] = verify | {"issued_gate_failure_replayed": gate_failure}
        outcomes[role] = verify["passes"]
        advanced[role] = arm | {"roster": next_stage}
    equal((shown["physical_passes"], shown["passes"]), (outcomes["physical"], all(outcomes.values())), "recorded global validity of the specified real write")
    return advanced, refused


def newest_fork(before, after, law, payer, age, shown=None):
    a = width(before)
    p, q = a, a + 1
    third, = set(law) - set(payer)
    options = [pair for pair in sorted(pairs_in(before)) if pair[1] < 27 and not PROTECTED_ORIGINALS.intersection(pair)]
    roles = (f"omit_{age}", f"fresh_true_{age}", f"fresh_null_{age}")
    if shown:
        equal((shown["birth"], shown["eligible_anchors"], shown["new_roles"]), (age, len(options), roles), "unchanged anchor order with the four protected originals excluded")
    attempts = []
    answer = None
    for rank, anchors in enumerate(options, 1):
        d, e = anchors
        first = (d, e, p), (d, e)
        second = (d, p, q), (d, p)
        neutral = tuple(sorted((third, p, q))), (p, q)
        common = before
        check_rows = []
        for written, pay in (first, second):
            nxt, report = checked_append(common, written, pay)
            check_rows.append((common, report))
            if not report["passes"]:
                break
            common = nxt
        if len(check_rows) == 2 and check_rows[-1][1]["passes"]:
            true, r = checked_append(common, law, payer)
            null, n = checked_append(common, *neutral)
            check_rows.extend(((common, r), (common, n)))
        good = len(check_rows) == 4 and all(r["passes"] for _, r in check_rows)
        if shown:
            old = shown["attempts"][rank - 1]
            written = [*old["writes"], *(old["forks"][key] for key in ("fresh_true", "fresh_null") if key in old.get("forks", ()))]
            equal((old["rank"], old["anchors"], len(written)), (rank, anchors, len(check_rows)), "the exact first-success private candidate order and reached substeps")
            for given, (prior, own) in zip(written, check_rows, strict=True):
                equal((given["knot"], given["intended_payer"], given["before_sha256"], given["funding"]["aliases"], given["passes"]),
                      (own["law"], own["payer"], own["before_sha256"], own["alias_provenance"], own["passes"]), "every private sponsor, its exact real donor positions, and the two fork branches")
                match_captured_gate(given, prior, own)
        attempts.append({"rank": rank, "anchors": anchors, "passes": [r["passes"] for _, r in check_rows]})
        if good:
            blank = {"shifts": (), "private_bits": (), "roster": before, "cuts": (len(before),)}
            shift, private = ((p, 2),), ((p, d, 1), (q, third, 1))
            arm = {"shifts": shift, "private_bits": private}
            true_arm, null_arm = arm | {"roster": true, "cuts": ()}, arm | {"roster": null, "cuts": (len(before),)}
            answer = dict(zip(roles, (blank, true_arm, null_arm), strict=True))
            for child in answer.values():
                check_layout(child["roster"], after, child["cuts"], child["shifts"], child["private_bits"])
            selection = {"rank": rank, "anchors": anchors, "private_names": (p, q), "drawn_third": third, "true_knot": law, "null_knot": neutral[0]}
            if shown:
                equal((shown["selection"], shown["new_paid_stage_sha256"]), (selection, {r: digest(y["roster"]) for r, y in answer.items()}),
                      "first funded private comparison and all its exact ending roster digests")
                require(len(shown["attempts"]) == rank, "A recorded private candidate after the first pass was evaluated")
            return answer, selection | {"attempts": attempts}
    require(answer is not None, "The declared new matched comparison could not be independently established")


@cache
def after_value(initial, even_bit, rung, skip=0):
    """Binary relations are computed at one fixed complete old-state mode."""
    values, a, y = {initial[0]}, initial[1], initial[2]
    for j in range(1, rung + 1):
        third = y if j % 2 else even_bit
        values = {right for left in values for right in "01" if not (left == right == a) and (j == skip or not left == right == third)}
    return frozenset(values)


def input_set(modes, even_bit, rung, value, skip=0):
    return union_modes(modes, (m for m in modes if value in after_value(m, even_bit, rung, skip)))


@cache
def reversed_28_modes(odd, sign):
    original = source()["real"]
    axy = RETAINED + (START_HOLDER, A, odd)
    retained = flip(sign) + sign * 2
    return {mode: cohort(original, pins(axy, retained + mode)) for mode in map("".join, product("01", repeat=3))}


def read_prior(role, sign):
    if role == "omit_56":
        return SOURCE_AXES, sign * 4, START_HOLDER, 0
    if role in ("omit_54", "omit_J", "omit_D"):
        return OLD_AXES, OLD_MISSING[int(sign)], 28 if role == "omit_54" else None, 0
    n = (int(role.split("_")[-1]) - ROSTER_BIRTH) // 2
    return axis(n), lost(sign, n), holder(n), n


def identity_digest(inputs):
    return digest(sorted(map(hex, inputs)))


def signed_reading(before, after, live, odd, even, rung, given=None, lifted=None):
    current = axis(rung)
    target = tuple(lost(sign, rung) for sign in "01")
    remain = set(ALPHABET) - set(target)
    with sat(before) as b, sat(after) as a:
        require(all(b.solve(assumptions=pins(current, w)) for w in ALPHABET)
                and {w for w in ALPHABET if a.solve(assumptions=pins(current, w))} == remain,
                "The independent exact 16-to-14 complementary loss does not hold")
    require(all(len({w[:i] + w[i + 1:] for w in remain}) == 8 for i in range(4)), "A projected reading fails canonical erasure")
    if given:
        equal((given["axes"], given["newly_lost"], given["canonical"]["is_knot"], given["strict_all_mates_pass"]),
              (read_axis(rung), tuple(map(archive_name, target)), True, True), "physical reading, canonical erasures, and all required mates")
    summary = {}
    for sign in "01":
        w = lost(sign, rung)
        current_bit = w[-1]
        old = sign_fibers(odd)["rows"][sign]
        before_inputs = input_set(old["physical"], sign, rung, current_bit, skip=rung)
        require(len(before_inputs) == (611 if rung % 2 else 609), "The full original identities available before the current close differ")
        # Every old state can take the opposite latest holder without changing an
        # old identity, and that value satisfies both current NAE laws.
        require(not any(current_bit in after_value(mode, sign, rung) for mode, originals in old["physical"].items() if originals),
                "A complete pre-source state bypasses the intact signed loss")
        if given:
            receipt = given["signs"][archive_name(w)]
            sibling = receipt["siblings"]
            equal((receipt["source_word"], sibling["count"], sibling["original_set_sha256"]),
                  (archive_name(lost(sign, rung - 1)), len(before_inputs), identity_digest(before_inputs)),
                  f"the preceding signed word and complete original sibling sets at rung {rung}")
            demo = sibling["example"]
            require(int(demo["original_input"], 16) in before_inputs, "A sibling is from a different exact original cohort")
            state_word(demo["before"], before, current, w, demo["original_input"])
            state_word(demo["after_sibling"], after, current, sign * 3 + flip(current_bit), demo["original_input"])
        cut_results, mate_results = {}, {}
        for role in (r for r in live if r.startswith("omit_")):
            former_axis, required, moving, skip = read_prior(role, sign)
            branch = literal(after, live[role]["cuts"])
            initial_role = "omit_58" if role == "omit_56" else role
            modes = old["physical"] if skip else old[initial_role]
            restoration = input_set(modes, sign, rung, current_bit, skip=skip)
            with sat(branch) as proof:
                require(bool(restoration) and proof.solve(assumptions=pins(current, w))
                        and bad_old_state(proof, pins(current, w), former_axis, required) is None,
                        "A separately paid earlier omission has no return or an unaligned return")
            if given:
                explicit = receipt["restorations"][role]
                shown_word = archive_name(required) if (skip or role == "omit_56") else required
                equal((explicit["count"], explicit["earlier"], explicit["only_aligned"], explicit["bypass"], explicit["original_set_sha256"]),
                      (len(restoration), shown_word, True, None, identity_digest(restoration)), "all original input identities restored by each separate older omission")
                demo = explicit["example"]
                require(int(demo["original"], 16) in restoration, "A saved signed example is outside its original cohort")
                state = state_word(demo["witness"]["state"], branch, current, w, demo["original"])
                require(word(state, former_axis) == required, "An explicit returned state uses the wrong earlier sign")
            cut_results[role] = {"count": len(restoration), "originals_sha256": identity_digest(restoration), "earlier_sign": required}
            if moving is None:
                continue
            if moving == 28:
                fixed = input_set(reversed_28_modes(odd, sign), flip(sign) if even == 28 else sign, rung, current_bit)
                matched = restoration & fixed
                pre_count = None
            else:
                # At the unique permitted departure the cut trajectory reverses
                # all later holder values. The intact mate takes the ordinary
                # alternating values from the same old state (with u0 flipped
                # for the special beginning-source omission).
                matched, pre_count = restoration, len(restoration & before_inputs)
            require(bool(matched), "No actual intact mate on the complete original input qualifies")
            if given:
                issued = receipt["mates"][role]
                equal(issued["count"], len(matched), "the older fixed-original mate count on the exact live roster")
                demo = issued["example"]
                body = demo["witness"]
                original = demo["original"]
                v = state_word(body["restored"], branch, current, w, original)
                expected = required[former_axis.index(moving)]
                require(word(v, (moving,)) == expected, "The registered old holder was not matched to the correct returned sign")
                mate = body["same_h"] if moving == 28 else body["post_both_reversed"]
                require((mate is not None) == (int(original, 16) in matched), "An archived fixed-original mate is absent from its exact cohort")
                if mate is not None:
                    repaired = flip(w[0]) + w[1:] if moving == 28 else w[:3] + flip(w[3])
                    y = state_word(mate, after, current, repaired, original)
                    require(word(y, (moving,)) == flip(expected), "In the intact mate the actual older holder did not reverse")
                if pre_count is not None:
                    equal(issued["pre_same_new_count"], pre_count, "the independently computed pre-close same-new-holder overlap")
                    pre = body["pre_same_new_reversed_old"]
                    if pre is not None:
                        state = state_word(pre, before, current, w, original)
                        require(word(state, (moving,)) == flip(expected), "The distinct older sign did not reverse in the pre-close sensitivity")
            mate_results[role] = {"same_original_count": len(matched), "pre_same_new_count": pre_count}
        if given:
            checks = {"aligned": True, "all_original_siblings": True} | {r + "_only_aligned": True for r in cut_results} | {r + "_fixed_original_mate": True for r in mate_results}
            equal(receipt["checks"], checks, "no optional or required root cut was dropped from the primary decision")
        if lifted:
            for role, audited in live.items():
                corresponding = role.replace("fresh_null", "omit") if role.startswith("fresh_null") else role
                n = cut_results.get(corresponding, {}).get("count")
                equal(lifted[role]["counts_by_word"].get(archive_name(w)), n, "exact restoration counts in every paid true, neutral and bare layout")
        summary[w] = {"siblings": len(before_inputs), "sibling_originals_sha256": identity_digest(before_inputs), "cuts": cut_results, "mates": mate_results}
    return summary


def inherited(shown):
    root = source()
    layouts = {older_name(r): layout for r, layout in root["layouts"].items()}
    removed = {older_name(r): indices for r, indices in root["comparison_cuts"].items()}
    equal((shown["stage"], shown["base"], shown["cuts"], shown["layouts"], shown["axes"], shown["birth"], shown["archived_current_mark_birth"]),
          (root["real"], root["base"], removed, layouts, read_axis(0), ROSTER_BIRTH, 58), "the frozen physical U source and nine mapped starting comparisons")
    return root["real"], {r: layout | {"cuts": removed[r]} for r, layout in layouts.items()}


def step_next(rung, rule, real, live, shown=None):
    odd, even = rule
    birthday = ROSTER_BIRTH + 2 * rung
    p, q = holder(rung - 1), holder(rung)
    partner = odd if rung % 2 else even
    intro, close = (A, p, q), (partner, p, q)
    real_after_intro = real + (intro,)
    after = real_after_intro + (close,)
    if shown:
        equal((shown["rung"], shown["source_age"], shown["retiring"], shown["incoming"], shown["closing_partner"], shown["display_axes"], shown["display_expected_loss"]),
              (rung, birthday - 2, p, q, partner, axis(rung), tuple(lost(s, rung) for s in "01")), "exact frozen display axis, parity, and consecutive upper holder")
        mid, rejected = paid_write(shown["introduction"], live, intro, (A, p), birthday - 1)
    else:
        mid, rejected = local_write(live, intro, (A, p))
    if rejected:
        return real, live, {"rung": rung, "stop": "introduction", "birth": birthday - 1, "law": intro, "roles": rejected,
                            "leading_paid_checks": len(live)}
    if shown:
        final, refused = paid_write(shown["closing"], mid, close, (p, q), birthday)
    else:
        final, refused = local_write(mid, close, (p, q))
    checks = 2 * len(live)
    if refused:
        report = {"rung": rung, "stop": "closing", "birth": birthday, "law": close, "roles": refused, "leading_paid_checks": checks}
        if even == 35 and rung == 2:
            bad = (23, p, q)
            required = "011"
            core = ((23, 35, 36), intro, close)
            require(all(x in after for x in core) and bad not in after, "The exact even-closing counterexample has different ordered names")
            with sat(after) as tmp:
                allowed = [w for w in map("".join, product("01", repeat=3)) if tmp.solve(assumptions=pins(bad, w))]
            require(allowed == ["000", "001", "010", "101", "110", "111"], "The two rules lose a different required word at the even close")
            for i in range(len(core)):
                with sat(core[:i] + core[i + 1:]) as tmp:
                    require(tmp.solve(assumptions=pins(bad, required)), "A three-law explanation includes a redundant obstacle")
            report["shared_even_closing_core"] = {"old_axes": bad, "prior_word": required, "after_allowed": allowed, "minimal_laws": core}
        return real_after_intro, mid, report
    proof = signed_reading(real_after_intro, after, final, odd, even, rung, shown.get("reading") if shown else None, shown.get("whole_restoration_lifts") if shown else None)
    if shown:
        equal(sorted(shown["full_paid_projection"]), sorted(final), "stage projection receipts include every existing comparison")
    projections = {}
    for r, arm in final.items():
        private_rows = check_layout(arm["roster"], after, arm["cuts"], arm["shifts"], arm["private_bits"])
        projections[r] = {"ordered_roster_sha256": digest(arm["roster"]), "universal_private_rows": private_rows}
        if shown:
            issued = shown["full_paid_projection"][r]
            equal((issued["stage_sha256"], issued["private_bits"], issued["unwritten_real_names"]),
                  (digest(arm["roster"]), arm["private_bits"], []), "exact translated paid roster and universal private lift")
    latest, named = newest_fork(real_after_intro, after, close, (p, q), birthday, shown.get("newest_fork") if shown else None)
    final |= latest
    if shown:
        equal((shown["ending_stage_sha256"], shown["enrolled_roles"]), (digest(after), len(final)), "the precise physical endpoint and all three newly enrolled comparisons")
    return after, final, {"rung": rung, "leading_paid_checks": checks, "stop": None, "signed": proof, "one_step_private_fork": named,
                         "verified_projections": projections, "roles_after": len(final), "last_birth": birthday}


def local_write(live, law, payer):
    advanced, failed = {}, {}
    for role, arm in live.items():
        out, result = checked_append(arm["roster"], layout_names(law, arm["shifts"]), layout_names(payer, arm["shifts"]))
        advanced[role] = arm | {"roster": out}
        if not result["passes"]:
            failed[role] = result
    return advanced, failed


def check_case(source_record, data, verify_limit):
    real, live = inherited(source_record)
    rule = tuple(data["rule"])
    require(rule in RULES and data["limit"] == verify_limit and len(data["steps"]) in (data["completed_and_enrolled"], data["completed_and_enrolled"] + 1),
            "Expected the exact prescribed released schedule and range")
    completed, reports = 0, []
    for rung, shown in enumerate(data["steps"], 1):
        real, live, audited = step_next(rung, rule, real, live, shown)
        reports.append(audited)
        if audited["stop"]:
            equal((audited["stop"], audited["birth"], audited["law"]),
                  (data["first_break"]["at"], data["first_break"]["birth"], data["first_break"]["knot"]), "the exact first rejected scheduled write")
            require(rung == len(data["steps"]) and set(audited["roles"]) == set(data["first_break"]["roles"]), "A failed gate was ignored or misplaced across a comparison")
            for arm, problem in data["first_break"]["roles"].items():
                cut = audited["roles"][arm]["issued_gate_failure_replayed"]
                if cut is not None:
                    equal((problem["missing_triple"], problem["missing_word"]), (cut["axes"], cut["word"]), "the full recorded required word obstruction")
            break
        completed += 1
    equal(completed, data["completed_and_enrolled"], "the number of full rungs before the first rejected write")
    require(data["ending_birth"] == len(real) - len(source()["base"]), "The issued endpoint includes a rejected physical write")
    if completed == verify_limit:
        end = data["endpoint"]
        equal((end["stage"], end["stage_sha256"], end["birth"], end["cuts"], end["layouts"]),
              (real, digest(real), data["ending_birth"], {r: arm["cuts"] for r, arm in live.items()},
               {r: {k: v for k, v in arm.items() if k != "cuts"} for r, arm in live.items()}), "every exact ending paid and physical history")
    return {"rule": rule, "replayed_full_rounds": completed, "registered_end": data["ending_birth"], "every_step": reports,
            "checked_real_payments": sum(x["leading_paid_checks"] for x in reports), "ending_roles": len(live)}, real, live


def run(screen=True, above=True):
    t0 = perf_counter()
    states, screen_ref = read(SCREEN, f"{DIRECTORY}/screen.json.gz")
    equal(tuple(tuple(c["rule"]) for c in states["short_results"]), RULES, "all six predeclared rules were reached in order")
    result = {"registration": DESIGN, "short_receipt": screen_ref, "new_random_draws": 0}
    if screen:
        cases = [check_case(states["source"], trial, 4)[0] for trial in states["short_results"]]
        equal([r["replayed_full_rounds"] for r in cases], [4, 4, 1, 4, 4, 1], "the registered short screen disposition")
        survivors = [r["rule"] for r in cases if r["replayed_full_rounds"] == 4]
        equal(survivors, states["passed_rules"], "the frozen ascending eligible full-inventory order")
        result.update(short_shapes=cases, elapsed_seconds=round(perf_counter() - t0, 3))
        print(save("short_v.json.gz", result), flush=True)
    if above:
        registry, b_ref = read(SELECTED, f"{DIRECTORY}/twenty.json.gz")
        equal((registry["bound"], registry["screened_passers_order"], registry["first_full_20"], len(registry["cases"])),
              (20, states["passed_rules"], (40, 28), 1), "the first rule in frozen surviving order closed the full twenty-round inventory")
        audit, end, live = check_case(registry["source"], registry["cases"][0], 20)
        require(audit["checked_real_payments"] == 1500 and audit["ending_roles"] == 69 and audit["registered_end"] == 96, "The entire registered comparison inventory was not reconstructed")
        next_end, next_live, extra = step_next(21, (40, 28), end, live)
        require(extra["stop"] is None and extra["roles_after"] == len(next_live) == 72 and len(next_end) - len(source()["base"]) == 98,
                "The first finite step beyond the bound fails the same proof obligations")
        result.update(twenty_receipt=b_ref, complete_twenty=audit, extra_round=extra, extra_ending_stage_sha256=digest(next_end),
                      elapsed_seconds=round(perf_counter() - t0, 3))
        print(save("complete_v.json.gz", result), flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("screen", "twenty"))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    run(screen=args.only != "twenty", above=args.only != "screen")
