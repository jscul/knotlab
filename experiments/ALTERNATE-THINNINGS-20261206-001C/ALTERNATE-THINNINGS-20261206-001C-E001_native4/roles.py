"""Time and execute the inherited eight-source index and sixteen-cause screen on actual new lower rosters."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from gzip import decompress
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter, process_time

from height import COARSE, COARSE_PHYSICAL_SHA, HERE, OFFER_CAP, ROOT, SEED, TICKET, authorize, digest, fingerprint, require, write


OLDER = "SIXTEEN-CAUSES-20261206-001A"
BASELINE = ROOT / "experiments" / OLDER / (OLDER + "-E001_sixteen_roles")
sys.path.insert(0, str(BASELINE))
try:
    from enroll_roles import preceding as previous
    from original_projection import Limits, OriginalScreen
    from scan_pairs import base_payers, prepare, signed_tests
    from screen_supply import Parent, flags, source_index
finally:
    sys.path.remove(str(BASELINE))


EARLY_RANKS = 1_000_000
FINAL_RANKS = 8_000_000
SPREAD = 64
FULL_ORIENTATION_CEILING = 5_000_000
PARENT_STORAGE_CEILING = 360_000
SOURCE_PAIR_VISIT_CEILING = 4_000_000
ROLE_CEILING = 2048
PROJECTION_LIMITS = Limits(exact_words=1 << 19)


def read_file(path):
    blob = Path(path).read_bytes()
    return json.loads(decompress(blob) if Path(path).suffix == ".gz" else blob)


def component_pairs(donors):
    """Grow's held pairs also identify the independent components of lower state constraints."""
    linked = defaultdict(set)
    for a, b in donors:
        linked[a].add(b)
        linked[b].add(a)
    by_vertex = {}
    for name in sorted(linked):
        if name in by_vertex:
            continue
        pending = [name]
        by_vertex[name] = name
        while pending:
            v = pending.pop()
            for other in linked[v]:
                if other not in by_vertex:
                    by_vertex[other] = name
                    pending.append(other)
    groups = defaultdict(dict)
    for pair, options in donors.items():
        groups[by_vertex[pair[0]]][pair] = options
    return groups, by_vertex


def first_index(board, donors, terminal):
    groups, by_vertex = component_pairs(donors)
    # Across components the old held operand pair is free under the public
    # pins. It cannot furnish a forced feed. The index removes only this case.
    total = len(donors)
    full_cost = 8 * sum(len(held) ** 2 for held in groups.values())
    full = total <= SPREAD or terminal and full_cost <= FULL_ORIENTATION_CEILING
    slots = tuple(range(total)) if full else tuple((2*i + 1) * total // (2*SPREAD) for i in range(SPREAD))
    selected = {pair: rank for rank, pair in enumerate(donors) if rank in slots}
    scans = defaultdict(list)
    for pair in selected:
        scans[by_vertex[pair[0]]].append(pair)
    sources, counts = [], Counter()
    timings = []
    for label, public in scans.items():
        started = perf_counter()
        catalogue, local = previous.first_source_rows(board, groups[label], public, previous.FirstJoin, previous.holds_pair)
        sources.extend(catalogue)
        counts.update(local)
        timings.append({"component": label, "public_paid_pairs": len(public), "local_held_pairs": len(groups[label]),
                        "seconds": perf_counter() - started})
    # Re-establish the inherited sorted public/sign/feed order across independent components.
    sources.sort(key=lambda row: (row.public, row.signs, row.feeds))
    return tuple(sources), dict(counts), {"held_public_pairs": total, "tested_count": len(slots),
                                        "all_opened": full, "rank_ids_zero_based": slots,
                                        "unopened": total - len(slots), "threshold_for_full": FULL_ORIENTATION_CEILING,
                                        "upper_bound_force_probes_if_full": full_cost, "component_timing": timings}


def parent_index(board, sources, donors, *, visit_ceiling=SOURCE_PAIR_VISIT_CEILING, row_ceiling=PARENT_STORAGE_CEILING):
    """Use the archived parents_on tests and order, with limits inside its products."""
    groups = source_index(sources)
    parents, counts = [], Counter()
    original_state = lru_cache(maxsize=32768)(previous.ParentFeasibility(board).witness)
    intern_names = lru_cache(maxsize=65536)(frozenset)
    stop = None
    last = None
    for i, left in enumerate(sources):
        partners = set.union(*(groups[p] for p in left.signs))
        for j in sorted(k for k in partners if k > i):
            if counts["source_pair_visits"] == visit_ceiling:
                stop = "source_pair_visit_ceiling"
                break
            counts["source_pair_visits"] += 1
            last = (i, j)
            right = sources[j]
            if len(set(left.public) & set(right.public)) != 1:
                continue
            public = frozenset((*left.public, *right.public))
            measured = set(left.measured + right.measured)
            if len(measured) not in (3, 4) or measured & public:
                continue
            common = flags((*left.signs, *right.signs, *((m, 1) for m in sorted(measured))))
            feeds = left.feeds + right.feeds
            hidden = {h for _, h in feeds}
            if common is None or hidden & dict(common).keys():
                continue
            counts["compatible_old_parent_roles"] += 1
            if original_state(common) is None:
                counts["unrealizable_old_parent_pins"] += 1
                continue
            checks = tuple(flags((*common, (h, 0), (feeds[k ^ 1][1], 1))) for k, (_, h) in enumerate(feeds))
            have = 0
            for cut_l, cut_r in product(left.cuts, right.cuts):
                cuts = (*cut_l, *cut_r)
                if len(set(cuts)) < 4 or any(not previous.holds_pair(donors, pair, cut) for pair, cut in product(feeds, cuts)):
                    continue
                if not all(original_state(check, cut) is not None for check, cut in zip(checks, cuts, strict=True)):
                    continue
                full_names = intern_names(tuple(sorted(set(dict(common)) | hidden | {v for cut in cuts for v in board.base[cut]})))
                parents.append(Parent((left, right), common, public, cuts, full_names))
                have += 1
                if len(parents) == row_ceiling:
                    stop = "four_cause_parent_row_ceiling"
                    break
            counts["four_cause_parent_rows"] += have
            counts["old_parent_roles_without_distinct_crossed_returns"] += not have
            if stop:
                break
        if stop:
            break
    return tuple(parents), dict(counts), {"index_exhausted": stop is None, "stop": stop, "last_visited_source_pair": last,
                                         "pair_visit_ceiling": visit_ceiling, "four_cause_parent_row_ceiling": row_ceiling}


def eight_roles(frame, old, parents, variants, original, roster, rank_budget, seed_domain):
    counts = Counter()
    chosen = []
    distinct = set()
    unresolved = set()
    pack_size = max(8, (frame.total.bit_length() + 7) // 8)
    rank_sha = sha256()
    seed_key = sha256(seed_domain.encode("ascii")).hexdigest()
    rng = Random(int(seed_key, 16))
    rank_block = bytearray()
    if frame.total:
        for draw in range(1, rank_budget + 1):
            rank = rng.randrange(frame.total)
            rank_block.extend(rank.to_bytes(pack_size, "little"))
            if draw % 8192 == 0:
                rank_sha.update(rank_block)
                rank_block.clear()
            shared, i, j = frame.unrank(rank)
            a, z, o = frame.shape_masks[frame.shape_ids[i]]
            b, w, q = frame.shape_masks[frame.shape_ids[j]]
            if a & b != 1 << shared[0]:
                counts["wrong_measured_overlap"] += 1
                continue
            l, r = frame.parent_ids[i], frame.parent_ids[j]
            if frame.cuts[l] & frame.cuts[r]:
                counts["repeated_lower_cut"] += 1
                continue
            counts["eight_different_cuts"] += 1
            left, right = variants[i], variants[j]
            sides = ((left, parents[l], frame.hidden[l]), (right, parents[r], frame.hidden[r]))
            zero, one = z | w, o | q
            status = previous.signed_lower(old, sides, zero, one)
            counts[status] += 1
            if status != "signed_eight":
                continue
            panel = original.check(a | b)
            panel_status = panel["status"]
            counts["original_" + panel_status] += 1
            if panel_status == "unresolved":
                unresolved.add((i, j))
            if panel_status != "full" or (i, j) in distinct:
                continue
            distinct.add((i, j))
            if len(chosen) >= ROLE_CEILING:
                continue
            family = "".join(sorted((left.family, right.family)))
            proof = previous.certificate(draw, family, shared, i, j, zero, one, variants, parents, old,
                                         roster["roster_id"], roster["n"])
            previous.check_positive(roster, proof)
            chosen.append({"proof": proof, "draw": draw, "nominal_rank": rank, "older_original_projection": panel})
    rank_sha.update(rank_block)
    actual = rank_budget if frame.total else 0
    assert counts["wrong_measured_overlap"] + counts["repeated_lower_cut"] + counts["eight_different_cuts"] == actual
    assert counts["no_intact_original"] + counts["some_cut_failed"] + counts["signed_eight"] == counts["eight_different_cuts"]
    assert sum(counts["original_" + sup] for sup in ("missing", "unresolved", "full")) == counts["signed_eight"]
    return chosen, {"role_seed_domain": seed_domain, "role_seed_sha256": seed_key,
                    "nominal_rank_budget": rank_budget, "nominal_draws": actual, "nominal_population": frame.total,
                    "rank_sequence_sha256": rank_sha.hexdigest(), "rank_encoding_little_endian_bytes": pack_size,
                    "counts": dict(counts), "distinct_full_eight_spellings": len(distinct), "retained": len(chosen),
                    "full_spellings_outside_fixed_2048": len(distinct) - len(chosen),
                    "distinct_unresolved_eight_spellings": len(unresolved),
                    "unresolved_eight_example_identities": sorted(unresolved)[:32]}


def sixteen_roles(chosen, cohorts, original, base):
    roles = [prepare(row) for row in chosen]
    payers = base_payers(base)
    counts = Counter()
    per_read = defaultdict(Counter)
    positives, examples = [], {}
    identity = sha256()
    for i, left in enumerate(roles):
        for j in range(i + 1, len(roles)):
            right = roles[j]
            shared = left.observed & right.observed
            if not shared or shared & (shared - 1):
                counts["wrong_measured_overlap"] += 1
                continue
            if left.cut_mask & right.cut_mask:
                counts["reused_lower_knots"] += 1
                continue
            counts["one_measured_shared_and_sixteen_distinct"] += 1
            observed = left.observed | right.observed
            verdict = original.check(observed)
            crossed = signed_tests(cohorts, payers, left, right, shared)
            public_both = bool(shared & left.public & right.public)
            both_top_public = (1 << left.old_eight_shared_name) == (1 << right.old_eight_shared_name) == shared
            strong = (public_both and crossed["part_outputs_aligned"] and crossed["signed_original_intact"]
                      and crossed["earlier_A_intact_context"] and crossed["signed_lower_returns"] == 16
                      and not crossed["unpaid_original_payers"])
            status = verdict["status"]
            count = per_read[status]
            for target in (counts, count):
                target["projection_" + status] += 1
                target[verdict.get("cause", "projection_" + status + "_method")] += 1
                target["shared_public_in_ancestries"] += public_both
                target["shared_eight_join_public"] += both_top_public
                target["output_polarity_aligned"] += crossed["part_outputs_aligned"]
                target["aligned_and_shared_ancestral_public"] += crossed["part_outputs_aligned"] and public_both
                target["intact_signed"] += crossed["signed_original_intact"]
                target["intact_with_earlier_A_closings"] += crossed["earlier_A_intact_context"]
                target["all_16_literal_signed_returns"] += crossed["signed_lower_returns"] == 16
                target["original_payer_absent_in_cut"] += bool(crossed["unpaid_original_payers"])
                target["all_signed_and_paid_necessary_conditions"] += strong
            identity.update(f"{i}:{j}:{status}:{int(strong)}\n".encode("ascii"))
            if status not in examples or status == "full":
                saved = {"role_indices": (i, j), "shared_original": shared.bit_length() - 1,
                         "joint_projection": verdict, "shared_original_public_in_both_ancestries": public_both,
                         "all_signed_and_paid_necessary_conditions": strong,
                         "signed_control": signed_tests(cohorts, payers, left, right, shared, full=True)}
                examples.setdefault(status, saved)
                if status == "full":
                    positives.append(saved)
    comparisons = len(roles) * (len(roles) - 1) // 2
    assert sum(counts[k] for k in ("wrong_measured_overlap", "reused_lower_knots", "one_measured_shared_and_sixteen_distinct")) == comparisons
    return {"comparisons": comparisons, "counts": dict(counts), "by_original_projection": per_read,
            "eligible_pair_sequence_sha256": identity.hexdigest(), "examples": examples,
            "every_full_original_pair": positives, "any_full_and_all_signed_necessary": any(
                row["all_signed_and_paid_necessary_conditions"] for row in positives)}


def score(snapshot, budget, *, label, target_scope, publish=True):
    started = perf_counter()
    cpu_start = process_time()
    names = list(snapshot["physical_name_for_original_index"])
    physical = snapshot["physical_roster"]
    base = previous.lower_roster(snapshot["base"]) if physical else ()
    require(tuple(tuple(names[v] for v in knot) for knot in base) == tuple(map(tuple, physical))
            and digest(physical) == snapshot["physical_roster_sha256"], "Does not reproduce the timed physical lower")
    require(len(names) == snapshot["n"] and names == sorted(set(names)), "Invalid compacting map for screen")
    roster = {"base": base, "n": len(names), "roster_id": label, "physical_roster_sha256": digest(physical),
              "physical_name_for_original_index": names, "targets": snapshot["targets"]}
    donors = previous.pair_donors(base)
    seed_domain = f"{TICKET}|sixteen-role-native4|{target_scope}|{roster['physical_roster_sha256']}"
    output = roster | {"separate_literal_parent_assembly_or_upper_growth_run": False}

    def mark(message, **details):
        if publish:
            print(json.dumps({"phase": message, "target": label, "seconds": round(perf_counter() - started, 3), **details}), flush=True)

    if not base:
        return output | {"outcome": "executed_empty_lower_and_role_screen", "source_search": {"held_public_pairs": 0,
                                                                                         "tested_count": 0},
                         "eight_role_search": {"nominal_rank_budget": budget, "nominal_draws": 0, "nominal_population": 0,
                                               "distinct_full_eight_spellings": 0}, "sixteen_role_search": {"comparisons": 0},
                         "elapsed_seconds": perf_counter() - started, "CPU_seconds": process_time() - cpu_start}
    with previous.Section(base) as board, OriginalScreen(base, PROJECTION_LIMITS) as original:
        sources, source_counts, source_search = first_index(board, donors, target_scope == "terminal")
        source_seconds = perf_counter() - started
        mark("first_sources_indexed", sources=len(sources), opened=source_search["tested_count"], held=len(donors))
        output.update(source_search=source_search, source_counts=source_counts, first_source_seconds=source_seconds)
        parents, parent_counts, index_stop = parent_index(board, sources, donors)
        parent_seconds = perf_counter() - started - source_seconds
        output.update(parent_counts=parent_counts, parent_seconds=parent_seconds, first_sources=len(sources),
                      four_cause_parents=len(parents), parent_index=index_stop)
        mark("four_cause_parents_indexed", parents=len(parents))
        variants = previous.variants_on(parents)
        frame = previous.RankFrame(parents, variants)
        mark("nominal_frame_indexed", nominal=frame.total, variants=len(variants), parent_index=index_stop)
        index_seconds = perf_counter() - started
        old = previous.Cohorts(board)
        chosen, rank_counts = eight_roles(frame, old, parents, variants, original, roster, budget, seed_domain)
        mark("eight_role_screen_complete", enrolled=len(chosen), draws=rank_counts["nominal_draws"])
        ranks_seconds = perf_counter() - started - index_seconds
        tests = sixteen_roles(chosen, old, original, base)
        mark("sixteen_role_screen_complete", pairs=tests["comparisons"], counts=tests["counts"])
        panel_counts = dict(Counter(data["status"] for data in original.panels.values()))
        return output | {"outcome": "screen_executed", "role_variants": len(variants), "parent_rows_in_rank_frame": len(parents),
                         "eight_role_search": rank_counts, "sixteen_role_search": tests, "retained_eight_roles": chosen,
                         "original_projection_limits": vars(PROJECTION_LIMITS), "original_projections_cached": panel_counts,
                         "index_seconds": index_seconds, "rank_loop_seconds": ranks_seconds,
                         "pair_comparison_seconds": perf_counter() - started - index_seconds - ranks_seconds,
                         "elapsed_seconds": perf_counter() - started, "CPU_seconds": process_time() - cpu_start,
                         "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}


def old_snapshot(mode, source):
    if mode == "archived4":
        return read_file(source)["read"]
    archive = read_file(COARSE)
    row, = [r for r in archive["snapshots"] if r["target_sizes"] == ["thinned"]]
    names = row["physical_name_for_original_index"]
    return {"targets": ("archived80",), "n": row["original_n"], "base": row["roster"],
            "physical_name_for_original_index": names, "physical_roster_sha256": row["physical_roster_sha256"],
            "physical_roster": tuple(tuple(names[v] for v in knot) for knot in row["roster"])}


def checked_snapshot(raw, target, release):
    require(raw["release"] == release and raw["height"] == 4 and raw["source"]["sha256"] == fingerprint(COARSE)["sha256"]
            and raw["coarse_sha256"] == COARSE_PHYSICAL_SHA and raw["seed"] == SEED and raw["offer_cap"] == OFFER_CAP
            and raw["implementation"] == fingerprint(HERE / "height.py"), "Run on the one registered physical height-four history")
    trace = raw["offer_trace"]
    require(len(trace) == raw["raw_offers"] and len(trace) <= OFFER_CAP and digest(trace) == raw["offer_trace_sha256"],
            "Damaged offer trace")
    require(raw["ambient_names"] == 243 and raw["unused_coarse_positions"] == [18], "Incorrect ambient name receipt")
    committed = [row for unit in raw["unit_history"] for trial in unit["attempts"] if trial["committed"]
                 for row, ok, _ in trace[trial["first_raw_index_exclusive"]:trial["last_raw_index_inclusive"]] if ok]
    require(committed == raw["snapshots"][-1]["physical_roster"], "The terminal screen must omit every discarded local attempt")
    snapshot, = [row for row in raw["snapshots"] if target in row["targets"]]
    retained = snapshot["physical_roster"]
    require(retained == committed[:len(retained)] and not {54, 55, 56}.intersection(v for row in retained for v in row)
            and snapshot["terminal_whole_stage_gate"]["faithful"], "Invalid retained screen prefix")
    return snapshot


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("archived4", "archived80", "native4"))
    parser.add_argument("--source", type=Path)
    parser.add_argument("--target", default="terminal")
    parser.add_argument("--calibration-ranks", type=int, default=EARLY_RANKS)
    parser.add_argument("--release")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "native4":
        require(args.release and args.source, "A sealed release and immutable native growth receipt are required")
        release = authorize(args.release, (Path(__file__), HERE / "height.py"))
        raw = read_file(args.source)
        key = "terminal" if args.target == "terminal" else int(args.target)
        snapshot = checked_snapshot(raw, key, release)
        # A terminal coinciding with a reached earlier checkpoint is screened once at its stronger budget.
        target = "terminal" if "terminal" in snapshot["targets"] else str(snapshot["targets"][0])
        result = score(snapshot, FINAL_RANKS if target == "terminal" else EARLY_RANKS,
                       label=f"native4-{target}", target_scope=target) | {"release": release, "growth": fingerprint(args.source),
                                                                      "complete_native_lower": raw["completed_native_layer"]}
    else:
        require(args.mode != "archived4" or args.source, "An archived height-four calibration receipt is required")
        snapshot = old_snapshot(args.mode, args.source)
        result = score(snapshot, args.calibration_ranks, label=args.mode, target_scope=args.target) | {"closed_calibration": True}
    print(json.dumps({"path": str(args.output), "sha256": write(args.output, result),
                      "elapsed_seconds": result["elapsed_seconds"], "CPU_seconds": result["CPU_seconds"]}), flush=True)


if __name__ == "__main__":
    main()
