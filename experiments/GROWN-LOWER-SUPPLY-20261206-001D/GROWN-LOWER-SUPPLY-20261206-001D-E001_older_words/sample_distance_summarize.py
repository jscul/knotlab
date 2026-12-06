"""Bind the five sampled endpoints, verified paid handoffs and the 39-to-36 reuse."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from sample_distance_check import read, require


def transport_36(doc, prior):
    after_names = doc["base_source"]["physical_name_for_original_index"]
    before_names = prior["source_receipt"]["physical_name_for_original_index"]
    after = [[after_names[v] for v in knot] for knot in doc["base"]]
    before = [[before_names[v] for v in knot] for knot in prior["base"]]
    added = prior["raw_independent_original_knot"]
    require(after == before + [added] and set(added).isdisjoint(before_names), "The 36-to-39 comparison is not an isolated fresh knot")
    for sampled in doc["signed_draws"]:
        panel = doc["original_projections"][sampled["projection_index"]]
        used = {sampled["public"][0], *panel["axes"], *sampled["hidden_roles"][0], *sampled["hidden_roles"][1]}
        require({after_names[v] for v in used}.isdisjoint(added), "A sampled signed role mentioned the isolated component")
    return {"stream": 0, "n": 36, "shared_observation": doc["roster_id"], "added_isolated_raw_knot": added,
            "earlier_base_sha256": prior["base_sha256"], "later_base_sha256": doc["base_sha256"],
            "same_signed_population_and_step_counts": True,
            "source_theorem": "proofs/GROWN-LOWER-SUPPLY-20261206-001T/GROWN-LOWER-SUPPLY-20261206-001T-P001_isolated_original/proof.md"}


def summarize(folder, prior_path):
    audit_path = folder / "sample_distance_full_audit.json"
    audit_raw = audit_path.read_bytes()
    trusted = {x["source"]: x for x in json.loads(audit_raw)["cases"]}
    require(len(trusted) == 5, "All five endpoint samples must have independent audits")
    summary = []
    transport = None
    for path in sorted(folder.glob("sample_distance_stream-*-at-8000000.json.gz")):
        doc, digest = read(path)
        audit = trusted.pop(path.name)
        require(audit["sha256"] == digest and doc["raw_nominal_draws"] == 8_000_000, "A sampled endpoint changed after audit")
        start, start_sha = read(path.with_name(path.name.replace("8000000", "1000000")))
        require(doc["signed_draws"][:len(start["signed_draws"])] == start["signed_draws"]
                and start["original_projections"] == doc["original_projections"][:len(start["original_projections"])], "The one-million checkpoint changed")
        kinds = Counter()
        for survivor in doc["survivor_receipts"]:
            p = Path(survivor["path"])
            hand, packet_hash = read(folder / p.name)
            require(packet_hash == survivor["sha256"] and hand["base_sha256"] == doc["base_sha256"], "A full-candidate handoff changed")
            role = hand["passing_candidates"][0]
            kinds[role["family"], role["A_old_context_both_signs_live"]] += 1
        require(sum(kinds.values()) == audit["distinct_full_candidate_receipts"], "The count of full handoffs changed")
        if doc["roster_id"] == "stream-0-39":
            prior, prior_sha = read(prior_path)
            transport = transport_36(doc, prior) | {"earlier_receipt_sha256": prior_sha, "later_sample_sha256": digest}
        distance_sensitive = sum(row["steps"] != row["steps_avoiding_shared_name"] for row in doc["signed_draws"])
        matrices_sensitive = sum(row["profile"] != row["profile_avoiding_shared_name"] for row in doc["signed_draws"])
        summary.append({"roster_id": doc["roster_id"], "n": doc["n"], "native_lower_seed": doc["base_source"]["seed"],
                        "nominal_draws": doc["raw_nominal_draws"], "receipt": path.name, "receipt_sha256": digest, "first_million_sha256": start_sha,
                        "nominated": doc["old_structural_count"], "estimates": audit["conditional"],
                        "obstructions": doc["original_projection_causes_by_draw"],
                        "minimum_step_changes_when_avoiding_shared": distance_sensitive, "profile_changes_when_avoiding_shared": matrices_sensitive,
                        "full_distinct_handoffs": len(doc["survivor_receipts"]),
                        "full_by_type_and_live_A_context": [{"type": kind, "live_A_context": live, "count": c} for (kind, live), c in sorted(kinds.items())],
                        "elapsed_seconds": doc["elapsed_seconds"], "peak_rss_kib": doc["peak_rss_kib"]})
    require(not trusted and transport is not None, "The final sample does not cover the registered frame")
    return {"samples": summary, "shared_36_name_observation": transport,
            "all_sample_audit_sha256": sha256(audit_raw).hexdigest(), "total_nominal_positions_audited": sum(row["nominal_draws"] for row in summary),
            "full_occurrences_routed_to_paid_test": sum(row["full_distinct_handoffs"] for row in summary),
            "population": "Separate conditional samples of signed eight-cause physical roles on each fixed native lower, with replacement"}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("prior_36", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = summarize(args.folder, args.prior_36)
    blob = (json.dumps(result, separators=(",", ":")) + "\n").encode()
    with args.output.open("xb") as file:
        file.write(blob)
    print(sha256(blob).hexdigest())
