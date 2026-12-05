"""Replay each actual raw draw, its target effect, and its reported gate disposition."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location

from pysat.solvers import Cadical195

from referee import (ANCHOR_DRAWS, HISTORY_START, HOLDER, INPUTS, ORIGINALS, ROOT, SEED, OfferGate, clauses, exact,
                     match_trace_row, names, pins, require, restore_archived_rng, restore_draws)


COUNTERFACTUAL = (126, 324, 514)
PRECEDENT = ROOT / "research/FOLLOW-HOLDER-126-20261204-001/independent/referee.py"


def tracker_from(stage):
    spec = spec_from_file_location("archived_three_law_checker", PRECEDENT)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.OfferReplay(stage)


def preview(solver, guard):
    marks = []
    for original in ORIGINALS:
        word = pins(INPUTS, exact.as_word(original, INPUTS))
        mask = sum(1 << sign for sign in (0, 1) if solver.solve(assumptions=(guard,) + word + pins((HOLDER,), str(sign))))
        marks.append(mask)
    require(marks[1] == (marks[0] & 1) * 2 + (marks[0] >> 1), "A rejected offer breaks complementary target masks in the exact formula")
    return marks


def inspect_missing(solver, guard, tracker, law, missing):
    target = tuple(missing.get("triple", missing.get("missing_triple")))
    raw = missing["missing_word"]
    word = raw if isinstance(raw, str) else "".join(map(str, raw))
    held_after = target in tracker.written or target == law
    required = exact.NAE3 if held_after else exact.ALL3
    require(word in required and set(target) <= tracker.names | set(law), "A claimed refused gate word was not actually required")
    if "sat_assumptions" in missing:
        require(tuple(missing["sat_assumptions"]) == pins(target, word), "The recorded SAT assumptions do not express the stated word")
    require(solver.solve(assumptions=pins(target, word)) and not solver.solve(assumptions=(guard,) + pins(target, word)),
            "A supplied missing word is already impossible or still realized after the offer")
    return {"triple": target, "word": word, "projection_is_written_after_offer": held_after}


def raw_independent(suffix, trace, certificates=None, strict=False):
    source, base, births, archive = restore_archived_rng()
    start = base + births
    tracker = tracker_from(start)
    rows = trace["rows"]
    require((trace["seed"], trace["rng_started_after_birth"], trace["raw_offset"], trace["last_preceding_accepted_birth"])
            == (SEED, 875, ANCHOR_DRAWS, HISTORY_START) and trace["raw_sha256_compact_json"] == exact.stamp(rows),
            "The raw trace differs in its seed, original RNG origin, offsets or ordered content")
    top = max(names(start + suffix)) + 3
    results = Counter()
    recorded_proofs = set()
    accepted_holder, counterfactual_where, rejections, special = [], [], [], []
    seen_failures = {}
    current_gate = None
    certificates = certificates or {}
    with Cadical195(bootstrap_with=list(clauses(start))) as solver:
        for relative, offer, status, accepted in restore_draws(source, suffix, len(rows)):
            absolute_raw = ANCHOR_DRAWS + relative
            next_birth = HISTORY_START + accepted + (status != "accepted")
            recorded = rows[relative - 1]
            match_trace_row(absolute_raw, next_birth, offer, status, recorded)
            results[status] += 1
            reason = recorded[-1]
            if tuple(offer.knot) == COUNTERFACTUAL:
                counterfactual_where.append([absolute_raw, next_birth, status, reason])
            if status == "repeat":
                require(reason is None, "A repeated triple was scored as a scientific gate attempt")
                continue
            if status == "accepted":
                if HOLDER in offer.knot:
                    accepted_holder.append([next_birth, offer.knot, offer.pair])
                for clause in clauses((offer.knot,)):
                    solver.add_clause(clause)
                tracker.accept(offer.knot)
                current_gate = None
                results["accepted_" + reason] += 1
                continue
            results["rejected_" + reason] += 1
            law = offer.knot
            guard = top + relative
            for clause in clauses((law,)):
                solver.add_clause((-guard, *clause))
            old = set(law) <= tracker.names
            if old:
                masks = preview(solver, guard)
                results["refused_old_target_predicate_checked"] += 1
            else:
                # Every assignment on the old names extends over one fresh third.
                masks = [3, 3]
                results["refused_fresh_by_extension"] += 1
            effect = "stays_open" if masks == [3, 3] else ("erases" if masks == [0, 0] else "fixes")
            results["target_first_would_" + effect] += 1
            row = {"raw_draw": absolute_raw, "next_birth": next_birth, "offered_knot": law, "sampled_pair": offer.pair,
                   "target_masks_if_admitted": masks, "target_effect_if_admitted": effect}
            proof = certificates.get(absolute_raw)
            defect = tracker.structural_refusal(law)
            if proof is not None:
                require((proof["raw_draw"], proof["next_birth"], tuple(proof["offer"]), proof["gate_reason"], proof["kind"])
                        == (absolute_raw, next_birth, law, reason, reason), "A supplied prior refusal was associated with a different raw offer")
                if reason == "three_held_laws":
                    center = tuple(proof["common_held_pair"])
                    a, b = proof["two_followers"]
                    w = proof["remaining_name"]
                    supporting = (tuple(sorted((*center, a))), tuple(sorted((*center, b))), tuple(sorted((a, b, w))))
                    require(tuple(map(tuple, proof["supporting_knots"])) == supporting and set(supporting) <= tracker.written | {law}
                            and law in supporting and defect is not None, "A supplied local refusal uses unavailable knots")
                missing = proof
                signaled = "recorded_projection_checked"
                recorded_proofs.add(absolute_raw)
            elif defect is not None:
                missing = defect
                signaled = "three_law_projection"
            elif law in seen_failures and (seen_failures[law]["word"] in exact.NAE3
                                           or seen_failures[law]["triple"] not in tracker.written):
                missing = {"triple": seen_failures[law]["triple"], "missing_word": seen_failures[law]["word"]}
                signaled = "earlier_refusal_persists"
            elif strict or effect != "stays_open" or HOLDER in law:
                if current_gate is None:
                    current_gate = OfferGate(tuple(tracker.stage), sample_count=80)
                missing = current_gate.inspect(law)
                require(not missing["passes"] and "missing_word" in missing, "An archived rejected offer independently passes the registered gate")
                signaled = "computed_exact_projection"
            else:
                missing = None
                signaled = "gate_not_rechecked"
            results[signaled] += 1
            if missing is not None:
                row["gate_certificate"] = inspect_missing(solver, guard, tracker, law, missing)
                seen_failures[law] = row["gate_certificate"]
            solver.add_clause((-guard,))
            row["gate_evidence"] = signaled
            rejections.append(row)
            if effect != "stays_open":
                special.append(row)
    require(set(certificates) == recorded_proofs and tuple(source.roster) == start + suffix,
            "Some provided refusal certificates were not independently placed or accepted births differ")
    counts = trace["counts"]
    observed = {"raw_offers": len(rows), "repeat_offers": results["repeat"], "accepted_births": results["accepted"],
                "rejected_offers": results["rejected"], "accepted_fresh": results["accepted_fresh"],
                "accepted_word_scan": results["accepted_word_scan"], "rejected_three_held_laws": results["rejected_three_held_laws"],
                "rejected_word_scan": results["rejected_word_scan"]}
    require(counts == observed, "The independently logged proposal disposition counts diverge")
    return {"restored_archived_seed": archive, "raw_offer_rows_verified": len(rows), "current_draw_counts": observed,
            "all_refused_target_effects": {k: n for k, n in results.items() if k.startswith("target_first_would_")},
            "all_refusal_checks_by_independent_route": {k: n for k, n in results.items() if k in ("recorded_projection_checked",
                "three_law_projection", "earlier_refusal_persists", "computed_exact_projection", "gate_not_rechecked")},
            "accepted_holder_126_incidences": accepted_holder, "archived_counterfactual_law_offers": counterfactual_where,
            "refused_offers_with_target_effect": special, "refused_gate_receipt_sha256": exact.stamp(rejections),
            "refused_gate_representatives": rejections[:3]}
