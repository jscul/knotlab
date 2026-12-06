"""Planning-only incidence counts for the proposed holdable-output study."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
import gzip
import json
from math import comb
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
J_SEAL = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_PATH = "artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json"
J_SHA = "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
K_PATH = "artifacts/CHANGING-READINGS-20261206-001K/CHANGING-READINGS-20261206-001K-E001_private_readings/reading.json.gz"
K_SHA = "c5596d1985d6e852e9b7bbc535035064047e1f250b0b36b4e9e3ca0c4a8b7e74"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return sha256(raw).hexdigest()


def known_sources():
    donor = check_output(["git", "show", f"{J_SEAL}:{J_PATH}"], cwd=ROOT)
    archived_k = (ROOT / K_PATH).read_bytes()
    require((sha(donor), sha(archived_k)) == (J_SHA, K_SHA), "The independently enrolled lower or recorded source changed")
    lower = tuple(map(tuple, json.loads(donor)["base"]))
    record = json.loads(gzip.decompress(archived_k))["first"]
    require(tuple(map(tuple, record["base"])) == lower, "The known K source uses a different lower roster")
    events = tuple(record["events"])
    require(tuple((tuple(e["held_pair"]), e["third"]) for e in events) == (((0, 11), 27), ((0, 27), 28), ((1, 10), 29), ((1, 29), 30), ((11, 27), 29)),
            "The five previously issued offers changed identities")
    return lower, events


def preserved_k_shape(events):
    upper = tuple(tuple(e["knot"]) for e in events)
    original_q = {11, 21, 28, 30}
    relevant = {v for law in upper for v in law} | original_q
    grown = sorted(relevant - set(range(27)))
    rows = []
    for size in (5, 6, 7):
        for output in grown:
            mandatory = original_q | {output}
            old_q_panel = comb(len(relevant-mandatory), size-len(mandatory)) if size >= len(mandatory) else 0
            total = comb(len(relevant)-1, size-1)
            rows.append({"width_including_output": size, "output": output, "axes_choices": total,
                         "contains_the_complete_old_reading": old_q_panel,
                         "after_structural_exclusion": total-old_q_panel})
    incidence = []
    for output in grown:
        inds = [age for age, law in enumerate(upper, 1) if output in law]
        incidence.append({"output": output, "upper_births_containing_output": inds,
                          "held_neighbors_in_the_existing_source": sorted({v for i in inds for v in upper[i-1]} - {output})})
    return {"known_upper_offers": [{"pair": e["held_pair"], "third": e["third"], "knot": e["knot"], "drawn": e["drawn"],
                                     "original_raw_clock": e["raw_draw"], "originally_recorded_donor_positions": e["payer_roster_indices"]} for e in events],
            "old_reading_names": sorted(original_q), "declared_source_names": sorted(relevant), "existing_output_incidence": incidence,
            "axes_counts_by_width_and_output": rows, "total_width_5_to_7_axes_choices": sum(r["axes_choices"] for r in rows),
            "contains_the_complete_old_reading": sum(r["contains_the_complete_old_reading"] for r in rows),
            "total_after_structural_exclusion": sum(r["after_structural_exclusion"] for r in rows)}


def count_template(base):
    pairs = sorted({pair for knot in base for pair in combinations(knot, 2)})
    degrees = Counter(v for pair in pairs for v in pair)
    held = len(pairs)
    directed = tuple(p for pair in pairs for p in permutations(pair))
    memberships, shared = defaultdict(set), defaultdict(set)
    for at, knot in enumerate(base):
        for v in knot:
            memberships[v].add(at)
            shared[tuple(sorted(set(knot)-{v}))].add(v)
    labeled, lower_pairs = 0, 0
    direct_contexts, direct_paths = Counter(), set()
    for u, h in directed:
        roots = {u, h}
        own = memberships[u] | memberships[h]
        for v, j in directed:
            opposite_roots = {v, j}
            if roots & opposite_roots:
                continue
            labeled += 1
            other = memberships[v] | memberships[j]
            lower_pairs += len(own)*len(other) - len(own & other)
            for external, third_names in shared.items():
                if set(external) & (roots | opposite_roots) or j not in third_names:
                    continue
                for measured_a, hidden_a in ((u, h), (h, u)):
                    if hidden_a in third_names:
                        direct_contexts["both_A_measurements"] += 1
                        direct_contexts["A_physically_reused_original_is_measured"] += int(measured_a == u)
                        direct_paths.add((u, h, min(v, j), max(v, j)))
    require(labeled == 4*(held*(held-1) - sum(d*(d-1) for d in degrees.values())), "The ordered-pair incidence count disagrees with its closed form")
    physical = labeled//2
    measurement_assignments = 4*physical
    require(measurement_assignments == 2*labeled, "A distinct private measurement is missing from an orientation")
    by_width = {}
    for width in (5, 6, 7):
        extra = width - 3
        contexts = comb(27-4, extra)
        by_width[width] = {"external_originals": extra, "context_axes_choices_per_measured_role": contexts,
                           "physical_role_context_choices": measurement_assignments*contexts,
                           "signed_context_choices_up_to_complement": measurement_assignments*contexts * (1 << extra),
                           "role_context_and_distinct_lower_assignments_before_signed_filter": 2*lower_pairs*contexts}
    return {"lower_knot_count": len(base), "distinct_original_held_pairs": held, "original_pair_degrees": dict(sorted(degrees.items())),
            "ordered_disjoint_roles_before_either_left_measurement": labeled,
            "canonical_unique_physical_spellings": physical, "unique_spellings_across_three_interleavings": 3*physical,
            "choices_of_measured_private_origination": measurement_assignments, "lower_assignments_for_these_roles": 2*lower_pairs,
            "direct_same_context_motif_without_semantic_tests": dict(direct_contexts), "physical_spellings_in_direct_motif": len(direct_paths),
            "preliminary_counts_by_width": by_width}


def prove_generic_word_rule():
    """Examine the sixteen symbolic input values, without any lower roster."""
    def mixed(*values):
        return 0 < sum(values) < 3

    for u, h, v, j in product((0, 1), repeat=4):
        before, after = set(), set()
        for a, b, o in product((0, 1), repeat=3):
            if mixed(u, h, a) and mixed(v, j, b) and mixed(u, a, o):
                before.add(o)
                if mixed(a, b, o):
                    after.add(o)
        require(before == {0, 1} and after == {t for t in (0, 1) if t in (u, h, v, j)},
                "The symbolic five-name projection reduction gives a different word table")
    return {"symbolic_original_patterns_checked": 16, "symbolic_upper_assignments_per_pattern": 8,
            "statement": "Both output values extend before the close. After the close, o=t extends exactly when t is among u,h,v,j."}


if __name__ == "__main__":
    base, events = known_sources()
    plan = {"lower": {"seal": J_SEAL, "path": J_PATH, "sha256": J_SHA}, "known_K_source": {"path": K_PATH, "sha256": K_SHA},
            "source_shape_only": preserved_k_shape(events), "template_populations": count_template(base),
            "generic_identity": prove_generic_word_rule(), "graded_candidates": 0, "random_draws": 0}
    print(json.dumps(plan, indent=2))
