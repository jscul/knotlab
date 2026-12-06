"""Reproduce the registered held-output screen from the sealed J and K sources."""

from collections import Counter
from itertools import permutations, product
import json
from time import perf_counter

from grade import grade, sides
from known import read_known
from population import J_PATH, J_SEAL, J_SHA, K_PATH, K_SHA, count_template, known_sources, prove_generic_word_rule, require
from sectors import ART, OriginalFrame, design, issue, side_frame


def width_five_cases(sectors):
    """Give every pair of disjoint qualifying side contexts in the numeric order."""
    for sector in sectors:
        public = tuple(sector["public_names"])
        values = tuple(map(int, sector["public_word"]))
        for left, right in permutations(sector["sides"], 2):
            roots_a, roots_b = tuple(left["root_pair"]), tuple(right["root_pair"])
            if set(roots_a) & set(roots_b):
                continue
            measured = (left["measured"], right["measured"])
            distinct = tuple((a["index"], b["index"]) for a, b in product(left["cuts"], right["cuts"])
                             if a["index"] != b["index"])
            for oriented_a in permutations(roots_a):
                roots = oriented_a + roots_b
                key = (roots, measured, public, values)
                spec = {"roots": roots, "measured": measured, "public_names": public, "public_values": values}
                yield key, spec, distinct


def resolution_witness(frame, verified):
    """Record the signed inference excluding the nominated measured word."""
    spec = verified["spec"]
    names = tuple(n+1 for n in spec["public_names"])
    public_clause = tuple(n if value == 0 else -n for n, value in zip(names, spec["public_values"], strict=True))
    left, right = sides(spec)
    cut_indices = verified["chosen_lower_indices"]
    left_clause = (*public_clause, -(left[0]+1), -28)
    right_clause = (*public_clause, -(right[0]+1), -29)
    source = []
    for (measured, hidden), cut, derived in zip((left, right), cut_indices, (left_clause, right_clause), strict=True):
        direct = tuple(spec["public_values"]) == (0, 0) and set(frame.base[cut]) == set(spec["public_names"]) | {hidden}
        proof = {"projected_side_clause": derived, "lower_index": cut, "mapped_operand": -derived[-1]-1}
        if direct:
            proof["direct_lower_resolution_premises"] = ((*public_clause, hidden+1), (-(measured+1), -(hidden+1), derived[-1]))
        else:
            proof["projected_side_clause_basis"] = "Exact isolated original-input implication plus the relevant introducing knot."
        source.append(proof)
    return {"notation": "Signed one-based integer literals. Complement every literal for the other sign.",
            "closing_positive_clause": (28, 29, 30), "sides": source,
            "resolve_on_a": (*public_clause, -(left[0]+1), 29, 30),
            "resolve_on_b": (*public_clause, -(left[0]+1), -(right[0]+1), 30)}


def first_width_five(frame, rows):
    candidates = sorted(width_five_cases(rows))
    require(len(candidates) == len({key for key, _, _ in candidates}), "A physical and measurement role is counted twice")
    options = {"both_intact_side_forces": len(candidates), "with_two_distinct_isolated_lower_options": sum(bool(cuts) for _, _, cuts in candidates),
               "distinct_physical_paths_at_both_intact_side_forces": len({key[0] for key, _, _ in candidates})}
    counts = Counter()
    reached = []
    for rank, (_, spec, cuts) in enumerate(candidates, 1):
        if not cuts:
            counts["no_distinct_isolated_lower_options"] += 1
            continue
        result = grade(frame, spec, cuts)
        counts[result["status"]] += 1
        if result["status"] == "verified":
            result["signed_resolution"] = resolution_witness(frame, result)
            return {"stop": "first_paid_width_five_witness", "winner_rank_in_two_force_roles": rank, "screen_counts": options,
                    "graded_prefix_counts": dict(counts), "evaluated_roles_before_winner": reached, "first_witness": result,
                    "unopened_width_five_roles_after_both_intact_side_forces": len(candidates)-rank,
                    "wider_template_panels_opened": 0}
        reached.append({"rank": rank, "spec": spec, "status": result["status"]})
    return {"stop": "no_paid_width_five_witness", "screen_counts": options, "graded_prefix_counts": dict(counts),
            "evaluated_roles_before_wider_search": reached, "first_witness": None}


def main():
    started = perf_counter()
    base, events = known_sources()
    bound_design = design()
    frame = OriginalFrame(base)
    k = read_known(frame, events)
    k_ref = issue(ART / "known_source.json.gz", {"design": bound_design, "K": {"path": K_PATH, "sha256": K_SHA}, "readings": k}, perf_counter()-started)
    side_started = perf_counter()
    index = side_frame(frame)
    side_ref = issue(ART / "side_sectors.json.gz", index, perf_counter()-side_started)
    search = first_width_five(frame, index["sectors"])
    require(search["first_witness"] is not None, "No width-five witness. Wider registered template comparisons remain pending.")
    evidence = {"design": bound_design, "lower": {"seal": J_SEAL, "path": J_PATH, "sha256": J_SHA}, "known_source": k_ref,
                "side_index": side_ref, "combinatorial_population": count_template(base), "four_write_extension_identity": prove_generic_word_rule(),
                "class": "exact_native_support_enumeration_on_an_independently_grown_lower", "new_raw_draws": 0,
                "width_five_order": "physical oriented roots, private measured originals, public names, signed public values. Normalize a missing output to 0 by full complement.",
                "wider_template_reading_status": "existence stop at width five", "result": search}
    elapsed = perf_counter()-started
    receipt = issue(ART / "result.json.gz", evidence, elapsed)
    winner = search["first_witness"]
    print(json.dumps({"receipt": receipt, "seconds": elapsed, "K_panels": len(k["panels"]), "rank": search["winner_rank_in_two_force_roles"],
                      "scope": search["screen_counts"], "prefix": search["graded_prefix_counts"], "spec": winner["spec"],
                      "axes": winner["axes"], "losses": winner["complete_word_table"]["losses"], "cuts": winner["chosen_lower_indices"],
                      "same_sign_payer": winner["same_sign_payer"]}, allow_nan=False))


if __name__ == "__main__":
    main()
