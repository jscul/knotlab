"""Find checkable signed lower witnesses in priced grouped prefixes."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import resource
from time import perf_counter

from across_settings import progression, unordered
from grouped_roles import (FAMILIES, KINDS, ORDER, Cohorts, Matching, ParentFeasibility, certificate,
                           disjoint_counts, first_for, groups_of)
from screen_supply import (HERE, FirstJoin, Section, digest, first_source_rows, holds_pair, indices, lower_roster,
                           pair_donors, parents_on, require, source_snapshot, variants_on, write_output)
from screen_projection import OriginalProjection
from screen_validate import check_positive


@dataclass(frozen=True)
class Limits:
    proper_settings: int
    broad_settings: int
    broad_probes: int
    original_panels: int
    proper_rows: int = 8


PRODUCTION = Limits(350_000, 1_000_000, 6_000_000, 192)
PILOT = Limits(5_000, 8_000, 30_000, 16)
CELLS = {(0, 39), (0, 51), (2, "thinned"), (0, "thinned")}


def progress(data):
    print(json.dumps(data), flush=True)


def proper_pairs(matching, old_rows, names):
    own_bad = sum(1 << i for i, panel in enumerate(names) if any(panel & row == row for row in old_rows))
    for i, group in enumerate(matching.groups):
        if (own_bad >> i) & 1:
            continue
        blocked = own_bad
        for row in old_rows:
            if row & names[i]:
                missing = tuple(indices(row & ~names[i]))
                containing = matching.named[missing[0]]
                for name in missing[1:]:
                    containing &= matching.named[name]
                blocked |= containing
        for name in group.public:
            sign = (group.one >> name) & 1
            allowed = matching.shared[name, sign] & ~matching.overlap_mask(group, name) & ~blocked
            for offset in indices(allowed >> (i+1)):
                yield i, i+1+offset, (name, sign)


def round_robin_pairs(matching, root_id, probes):
    bins = []
    for shared, members in sorted(matching.shared.items()):
        group_ids = tuple(indices(members))
        span = comb(len(group_ids), 2)
        if span:
            order = progression(span, (root_id, "broad-public-round-robin-v1", shared), probes)
            bins.append((shared, group_ids, order))
    while bins:
        active = []
        for shared, group_ids, order in bins:
            ordinal = next(order, None)
            if ordinal is None:
                continue
            i, j = unordered(ordinal)
            require(0 <= i < j < len(group_ids), "The broad traversal lost its pair rank")
            yield group_ids[i], group_ids[j], shared
            active.append((shared, group_ids, order))
        bins = active


def published_once(output, scope, kind, source, row):
    stem = output.name.removesuffix(".json.gz")
    path = output.with_name(f"{stem}-first-{scope}-{kind}.json.gz")
    record = source | {"classification": scope, "passing_candidates": [row]}
    checksum = write_output(path, record)
    progress({"stage": "certified_signed_supply", "case_id": row["case_id"], "family": kind, "classification": scope,
              "receipt": str(path), "sha256": checksum})


def priority_panel(cohorts, panels, panel, base, limit):
    found = next((law for law, mask in zip(base, cohorts.row_names, strict=True) if panel & mask == mask), None)
    if found is not None:
        return {"status": "incomplete_original_panel", "written_knot_inside": found,
                "forbidden_original_pins": tuple((v, 0) for v in found)}
    axes = tuple(indices(panel))
    if axes in panels.results or len(panels.results) < limit:
        return panels.check(axes)
    return {"status": "unopened_full_projection", "axes": axes}


def one_context_per_mask(group, allowed, family, parents, variants):
    if family == "C":
        return [((), allowed)] if allowed else []
    by_need = defaultdict(int)
    for lo in indices(allowed):
        variant = variants[group.ids[lo]]
        need = ((variant.replaced, 1-dict(parents[variant.parent].pins)[variant.replaced]),)
        by_need[need] |= 1 << lo
    return sorted(by_need.items())


def first_usable_context(kind, left, right, own, cross, zero, one, parents, variants, cohorts):
    matches = []
    for order in sorted({kind, kind[::-1]}):
        l_type, r_type = (FAMILIES.index(x) for x in order)
        l_groups = one_context_per_mask(left, own[l_type], order[0], parents, variants)
        r_groups = one_context_per_mask(right, cross[r_type], order[1], parents, variants)
        for l_need, l_mask in l_groups:
            for r_need, r_mask in r_groups:
                z, o = zero, one
                for name, bit in (*l_need, *r_need):
                    if bit:
                        o |= 1 << name
                    else:
                        z |= 1 << name
                if not cohorts.intact(z, o):
                    continue
                left_ok = tuple(l_mask if t == l_type else 0 for t in range(2))
                right_ok = tuple(r_mask if t == r_type else 0 for t in range(2))
                if disjoint_counts(left, right, left_ok, right_ok)[KINDS.index(kind)]:
                    matches.append(first_for(left, right, left_ok, right_ok, variants, parents, kind))
    return min(matches) if matches else None


def check_physical_context(row, panels):
    holds = tuple((p["replaced_original"], 1-dict(p["old_original_pins"])[p["replaced_original"]])
                  for p in row["parents"] if p["family"] == "A")
    signed = ((*row["signed_original_pins"], *holds),
              tuple((v, 1-b) for v, b in (*row["signed_original_pins"], *holds)))
    models = tuple(panels.witness(pins) for pins in signed)
    require((models[0] is None) == (models[1] is None), "The physical A reversal test lost global complementation")
    return {"both_signed_contexts_live": models[0] is not None, "replaced_original_signs_required": holds,
            "complete_originals_hex": models}


def seek(board, panels, parents, variants, origin, limits, output):
    root_id, n, base = (origin[key] for key in ("roster_id", "n", "base"))
    cohorts = Cohorts(board)
    grouped = groups_of(parents, variants)
    matching = Matching(grouped)
    names = tuple(g.zero | g.one for g in grouped)
    counts = {"proper": Counter(), "broad": Counter()}
    proper_keys = set()
    raw_first = {}
    proper_first = {}
    proper_rows = []
    certified = set()
    overall_visit = 0

    def inspect_setting(phase, i, j, shared):
        nonlocal overall_visit
        local = counts[phase]
        local["settings_opened"] += 1
        overall_visit += 1
        left, right = grouped[i], grouped[j]
        raw = disjoint_counts(left, right)
        if not any(raw):
            return
        local["settings_with_eight_distinct"] += 1
        local["eight_distinct_physical_members"] += sum(raw)
        z, o = left.zero | right.zero, left.one | right.one
        if not cohorts.intact(z, o):
            return
        local["intact_settings_with_eight_distinct"] += 1
        local["intact_physical_members"] += sum(raw)
        own, cross = left.viable(z, o, cohorts), right.viable(z, o, cohorts)
        passes = disjoint_counts(left, right, own, cross)
        if not any(passes):
            return
        local["signed_passing_settings"] += 1
        for kind, multiplicity in zip(KINDS, passes, strict=True):
            local[kind + "_signed_passing_physical_members"] += multiplicity
        panel = priority_panel(cohorts, panels, names[i] | names[j], base, limits.original_panels)
        proper = panel["status"] == "complete_original_panel"
        local[panel["status"]] += 1
        for kind in ORDER:
            if not passes[KINDS.index(kind)]:
                continue
            if not proper and kind in raw_first:
                continue
            physical = (first_usable_context(kind, left, right, own, cross, z, o, parents, variants, cohorts)
                        if proper and len(proper_rows) < limits.proper_rows else None)
            if proper and len(proper_rows) < limits.proper_rows and physical is None:
                local[kind + "_proper_settings_blocked_by_A_reversal"] += 1
            if physical is None and kind in raw_first:
                continue
            a, b = physical or first_for(left, right, own, cross, variants, parents, kind)
            if (a, b) in certified:
                continue
            row = certificate(overall_visit, kind, shared, a, b, z, o, variants, parents, cohorts, root_id, n)
            row["case_id"] += "-" + kind
            row["supplemental_setting_order_index"] = overall_visit
            row["setting_pair_ids"] = (i, j)
            row["score_phase"] = phase
            row["proper_original_projection_separate_diagnostic"] = panel | {"axes": tuple(indices(names[i] | names[j]))}
            row["typed_physical_members_in_setting_family"] = passes[KINDS.index(kind)]
            row["physical_A_context"] = check_physical_context(row, panels)
            require(physical is None or row["physical_A_context"]["both_signed_contexts_live"], "The independent A context check disagrees")
            check_positive(origin, row)
            certified.add((a, b))
            if physical is not None:
                proper_rows.append(row)
                if kind not in proper_first:
                    proper_first[kind] = row
                    published_once(output, "proper", kind, origin, row)
            if kind not in raw_first:
                raw_first[kind] = row
                published_once(output, "signed", kind, origin, row)

    stop = {}
    for i, j, shared in proper_pairs(matching, cohorts.row_names, names):
        if counts["proper"]["settings_opened"] >= limits.proper_settings or len(proper_rows) >= limits.proper_rows:
            stop["proper"] = "eight_proper_witnesses" if len(proper_rows) >= limits.proper_rows else "setting_cap"
            break
        proper_keys.add((i, j))
        inspect_setting("proper", i, j, shared)
    else:
        stop["proper"] = "exhausted_prefiltered_group_menu"
    progress({"stage": "proper_prefilter_finished", "roster_id": root_id, "stop": stop["proper"],
              "counts": dict(counts["proper"]), "original_panels_opened": len(panels.results)})

    for i, j, shared in round_robin_pairs(matching, root_id, limits.broad_probes):
        broad = counts["broad"]
        if len(raw_first) == len(ORDER) or broad["settings_opened"] >= limits.broad_settings or broad["pair_probes"] >= limits.broad_probes:
            stop["broad"] = ("first_witness_in_each_family" if len(raw_first) == len(ORDER) else
                             "setting_cap" if broad["settings_opened"] >= limits.broad_settings else "probe_cap")
            break
        broad["pair_probes"] += 1
        if grouped[i].names & grouped[j].names != {shared[0]}:
            broad["measured_overlap_refused"] += 1
        elif (i, j) in proper_keys:
            broad["already_checked_in_proper_prefix"] += 1
        else:
            inspect_setting("broad", i, j, shared)
        if broad["pair_probes"] % 1_000_000 == 0:
            progress({"stage": "broad_checkpoint", "roster_id": root_id, "counts": dict(broad), "families": sorted(raw_first)})
    else:
        stop["broad"] = "exhausted_broad_group_menu"
    saved = proper_rows + [row for row in raw_first.values() if row not in proper_rows]
    return {"distinct_grouped_settings": len(grouped), "outcomes": {kind: dict(data) for kind, data in counts.items()},
            "stopped_by": stop, "proper_original_tables_evaluated": len(panels.results), "proper_paid_priority_cases": [row["case_id"] for row in proper_rows],
            "families_with_signed_witness": sorted(raw_first), "passing_candidates": saved,
            "distinct_intact_queries": cohorts.intact.cache_info().misses,
            "distinct_omission_queries": cohorts.release.cache_info().misses, "independent_original_queries": panels.queries}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--activation", required=True)
    parser.add_argument("--plan-sha256", required=True)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(args.output.name.startswith("screen-seek-") and args.output.name.endswith(".json.gz"), "Use a scoped compressed receipt path")
    plan = HERE / "screen_seek_plan.md"
    require(sha256(plan.read_bytes()).hexdigest() == args.plan_sha256, "The supplemental order or limits changed")
    base, n, root_id, binding = source_snapshot(args.input, args.activation, args.target)
    require((args.pilot and n == 30) or (not args.pilot and (binding["stream"], binding["target"]) in CELLS), "The roster is outside this supplemental frame")
    limits = PILOT if args.pilot else PRODUCTION
    base = lower_roster(base)
    donors = pair_donors(base)
    dependencies = ["screen_seek.py", "screen_projection.py", "screen_supply.py", "screen_catalogue.py", "grouped_roles.py",
                    "across_settings.py", "screen_validate.py"]
    source = {"schema_version": 1, "roster_id": root_id+"-seek", "n": n, "base": base, "base_sha256": digest(base), "source_receipt": binding,
              "supplement_plan_sha256": args.plan_sha256, "public_pairs_opened": len(donors), "limits": vars(limits), "pilot": args.pilot,
              "implementation_sha256": {p: sha256((HERE / p).read_bytes()).hexdigest() for p in dependencies}}
    start = perf_counter()
    with Section(base) as board, OriginalProjection(base) as projection:
        first, first_counts = first_source_rows(board, donors, tuple(donors), FirstJoin, holds_pair)
        after_first = perf_counter()
        progress({"stage": "first_sources", "roster_id": root_id, "seconds": after_first-start, "counts": first_counts})
        parents, parent_counts = parents_on(ParentFeasibility(board), first)
        variants = variants_on(parents)
        after_parents = perf_counter()
        progress({"stage": "parents", "roster_id": root_id, "seconds": after_parents-start, "parent_counts": parent_counts,
                  "variants": len(variants)})
        result = seek(board, projection, parents, variants, source, limits, args.output)
    elapsed = perf_counter() - start
    report = source | result | {"first_source_counts": first_counts, "parent_counts": parent_counts,
                                "new_growth_draws": 0, "native_upper_candidates_opened": 0,
                                "timing_seconds": {"first_sources": after_first-start, "parents": after_parents-after_first,
                                                   "settings": elapsed-(after_parents-start), "total": elapsed},
                                "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    checksum = write_output(args.output, report)
    progress({"stage": "supplement_finished", "roster_id": root_id, "sha256": checksum,
              "outcomes": report["outcomes"], "stopped_by": report["stopped_by"],
              "proper_paid_priority_cases": report["proper_paid_priority_cases"], "seconds": elapsed})


if __name__ == "__main__":
    main()
