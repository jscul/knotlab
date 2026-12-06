"""Sample older original readings uniformly within the aligned signed eight-role population."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import resource
from struct import Struct
import sys
from time import perf_counter

from sample_distance_frame import BUCKETS, OldSteps, RankFrame, bucket
from sample_distance_panel import ProjectionCatalogue, signed_context, signed_lower
from sample_distance_stats import interval, summarize


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "GROWN-LOWER-SUPPLY-20261206-001D"
B_TICKET = "GROWN-LOWER-SUPPLY-20261206-001B"
B_FAMILY = B_TICKET + "-E001_size_and_supply"
B_CODE = ROOT / "experiments" / B_TICKET / B_FAMILY
B_ART = ROOT / "artifacts" / B_TICKET / B_FAMILY
ART = ROOT / "artifacts" / TICKET / HERE.name
B_ACTIVATION = "80d1ab286f"
FIXED = ((0, "39"), (0, "51"), (2, "51"), (2, "thinned"), (0, "thinned"))
CHECKPOINTS = (1_000_000, 8_000_000)
CALIBRATION_N = 600_000
RANK_PACK = Struct("<Q")
SETTINGS = {}

sys.path.insert(0, str(B_CODE))
try:
    from grouped_roles import Cohorts, ParentFeasibility, certificate
    from screen_projection import OriginalProjection
    from screen_supply import (FirstJoin, Section, digest, first_source_rows, holds_pair, lower_roster, pair_donors, parents_on, require,
                               source_snapshot, variants_on, write_output)
    from screen_validate import check_positive, load
finally:
    sys.path.remove(str(B_CODE))


def from_old(stream, target):
    base, n, _, binding = source_snapshot(B_ART / f"growth-{stream}.json", B_ACTIVATION, target)
    structural = f"full_finished_{stream}.json.gz" if target == "thinned" else f"screen-stream-{stream}-{target}.json.gz"
    record, sha = load(B_ART / structural)
    counts = record["counts"]
    require(record["base_sha256"] == digest(base) and counts.get("public_group_comparisons", 0) > 0,
            "The old structural frame must be the same native roster")
    return lower_roster(base), n, binding, {"artifact": str((B_ART / structural).relative_to(ROOT)), "sha256": sha,
                                          "nominal": counts["public_group_comparisons"], "eight_distinct": counts["raw_eight_distinct"]}


def seed_for(stream, target, calibration):
    purpose = "closed-catalogue-calibration-v1" if calibration else "older-words-nominal-ranks-v1"
    token = f"{TICKET}|{purpose}|{stream}|{target}"
    return token, int.from_bytes(sha256(token.encode("ascii")).digest(), "big")


def output_rows():
    return {"all": Counter(), "minimum": {d: Counter() for d in BUCKETS}, "avoiding_shared_name": {d: Counter() for d in BUCKETS}}


def sampling_origin(stream, target, calibration, release):
    base, n, binding, old = from_old(stream, target)
    token, seed = seed_for(stream, target, calibration)
    code = tuple(HERE / f for f in ("sample_distance.py", "sample_distance_frame.py", "sample_distance_panel.py", "sample_distance_stats.py"))
    inherited = tuple(B_CODE / f for f in ("screen_supply.py", "screen_catalogue.py", "grouped_roles.py", "screen_projection.py", "screen_validate.py"))
    return {"stream": stream, "target": target, "fold": "calibration" if calibration else "evaluation", "roster_id": f"stream-{stream}-{target}",
            "n": n, "base": base, "base_sha256": digest(base), "base_source": binding, "old_structural_count": old,
            "seed_domain": token, "seed_sha256_hex": f"{seed:064x}", "sample_seal": release,
            "implementation_sha256": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in (*code, *inherited)}}


def signed_row(draw, offered, shared, i, j, family, h_left, h_right, d, d_without, steps, panel, a_live):
    return {"draw": draw, "nominal_rank": offered, "public": shared, "variant_indices": (i, j), "family": family,
            "hidden_roles": (h_left, h_right), "steps": d, "steps_avoiding_shared_name": d_without,
            "profile": steps.profile(h_left, h_right), "profile_avoiding_shared_name": steps.profile(h_left, h_right, shared[0]),
            "projection_index": panel, "A_old_context_both_signs_live": a_live}


def publish_survivor(output_path, origin, proof, panel):
    i, j = proof["physical_variant_indices"]
    path = output_path.with_name(output_path.name.removesuffix(".json.gz") + f"-full-{i}-{j}.json.gz")
    data = origin | {"original_projection": panel, "passing_candidates": [proof]}
    return {"path": str(path), "sha256": write_output(path, data)}


def sample(board, origin, parents, variants, stops, output_path, started, built):
    calibration = origin["fold"] == "calibration"
    base, n = origin["base"], origin["n"]
    frame = RankFrame(parents, variants)
    require(frame.total == origin["old_structural_count"]["nominal"], "The nominal integer frame disagrees with the old structural census")
    ready = perf_counter()
    rng = Random(int(origin["seed_sha256_hex"], 16))
    steps = OldSteps(base, n)
    pools = output_rows()
    ranks = sha256()
    stages_count = Counter()
    signed_draws = []
    full_certificates = {}
    survivor_receipts = []
    projection_kinds = Counter()
    cohorts = Cohorts(board)
    pre_check = frozenset(stops)
    wrote = []
    global_alpha = .05/(len(FIXED) * (1 + 2*len(BUCKETS)) * len(CHECKPOINTS))
    pack = RANK_PACK.pack
    rank_group = bytearray()
    count_all = pools["all"]
    with OriginalProjection(base) as projector, ProjectionCatalogue(projector, base) as projections:
        for draw in range(1, stops[-1]+1):
            offered = rng.randrange(frame.total)
            rank_group.extend(pack(offered))
            shared, i, j = frame.unrank(offered)
            l_measure, l_zero, l_one = frame.shape_masks[frame.shape_ids[i]]
            r_measure, r_zero, r_one = frame.shape_masks[frame.shape_ids[j]]
            p, q = frame.parent_ids[i], frame.parent_ids[j]
            if l_measure & r_measure != 1 << shared[0]:
                stages_count["wrong_measured_overlap"] += 1
            elif frame.cuts[p] & frame.cuts[q]:
                stages_count["repeated_lower_cut"] += 1
            else:
                hidden_left, hidden_right = frame.hidden[p], frame.hidden[q]
                minimum = steps.minimum(hidden_left, hidden_right)
                avoiding = steps.minimum(hidden_left, hidden_right, shared[0])
                count_min = pools["minimum"][bucket(minimum)]
                count_avoid = pools["avoiding_shared_name"][bucket(avoiding)]
                local = count_all, count_min, count_avoid
                for c in local:
                    c["aligned_eight_distinct"] += 1
                vl, vr = variants[i], variants[j]
                roles = ((vl, parents[p], hidden_left), (vr, parents[q], hidden_right))
                z, o = l_zero | r_zero, l_one | r_one
                status = signed_lower(cohorts, roles, z, o)
                for c in local:
                    c[status] += 1
                if status == "signed_eight" and not calibration:
                    key, info = projections.check(l_measure | r_measure)
                    live = signed_context(cohorts, roles, z, o)
                    for c in local:
                        c[info["status"]] += 1
                        c["A_old_context_both_signs_live"] += live
                    family = "".join(sorted((vl.family, vr.family)))
                    signed_draws.append(signed_row(draw, offered, shared, i, j, family, hidden_left, hidden_right, minimum, avoiding, steps, key, live))
                    projection_kinds[info.get("cause", "full")] += 1
                    if info["status"] == "full" and (i, j) not in full_certificates:
                        proof = certificate(draw, family, shared, i, j, z, o, variants, parents, cohorts, origin["roster_id"], n)
                        check_positive(origin, proof)
                        proof.update(projection_index=key, A_old_context_both_signs_live=live,
                                     proper_original_projection_separate_diagnostic=info)
                        full_certificates[i, j] = proof
                        survivor_receipts.append(publish_survivor(output_path, origin, proof, info))
            if draw % 8192 == 0 or draw in pre_check:
                ranks.update(rank_group)
                rank_group.clear()
            if draw in pre_check:
                require(draw == sum(stages_count.values()) + count_all["aligned_eight_distinct"], "The sampled nominal positions do not partition")
                require(count_all["aligned_eight_distinct"] == sum(count_all[k] for k in ("no_intact_original", "some_cut_failed", "signed_eight")),
                        "The aligned sample does not partition the signed gates")
                report = origin | {"raw_nominal_draws": draw, "nominal_rank_sha256_le_u64": ranks.hexdigest(), "nominal_screen": dict(stages_count),
                                   "weighted_by": "equal integer rank probability with replacement, then the literal signed condition",
                                   "whole_sample_counts": dict(count_all), "new_native_draws": 0,
                                   "one_nominal_draw_probability": f"1/{frame.total}",
                                   "elapsed_seconds": {"sources_and_roles": built-started, "rank_frame": ready-built, "sampling": perf_counter()-ready},
                                   "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
                if calibration:
                    exact, artifact_sha = load(B_ART / "grouped_stream2_39.json.gz")
                    old_total = exact["counts"]["public_group_comparisons"]
                    old_signed = exact["counts"]["signed_cuts_pass"]
                    require(exact["counts"]["signed_unopened"] == 0 and old_total == frame.total and exact["base_sha256"] == origin["base_sha256"],
                            "The calibration requires the closed full signed catalogue")
                    report["closed_calibration"] = {"artifact_sha256": artifact_sha, "nominal": old_total, "signed": old_signed,
                                                    "exact_nominal_signed_fraction": old_signed/old_total,
                                                    "calibration_signed_fraction": count_all["signed_eight"]/draw,
                                                    "calibration_95": interval(count_all["signed_eight"], draw, .05)}
                else:
                    report.update(conditional_original_fraction=summarize(pools, global_alpha),
                                  simultaneous_alpha_per_interval=global_alpha, signed_draws=signed_draws, original_projections=projections.rows,
                                  original_projection_causes_by_draw=dict(projection_kinds), native_paid_candidates=list(full_certificates.values()),
                                  survivor_receipts=survivor_receipts, distinct_sampled_signed_spellings=len({tuple(s["variant_indices"]) for s in signed_draws}))
                path = output_path.with_name(output_path.name.removesuffix(".json.gz") + f"-at-{draw}.json.gz")
                checksum = write_output(path, report)
                wrote.append({"path": str(path), "sha256": checksum, "raw_draws": draw, "counts": dict(count_all),
                              "sampling_seconds": report["elapsed_seconds"]["sampling"]})
    return wrote


def compute(stream, target, output_path, calibration=False, release=None, frozen=None):
    started = perf_counter()
    origin = sampling_origin(stream, target, calibration, release)
    if frozen is not None:
        for key in ("seed_domain", "seed_sha256_hex", "base_sha256"):
            require(origin[key] == frozen[key], "A frozen source identity or RNG seed changed")
        require(frozen["growth_receipt_sha256"] == origin["base_source"]["sha256"]
                and frozen["structural_receipt_sha256"] == origin["old_structural_count"]["sha256"], "A frozen lower receipt changed")
    base = origin["base"]
    donors = pair_donors(base)
    with Section(base) as board:
        sources, source_counts = first_source_rows(board, donors, tuple(donors), FirstJoin, holds_pair)
        parents, parent_counts = parents_on(ParentFeasibility(board), sources)
        variants = variants_on(parents)
        origin.update(held_public_pairs=len(donors), source_counts=source_counts, parent_counts=parent_counts,
                      physical_variants=len(variants))
        built = perf_counter()
        stops = (CALIBRATION_N,) if calibration else CHECKPOINTS
        records = sample(board, origin, parents, variants, stops, output_path, started, built)
    return {"stream": stream, "target": target, "n": origin["n"], "sample_receipts": records, "elapsed_seconds": perf_counter()-started}


def setup(params):
    """Shared runner entry point. A sealed D contract is required for production."""
    contract_sha = params["contract_sha256"]
    blob = (HERE / "contract.json").read_bytes()
    require(sha256(blob).hexdigest() == contract_sha, "The designated experiment contract has different bytes")
    contract = json.loads(blob)
    require(contract["ticket"] == TICKET and contract["status"] == "Frozen", "The D sample needs its frozen experiment contract")
    plan_sha = params["runs_sha256"]
    plan_blob = (HERE / "sample_distance_runs.json").read_bytes()
    require(sha256(plan_blob).hexdigest() == plan_sha, "The designated RNG and resource plan has different bytes")
    plan = json.loads(plan_blob)
    require(plan["contract_sha256"] == contract_sha and tuple(plan["checkpoints"]) == CHECKPOINTS
            and tuple((row["stream"], row["target"]) for row in plan["cells"]) == FIXED, "The frozen run settings changed")
    for path, expected in plan["implementation_sha256"].items():
        require(sha256((ROOT / path).read_bytes()).hexdigest() == expected, f"Frozen implementation changed: {path}")
    pool = params.get("pool", "all")
    require(pool in ("all", "checkpoints", "thinned"), "Unknown registered execution pool")
    SETTINGS.update(seal={"contract_sha256": contract_sha, "sample_distance_runs_sha256": plan_sha},
                    pool=pool, output=Path(params.get("artifact_dir", ART)), cells=plan["cells"])


def cases():
    """Cheap case enumeration for the shared runner."""
    for row in SETTINGS["cells"]:
        stream, target = row["stream"], row["target"]
        if SETTINGS["pool"] == "all" or (SETTINGS["pool"] == "thinned") == (target == "thinned"):
            yield f"stream-{stream}-{target}", row


def run(case_id, payload):
    stem = SETTINGS["output"] / f"sample_distance_{case_id}.json.gz"
    return compute(payload["stream"], payload["target"], stem, release=SETTINGS["seal"], frozen=payload)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--calibration", action="store_true", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(args.output.name.startswith("sample_distance_") and args.output.name.endswith(".json.gz"), "Use an owned calibration path")
    print(json.dumps(compute(2, "39", args.output, calibration=True)), flush=True)
