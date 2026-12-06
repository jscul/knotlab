"""Independently replay the structural one-birth census on the sealed B387 stages."""

import argparse
from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import combinations, product
import json

from clock387 import path
from origin387 import HERE, MARK, Q, R, WORDS, digest, origin, read_at, require, save
from chronology370 import names
from relations370 import FLIP, Glucose4, clauses, held, literal_state, mask, obeys, word
from replay385 import equal
from score385 import omitted_rosters
from transfer381 import ORIGINALS, ORIGINAL_MASK, reverse_at


SCIENCE = "da45a66aab45f7ddc8043217a3207efe41bd1021"
SLOTS = (0, 1, 3)
FOUR = tuple(f"{i:04b}" for i in range(16))


def state(board):
    return sum(1 << (v - 1) for v in board.get_model() if v > 0)


class ExactGuards:
    """Use temporary queries above the finite real-name range."""

    def __init__(self, first):
        self.current = first

    def fresh(self):
        self.current += 1
        return self.current

    def project_originals(self, board, fixed):
        guard = self.fresh()
        result = set()
        while board.solve(assumptions=fixed + [guard]):
            u = state(board) & ORIGINAL_MASK
            require(u not in result, "The independent original projection repeats a complete input")
            result.add(u)
            board.add_clause([-guard, *[-v for v in held(ORIGINALS, word(u, ORIGINALS))]])
        board.add_clause([-guard])
        return result

    def forces_holder_value(self, board, roster_names, axis, value, slot):
        """Search for a single completion disagreeing on any still-candidate name."""
        fixed, bit = held(axis, value), value[slot]
        require(board.solve(assumptions=fixed), "The claimed previously live target word already fails")
        model = state(board) & mask(roster_names)
        probe = {v for v in roster_names if v != axis[slot] and word(model, (v,)) == bit}
        while probe:
            guard = self.fresh()
            board.add_clause([-guard, *(held((v,), bit.translate(FLIP))[0] for v in sorted(probe))])
            different = board.solve(assumptions=fixed + [guard])
            if different:
                current = state(board)
                reduced = {v for v in probe if word(current, (v,)) == bit}
                require(reduced < probe, "A SAT witness did not contradict any possible forced equality")
                probe = reduced
            board.add_clause([-guard])
            if not different:
                break
        return sorted(probe), model


def source_precondition(g, boards, rename, h, s, bit):
    paired = held(R, s) + held((h,), bit) + held(rename(R), reverse_at(s, 2)) + held(rename((h,)), bit)
    originals = {"immediate_shared": g.project_originals(boards["pair"], paired)}
    for role in ("D", "J"):
        fixed = held(Q, s) + held((44, h), s[2] + bit)
        originals[role] = g.project_originals(boards[role], fixed)
    return {k: len(v) for k, v in originals.items()}


def donors_of(stage):
    payers = {}
    for j, k in enumerate(stage):
        for p in combinations(k, 2):
            payers.setdefault(p, {"index": j, "knot": k})
    return payers


def menu(before, h, equal_names, payers):
    funded, unsupported = [], []
    for pair in combinations(equal_names, 2):
        k = tuple(sorted((h, *pair)))
        require(k not in before, "A realizable word violates an existing knot")
        support = [{"held_pair": p, "third": next(iter(set(k) - set(p))), "first_prefix_donor": payers[p]}
                   for p in combinations(k, 2) if p in payers]
        if support:
            funded.append({"knot": k, "two_forced_names": pair, "payment_orientations": support})
        else:
            unsupported.append(pair)
    return funded, unsupported


def validate_structural_stream(case, physical, independent, published):
    stream = physical["group"]
    all_births = tuple(map(tuple, physical["births"]))
    prefix_audit = independent["measured"]["same_actual_payer_by_birth"]
    require(len(prefix_audit) == len(all_births) == 47 and physical["stage_sha256"] == independent["clock"]["terminal_roster_sha256"],
            "The census reads a different native history")
    preliminary, cuts = omitted_rosters(case, case["births"])
    width = max(names(preliminary + all_births)) + 1

    def rename(axis):
        return tuple(v if v < 27 else v + width for v in axis)

    layouts = {"intact": preliminary, "pair": cuts["immediate"][0] + tuple(rename(k) for k in preliminary),
               "D": cuts["omit_D"][0], "J": cuts["omit_J"][0]}
    g = ExactGuards(2 * width + 1)
    open_paid = True
    born, ours, actual_changed = {}, [], []
    market, market_payers = set(), set()
    counts = Counter(dict.fromkeys(published["tally"], 0))
    known = names(preliminary)
    payers = donors_of(preliminary)
    count_exact_ages = set()
    with ExitStack() as stack:
        boards = {key: stack.enter_context(Glucose4(bootstrap_with=clauses(roster))) for key, roster in layouts.items()}
        actual = boards["intact"]
        before = preliminary
        for i, (law, audited) in enumerate(zip(all_births, prefix_audit, strict=True), MARK + 1):
            require(audited["birth"] == i and tuple(audited["knot"]) == law, "The prebirth payment counts slide to another age")
            counts.update(prebirths=1, all_eleven_paid_prebirths=open_paid)
            for_this_birth = []
            for h in sorted(set(law) & born.keys()):
                source_counts = {}
                if open_paid:
                    for s, bit in product(WORDS, "01"):
                        source_counts[s, bit] = source_precondition(g, boards, rename, h, s, bit)
                for slot in SLOTS:
                    axis = R[:slot] + (h,) + R[slot + 1:]
                    allow = tuple(w for w in FOUR if actual.solve(assumptions=held(axis, w)))
                    full = len(allow) == 16
                    orientation = {}
                    for s, bit in source_counts:
                        local = source_counts[s, bit]
                        if not full or not all(local.values()):
                            continue
                        w = s[:slot] + bit + s[slot + 1:]
                        forced, model = g.forces_holder_value(actual, known, axis, w, slot)
                        funded, unsupported = menu(before, h, forced, payers)
                        options = {k["knot"] for k in funded}
                        record = {"before_actual_birth": i, "holder": h, "replaced_slot": slot, "axes": axis, "source_sign": s,
                                  "h_value": bit, "target_word": w, "prebirth_source_counts": local,
                                  "intact_prebirth_example": literal_state(model, before, axis, w),
                                  "forced_other_names_equal_to_h": forced, "funded_unwritten_triples": funded,
                                  "unfunded_unwritten_other_name_pairs": unsupported, "actual_offer_can_close": law in options}
                        ours.append(record)
                        orientation[w] = record
                        representative = w < w.translate(FLIP)
                        counts.update(signed_with_funded_closure=bool(funded), signed_without_funded_closure=not funded,
                                      signed_with_fewer_than_two_forced=len(forced) < 2,
                                      signed_with_pairs_but_no_payer=bool(unsupported) and not funded,
                                      complementary_with_funded_closure=representative and bool(funded),
                                      complementary_without_funded_closure=representative and not funded,
                                      unfunded_pairs_across_signed_orientations=len(unsupported), funded_triples_across_signed_orientations=len(funded),
                                      paying_aliases_across_signed_orientations=sum(len(x["payment_orientations"]) for x in funded),
                                      observed_closing_signed_orientations=law in options,
                                      observed_closing_complementary_orientations=representative and law in options)
                        market.update((i, k) for k in options)
                        market_payers.update((i, k["knot"], p["held_pair"]) for k in funded for p in k["payment_orientations"])
                    counts.update(observed_direct_panels=1, prebirth_complete_panels=full, all_eleven_paid_complete_panels=full and open_paid,
                                  paid_source_compatible_panels=bool(orientation), signed_orientations=len(orientation),
                                  complementary_orientations=len(orientation) // 2, prebirth_live_words_checked=len(allow))
                    other_names = tuple(v for v in law if v != h)
                    opposite = {w: any(actual.solve(assumptions=held(axis, w) + held((v,), w[slot].translate(FLIP))) for v in other_names)
                                for w in allow} if set(other_names) <= known else dict.fromkeys(allow, True)
                    for_this_birth.append((h, slot, axis, allow, opposite, orientation))
            for key, solver in boards.items():
                for c in clauses((law,)):
                    solver.add_clause(c)
                if key == "pair":
                    for c in clauses((rename(law),)):
                        solver.add_clause(c)
            for h, slot, axis, allow, opposite, orientation in for_this_birth:
                after = tuple(w for w in FOUR if actual.solve(assumptions=held(axis, w)))
                lost = sorted(set(allow) - set(after))
                require(lost == sorted(w for w, possible in opposite.items() if not possible) and set(after) <= set(allow),
                        "The structural rule fails on an actual projection change")
                counts["actual_closed_words_checked"] += len(lost)
                if lost:
                    exact = len(allow) == 16 and len(lost) == 2 and lost[0].translate(FLIP) == lost[1]
                    counts.update(all_observed_changed_panels=1, all_observed_exact_panels=exact, all_observed_exact_words=len(lost) if exact else 0)
                    if exact:
                        count_exact_ages.add(i)
                    actual_changed.append({"birth": i, "actual_knot": law, "holder": h, "replaced_slot": slot, "axes": axis,
                                           "before_count": len(allow), "after_count": len(after), "exact_16_to_14": exact,
                                           "lost_words": lost, "census_compatible_loss": sorted(set(lost) & set(orientation))})
            novel = set(law) - known
            require(novel <= {len(known)}, "The archived birth changes fresh-name identity")
            for h in novel:
                born[h] = i
            known.update(law)
            for p in combinations(law, 2):
                payers.setdefault(p, {"index": len(before), "knot": law})
            before += (law,)
            open_paid = audited["all_eleven_paid"]
    encountered, encountered_payers = set(), set()
    for n, local, payer, third, k, verdict, reason in physical["raw"]:
        triple = (local + MARK, tuple(k))
        if triple in market:
            choice = (*triple, tuple(payer))
            require(choice in market_payers and verdict in ("accepted", "rejected"), "A matching raw row needs an unavailable payer")
            encountered.add(triple)
            encountered_payers.add(choice)
    counts.update(funded_prefix_and_triples=len(market), funded_prefix_triples_and_payers=len(market_payers),
                  funded_prefix_triples_actually_offered=len(encountered), funded_prefix_triples_never_offered=len(market - encountered),
                  funded_prefix_payers_actually_offered=len(encountered_payers), prefixes_with_observed_exact_loss=len(count_exact_ages))
    equal(counts, published["tally"], "independent structural population counts")
    fields = ("before_actual_birth", "holder", "replaced_slot", "axes", "target_word")
    claimed_orientations = {tuple(tuple(x[key]) if key == "axes" else x[key] for key in fields): x for x in published["prebirth_orientations"]}
    for item in ours:
        key = tuple(item[f] for f in fields)
        claim = claimed_orientations.pop(key)
        stage = preliminary + all_births[:item["before_actual_birth"] - MARK - 1]
        literal_state(int(claim["intact_prebirth_example"], 16), stage, item["axes"], item["target_word"])
        equal({k: v for k, v in item.items() if k != "intact_prebirth_example"},
              {k: v for k, v in claim.items() if k != "intact_prebirth_example"}, "full signed forced-identity inventory and payers")
    require(not claimed_orientations and digest(before) == physical["stage_sha256"], "An unscored signed row or altered physical endpoint remains")
    for x, published_x in zip(actual_changed, published["actual_losses"], strict=True):
        equal({k: v for k, v in x.items() if k not in ("lost_words", "census_compatible_loss")},
              {k: v for k, v in published_x.items() if k in x and k != "lost_words"}, "actual shrinking word table")
        equal(x["lost_words"], sorted(published_x["lost_words"]), "actual lost words")
        equal(x["census_compatible_loss"], sorted(w for w, r in published_x["lost_words"].items() if r["eligible_for_prebirth_census"]),
              "source-compatible status of the actual losses")
    return {"stream": stream, "counts": counts, "actual_projection_changes": actual_changed,
            "all_distinct_prefixed_funded_laws": sorted(market), "all_distinct_prefixed_funded_payers": sorted(market_payers),
            "signed_candidate_rows": [{k: r[k] for k in fields} | {"funded": r["funded_unwritten_triples"]} for r in ours if r["funded_unwritten_triples"]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claim", required=True, type=str)
    args = parser.parse_args()
    claim_path = HERE.parent / "one_birth/result.json"
    claimed_bytes = claim_path.read_bytes()
    require(sha256(claimed_bytes).hexdigest() == args.claim, "The audited structural receipt changed after selection")
    published = json.loads(claimed_bytes)
    require(published["scientific_release"] == SCIENCE, "The structural recipe uses a different scientific seal")
    independent = json.loads((HERE / "replay_referee.json").read_bytes())
    require(independent["science_seal"] == SCIENCE, "The independent gate receipts use another history")
    case = origin()
    totals, rows = Counter(), []
    for g, record in enumerate(published["streams"]):
        require(record["stream"] == g, "A structural stream is out of the sealed order")
        receipt = independent["streams"][g]["evidence"]
        raw = (HERE / receipt["file"]).read_bytes()
        require(sha256(raw).hexdigest() == receipt["sha256"], "The independent chronology changed after verification")
        computed = validate_structural_stream(case, read_at(SCIENCE, path(g, "physical")), json.loads(gzip.decompress(raw)), record)
        totals.update(computed["counts"])
        rows.append(computed)
    require(len(rows) == 8, "The census only covered a subset of the released archives")
    equal(totals, published["sum_by_stream"], "structural grand census")
    receipt = save("census_referee.json.gz", {"scientific_release": SCIENCE, "claim_sha256": args.claim, "independent_totals": totals,
                   "streams": rows, "native_draws_generated": 0, "scope": "fixed before-stages of the closed physical tape"}, compressed=True)
    print(receipt)
    print(dict(totals))


if __name__ == "__main__":
    main()
