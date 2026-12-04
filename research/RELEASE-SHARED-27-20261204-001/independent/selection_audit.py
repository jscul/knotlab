"""Verify the two prescribed first-event draws without looking past a sealed milestone."""

from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations
import json

from pysat.solvers import Cadical195

from endpoint import ROOT, archive, exact, require
from semantic_gate import OfferGate, admitted, clauses, model, pins
from stream import (BASE_BIRTH, FALLBACK_LIMIT, FALLBACK_SEED, HOLDER, MILESTONE_WINDOW, OLD_PARTNER, SHARED_SEED,
                    Stream, first_milestone, first_raw_draws, restore_draws)


def read_gzip(path, checksum):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == checksum, f"Compressed raw trace failed its seal: {path}")
    return json.loads(gzip.decompress(raw))


def match_trace_row(index, birth, offer, verdict, row):
    expected = [index, birth, list(offer.pair), offer.third, list(offer.knot), verdict]
    require(row[:6] == expected, f"Raw sampled pair, third, offer or disposition differs at draw {index}")


def restore_875():
    prior, base, births = archive()
    trace = read_gzip(ROOT / prior["raw_offers"], prior["raw_offers_file_sha256"])["raw_offers"]
    born = births[274:]
    stream = Stream(base + births[:274], SHARED_SEED)
    require(len(trace) == 2279 and len(born) == 601 and born[0] == (3, 27, HOLDER), "The saved RNG starting point changed")
    counts = Counter()
    for index, offer, verdict, matched in restore_draws(stream, born, len(trace)):
        birth_before = 274 + matched + (verdict != "accepted")
        match_trace_row(index, birth_before, offer, verdict, trace[index - 1])
        counts[verdict] += 1
    require(tuple(stream.roster) == base + births and counts == {"accepted": 601, "rejected": 1652, "repeat": 26},
            "The reconstructed incumbent stream does not end at the sealed endpoint")
    return stream, base, births


def prefix_gates(base, births, start, endpoint=None):
    """Endpoint preservation plus every all-old law's predecessor word proves all prefixes."""
    endpoint = endpoint or OfferGate(base + births).inspect()
    require(endpoint["passes"], "The whole registered endpoint does not pass")
    current = list(base)
    present = {x for law in base for x in law}
    pairs = {p for law in base for p in combinations(law, 2)}
    old = []
    with Cadical195(bootstrap_with=list(clauses(base))) as solver:
        for i, knot in enumerate(births, start + 1):
            new = set(knot) - present
            require(knot not in current and new in (set(), {max(present) + 1}) and pairs.intersection(combinations(knot, 2)),
                    f"Birth {i} has no admissible prior held pair")
            if not new:
                require(solver.solve(assumptions=pins(knot, "000")), f"Birth {i} was already implied before its introduction")
                state = model(solver)
                require(all(admitted(state, law) for law in current) and exact.as_word(state, knot) == "000",
                        "An earlier equal-word certificate fails its verified prefix")
                old.append([i, hex(state)])
            present.update(knot)
            pairs.update(combinations(knot, 2))
            current.append(knot)
            for clause in clauses((knot,)):
                solver.add_clause(clause)
    return {"accepted_prefixes": len(births), "all_old_predecessor_checks": len(old),
            "old_predecessor_sha256": exact.stamp(old), "terminal_gate": endpoint}


@cache
def failed_offer(stage, knot):
    verdict = OfferGate(stage, sample_count=80).inspect(knot)
    require(not verdict["passes"], f"A refused qualifying draw actually passes the independent gate: {knot}")
    return verdict


def audit_same_stream(suffix, trace, check_other_rejections=False):
    stream, _, births = restore_875()
    start = tuple(stream.roster)
    require(tuple(births) and 1 <= len(suffix) <= MILESTONE_WINDOW, "The actual marking window has an invalid length")
    marked = first_milestone(suffix, BASE_BIRTH)
    require(len(suffix) == MILESTONE_WINDOW if marked is None else marked[0] == BASE_BIRTH + len(suffix),
            "The marker either opened an ineligible fallback early or looked ahead past the first event")
    counts = Counter()
    checked_refusals = []
    # Restore one frame at a time so a rejected offer can be independently tested on its actual parent.
    for i, offer, verdict, matched in restore_draws(stream, suffix, len(trace)):
        absolute = BASE_BIRTH + matched + (verdict != "accepted")
        match_trace_row(2279 + i, absolute, offer, verdict, trace[i - 1])
        counts[verdict] += 1
        if verdict == "rejected" and (offer.omits_27_at_126 or check_other_rejections):
            verdict_evidence = failed_offer(tuple(stream.roster), offer.knot)
            if offer.omits_27_at_126:
                checked_refusals.append({"absolute_next_birth": absolute, "raw_draw": i + 2279, "candidate": offer.knot,
                                         "failed_word_certificate": verdict_evidence})
    gates = prefix_gates(start, suffix, BASE_BIRTH)
    return {"archived_raw_draws_restored": 2279, "recorded_raw_offers_after_875": len(trace), "decision_counts": dict(counts),
            "first_mark_event": marked, "all_germane_refusals_checked": checked_refusals, "every_accepted_prefix": gates,
            "other_nonrepeat_refusals_retested": check_other_rejections}, stream


def audit_fallback(roster, chosen_index, reported_knot, ranks=None, summary=None):
    require(chosen_index is None or 0 <= chosen_index < FALLBACK_LIMIT, "The fallback seed falls outside its fixed index range")
    max_seeds = FALLBACK_LIMIT if chosen_index is None else chosen_index + 1
    gate = OfferGate(roster)
    counted, tested, known = Counter(), [], {}
    selected = None
    if ranks is not None:
        pair_source = sorted({p for law in roster for p in combinations(law, 2)})
        require(ranks["held_pairs"] == len(pair_source) and ranks["held_pairs_sha256"] == exact.stamp(pair_source)
                and ranks["stage_sha256"] == exact.stamp(roster) and ranks["first_seed"] == FALLBACK_SEED
                and ranks["seed_limit"] == FALLBACK_LIMIT and ranks["seeds_tested"] == max_seeds,
                "The fallback rank ledger references a different pair pool, stage or seed interval")

    def check_row(index, offer, code):
        if ranks is not None:
            require(ranks["raw_ranks"][index] == [index, *offer.pair, offer.third, code],
                    f"An archived fallback raw rank differs at index {index}")

    for index, seed, offer in first_raw_draws(roster, max_seeds):
        if offer.repeat:
            repeated_member = len(set(offer.knot)) != 3
            counted["repeated_member" if repeated_member else "repeated_law"] += 1
            check_row(index, offer, 0 if repeated_member else 1)
            continue
        if not offer.omits_27_at_126:
            counted["outside_marked_class"] += 1
            check_row(index, offer, 2)
            continue
        if offer.knot not in known:
            known[offer.knot] = gate.inspect(offer.knot)
        verdict = known[offer.knot]
        tested.append({"index": index, "seed": seed, "pair": offer.pair, "third": offer.third, "knot": offer.knot, "gate": verdict})
        if verdict["passes"]:
            require(index == chosen_index and offer.knot == reported_knot, "An earlier seed or different first raw offer passes independently")
            counted["accepted"] += 1
            check_row(index, offer, 4)
            selected = Stream(roster, FALLBACK_SEED + index)
            restored_draw = selected.draw()
            require(restored_draw == offer, "The marked fallback has not consumed exactly one draw on its own seed")
            selected.accept(restored_draw)
            break
        counted["gate_refused"] += 1
        check_row(index, offer, 3)
    require((selected is None) == (chosen_index is None) and sum(counted.values()) == max_seeds,
            "The saved fallback missed the fixed cap or its first valid seed")
    if summary is not None:
        require(summary["seeds_tested"] == max_seeds and len(ranks["raw_ranks"]) == max_seeds
                and summary["raw_ranks_sha256"] == exact.stamp(ranks["raw_ranks"])
                and all(counted[k] == n for k, n in summary["counts"].items()) and summary["distinct_gates_checked"] == len(known),
                "The independent rank replay has different counts, content or number of distinct gate queries")
        if selected is not None:
            version, words, gaussian = selected.rng.getstate()
            require([version, list(words), gaussian] == summary["rng_state_after_first_draw"]
                    and summary["seed"] == FALLBACK_SEED + chosen_index
                    and list(restored_draw.pair) == summary["held_pair"] and restored_draw.third == summary["third"],
                    "The fallback is eligible but would not resume at the same RNG state")
    return {"first_raw_seeds_checked": max_seeds, "decision_counts": dict(counted), "frozen_cap": FALLBACK_LIMIT,
            "all_qualifying_gate_checks": tested}, selected
