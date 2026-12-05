"""Reproduce the selected stream's first resolution and exhaust the earlier causal menu."""

from collections import Counter

from pysat.solvers import Glucose3

from lower import HERE, INPUTS, admitted, atomic_record, clauses, exact, model, names, pins, require
from replication import ARTIFACT, SETUP_SEAL, SETUP_SHA, git, git_bytes, independent_raw, prefix_gates, ref, setup
from transfer_core import complementary_timeline


FOLLOWUP_SEAL = "0880501f5ab72b1f157b62edba58d87a89214f80"
FOLLOWUP_SHA = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
MASK = (1 << len(INPUTS)) - 1


def exact_word_table(stage, target, holder, sign, observed):
    """Project by blocking complete observed words, independently of the per-word producer queries."""
    forced = pins(INPUTS, exact.as_word(target, INPUTS)) + pins((holder,), str(sign))
    cnf = list(clauses(stage)) + [(x + 1, -x - 1) for x in observed if x not in names(stage)]
    table = {}
    with Glucose3(bootstrap_with=cnf) as solver:
        while solver.solve(assumptions=forced):
            state = model(solver)
            word = exact.as_word(state, observed)
            require(word not in table and state & MASK == target and (state >> holder) & 1 == sign
                    and all(admitted(state, k) for k in stage), "A purported exact joint table has an unsound projected witness")
            table[word] = hex(state)
            solver.add_clause(tuple(-x for x in pins(observed, word)))
    return dict(sorted(table.items()))


def validate_projection(table, columns, claimed, stage, original, holder, sign):
    require(sorted(table) == claimed["words"] and sum(1 << int(w, 2) for w in table) == claimed["mask"]
            and claimed["states_hex"].keys() == table.keys(), "The recorded full conditional projection differs from the independent exact support")
    for word, saved in claimed["states_hex"].items():
        state = int(saved, 16)
        require(state & MASK == original and (state >> holder) & 1 == sign and exact.as_word(state, columns) == word
                and all(admitted(state, k) for k in stage), "The reported projected state does not satisfy the retained actual laws")


def causal_candidates(base, births, holder, words, losses, published, candidate_trace):
    stage = base + births
    trigger = births[-1]
    earlier = [(birth, knot, next(iter(set(knot) & set(trigger)))) for birth, knot in enumerate(births[:-1], 1) if len(set(knot) & set(trigger)) == 1]
    rows = []
    require(published["trigger_knot"] == list(trigger) and published["stage_sha256"] == exact.stamp(stage)
            and published["counts"]["sharing_exactly_one"] == len(earlier), "The causal comparison has a different trigger or earlier law denominator")
    for (age, old, shared), claim in zip(earlier, published["candidates"], strict=True):
        old_pair = tuple(x for x in old if x != shared)
        new_pair = tuple(x for x in trigger if x != shared)
        kept = base + births[:age - 1] + births[age:-1]
        variants = {"neither": kept, "older_only": kept + (old,), "newer_only": kept + (trigger,), "both": stage}
        require((claim["earlier_birth"], claim["earlier_knot"], claim["shared_name"], claim["older_partners"], claim["newer_partners"])
                == (age, list(old), shared, list(old_pair), list(new_pair)), "The exact earlier joined-name comparison changes roles or omits a candidate")
        results = {}
        for original, lost in losses:
            label = f"0x{original:07x}:{lost}"
            expected = claim["by_excluded_sign"][label]
            order = (shared,) + old_pair + new_pair
            full_boundary = exact_word_table(kept, original, holder, lost, order)
            reopened = {mode: exact_word_table(roster, original, holder, lost, (shared,)) for mode, roster in variants.items()}
            old_partners = exact_word_table(kept, original, holder, lost, old_pair)
            new_partners = exact_word_table(kept, original, holder, lost, new_pair)
            validate_projection(old_partners, old_pair, expected["older_partners_without_either"], kept, original, holder, lost)
            validate_projection(new_partners, new_pair, expected["newer_partners_without_either"], kept, original, holder, lost)
            for mode, observed in reopened.items():
                validate_projection(observed, (shared,), expected["shared_values_by_roster"][mode], variants[mode], original, holder, lost)
            q = {mode: tuple(observed) for mode, observed in reopened.items()}
            # Projection of the entire five names exhibits the two pairs simultaneously.
            opposing = (q["neither"] == ("0", "1") and len(old_partners) == len(new_partners) == 1
                        and next(iter(old_partners)) in ("00", "11") and next(iter(new_partners)) in ("00", "11")
                        and next(iter(old_partners)) != next(iter(new_partners)))
            if opposing:
                old_bit = str(1 - int(next(iter(old_partners))[0]))
                new_bit = str(1 - int(next(iter(new_partners))[0]))
                require(q["older_only"] == (old_bit,) and q["newer_only"] == (new_bit,) and not q["both"],
                        "The earlier and trigger laws do not independently force the opposing values")
            restored = bool(q["newer_only"])
            require(opposing == expected["opposing_requirements"] and restored == expected["restored_by_earlier_deletion"],
                    "The causal verdict differs on an individual losing sign")
            results[label] = {"complete_five_name_order": order, "without_both_full_boundary": full_boundary,
                              "common_value_by_condition": reopened, "older_pair": old_partners, "newer_pair": new_partners,
                              "exact_opposite_demands": opposing, "restores_lost_sign_with_earlier_deleted": restored}
        all_opposed = all(x["exact_opposite_demands"] for x in results.values())
        omit_both = holder not in old and holder not in trigger
        all_restored = all(x["restores_lost_sign_with_earlier_deleted"] for x in results.values())
        require((all_opposed, omit_both, all_restored) == (claim["opposes_on_every_lost_sign"], claim["omits_holder_from_both"],
                claim["restores_every_lost_sign_by_earlier_deletion"]), "A reported paired causal or holder-incidence classification changes")
        rows.append({"earlier_birth": age, "earlier_law": old, "common_distinction": shared, "results": results,
                     "all_losing_signs_opposite_demands": all_opposed, "both_omit_holder": omit_both,
                     "earlier_includes_original": [x for x in old if x in INPUTS], "trigger_includes_original": [x for x in trigger if x in INPUTS]})
    qualifying = [r for r in rows if r["all_losing_signs_opposite_demands"]]
    require([r["earlier_birth"] for r in qualifying] == [104] and not any(r["both_omit_holder"] for r in qualifying)
            and candidate_trace["event"]["raw_offer"] == trigger,
            "The specific variant or exact zero of the strict-indirect condition differs")
    return {"all_earlier_grown_knots": len(births) - 1, "candidates_sharing_exactly_one_name": len(rows), "signed_conditions_tested": len(rows)*len(losses),
            "earlier_births_with_exact_opposite_demands_on_both_inputs": [r["earlier_birth"] for r in qualifying],
            "exact_indirect_matches": sum(r["both_omit_holder"] for r in qualifying), "every_earlier_candidate": rows}


def continuation():
    git("merge-base", "--is-ancestor", SETUP_SEAL, FOLLOWUP_SEAL)
    require(not git("ls-tree", SETUP_SEAL, "--", str((ARTIFACT / "replication/followup.json").relative_to(HERE.parents[2]))),
            "The terminal outcomes were present at the earlier prospective choice seal")
    _, start, base, original_rng = setup()
    import json
    record = json.loads(git_bytes(ARTIFACT / "replication/followup.json", FOLLOWUP_SEAL, FOLLOWUP_SHA))
    sealed_choice = ref(record["registered_prefix"], FOLLOWUP_SEAL)
    require(sealed_choice == start and record["registered_prefix"]["sha256"] == SETUP_SHA and record["setup_commit"] == SETUP_SEAL,
            "The follow-up did not use the exact committed setup")
    for name, digest in record["source_hashes"].items():
        git_bytes(HERE.parents[2] / name, FOLLOWUP_SEAL, digest, check_worktree=False)
    births = exact.raw_knots(record["births"])
    prefix = exact.raw_knots(start["births"])
    n = len(prefix)
    suffix = births[n:]
    holder, words = record["holder"], tuple(record["targets"])
    require(exact.raw_knots(record["base"]) == base and births[:n] == prefix and record["stage_sha256"] == exact.stamp(base + births)
            and (n, holder, list(words), record["seed"], record["verified_prefix_raw_rows"]) == (record["starting_accepted_birth"],
                start["selected"]["holder"], start["selected"]["targets"], start["selected"]["seed"], start["selected"]["last_raw_draw"]),
            "The post-selection raw roster, RNG, holder, or original word changed")
    log = ref(record["new_offers"], FOLLOWUP_SEAL)
    log["refusals"] = ref(record["refusals"], FOLLOWUP_SEAL)["records"]
    raw = independent_raw(original_rng, suffix, log, n, record["verified_prefix_raw_rows"])
    timeline = complementary_timeline(base, prefix, suffix, holder, INPUTS, words)
    require(record["terminal_birth"] == len(births) == 198 and record["first_resolution"] == timeline["event"]["birth"]
            and len(suffix) == record["additional_accepted_births"] == 48 and record["registered_cap"] == n + 600
            and record["outcome"] == "resolved" and timeline["event"]["outcome"] == "fixed" and record["first_erasure"] is None
            and record["terminal_masks"] == timeline["prefix_masks"][-1][1:] and tuple(record["trigger_knot"]) == timeline["event"]["raw_offer"]
            and raw["draw_and_disposition_counts"] == record["new_counts"], "The raw continuation does not stop at its first legitimate resolution")
    proof = ref(record["target_states"], FOLLOWUP_SEAL)
    for panel, ledger in zip(proof["rows"], timeline["prefix_masks"], strict=True):
        birth = panel["birth"]
        stage = base + births[:birth]
        require((birth, *panel["masks"]) == tuple(ledger) and panel["width"] == max(names(stage)) + 1,
                "The reported signed target rows change an accepted prefix or raw width")
        for word, p, expected in zip(words, panel["signed_states"], ledger[1:], strict=True):
            require(sum(1 << i for i,x in enumerate(p) if x is not None) == expected, "A saved sign disagrees with the exact independent masks")
            for bit,h in enumerate(p):
                if h is not None:
                    state = int(h,16)
                    require(state & MASK == word and (state >> holder) & 1 == bit and all(admitted(state,knot) for knot in stage),
                            "A supplied signed state violates its raw accepted prefix")
    losses = [(word, bit) for word,m in zip(words, record["terminal_masks"],strict=True) for bit in (0,1) if not m & (1<<bit)]
    require(losses == [(row["input"],row["holder_sign"]) for row in record["terminal_sign_exclusions"]], "A reported exclusion changes the lost original signs")
    gates = prefix_gates(base + prefix, suffix, n)
    causal = causal_candidates(base, births, holder, words, losses, ref(record["control"], FOLLOWUP_SEAL), timeline)
    return {"setup_sha256": SETUP_SHA, "followup_sha256": FOLLOWUP_SHA, "followup_commit": FOLLOWUP_SEAL, "independent_raw": raw,
            "all_signed_prefix_reads": timeline, "accepted_prefixes_and_whole_endpoint": gates, "causal_replay": causal}


if __name__ == "__main__":
    outcome = continuation()
    path = HERE / "replication_followup.json"
    atomic_record(path, outcome)
    print(path)
