"""Exact necessary supply for the registered transported A/C parent templates."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from gzip import compress, decompress
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import resource
from subprocess import check_output
import sys
from time import perf_counter

from screen_catalogue import first_source_rows, public_window
from screen_counts import structural_counts


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CLOSED = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001/supply"
sys.path.insert(0, str(CLOSED))
try:
    from j_census import FirstJoin, first_joins, holds_pair
    from screen import Section, first_actual_cut_return, flags
    from supply import digest, load_j, lower_for, lower_roster, pair_donors, raw_supply, require
finally:
    sys.path.remove(str(CLOSED))

OLD_CLOSURE = "834e51eb69ec3c96bea42ee34cb6089e02f5aa15"
TWO_COPIES = "research/DEEPER-GROWN-JOINS-20261206-001/recursive/two_copies.json"
OLD_RANK = "research/DEEPER-GROWN-JOINS-20261206-001/supply/rank.json"
HEIGHT3 = "research/PAIR-GROW-20261203-001/out/h3_h2_P6_r0_pair_s_k0_R20_11_r0_pair_s_k0_R20_30.json"
HEIGHT3_REVISION = "26e0921b88"
HEIGHT3_SHA256 = "eaefb9f80b1b4e1cc2a0b5e353a033fcbec82c5366d3db1fcfff1fcf66108535"
CANDIDATE_TYPES = ("AA", "AC", "CC")
PROTOCOL = "research/GROWN-LOWER-SUPPLY-20261206-001B/preregistration.md"


@dataclass(frozen=True, slots=True)
class Parent:
    leaves: tuple
    pins: tuple
    public: frozenset
    cuts: tuple
    footprint: frozenset


@dataclass(frozen=True, slots=True)
class Variant:
    family: str
    parent: int
    replaced: int | None
    pins: tuple
    names: frozenset
    held_output: int


def source_index(sources):
    groups = defaultdict(set)
    for i, source in enumerate(sources):
        for token in source.signs:
            groups[token].add(i)
    return groups


def parents_on(board, sources):
    """Build every older four-cause parent, preserving its two actual first-join roles."""
    donors = pair_donors(board.base)
    groups = source_index(sources)
    parents, counts = [], Counter()
    original_state = lru_cache(maxsize=32768)(board.witness)
    intern_names = lru_cache(maxsize=65536)(frozenset)
    for i, left in enumerate(sources):
        partners = set.union(*(groups[p] for p in left.signs))
        for j in sorted(k for k in partners if k > i):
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
            checks = tuple(flags((*common, (h, 0), (feeds[i ^ 1][1], 1))) for i, (_, h) in enumerate(feeds))
            have = 0
            for cut_l, cut_r in product(left.cuts, right.cuts):
                cuts = (*cut_l, *cut_r)
                if len(set(cuts)) < 4 or any(not holds_pair(donors, pair, cut) for pair, cut in product(feeds, cuts)):
                    continue
                if not all(original_state(check, cut) is not None for check, cut in zip(checks, cuts, strict=True)):
                    continue
                full_names = intern_names(tuple(sorted(set(dict(common)) | hidden | {v for cut in cuts for v in board.base[cut]})))
                parents.append(Parent((left, right), common, public, cuts, full_names))
                have += 1
            counts["four_cause_parent_rows"] += have
            counts["old_parent_roles_without_distinct_crossed_returns"] += not have
    return tuple(parents), dict(counts)


def variants_on(parents):
    result = []

    @lru_cache(maxsize=32768)
    def dimensions(pins, measured):
        digit = dict(pins)
        require(all(digit[m] == 1 for m in measured), "C requires both earlier outputs at one")
        rows = [("C", None, pins, frozenset(digit), 0)]
        for dropped in measured:
            retained = tuple((n, b) for n, b in pins if n != dropped)
            rows.append(("A", dropped, retained, frozenset(digit.keys() - {dropped}), 1 - digit[dropped]))
        return rows

    for i, p in enumerate(parents):
        measured = tuple(sorted({m for source in p.leaves for m, _ in source.feeds}))
        for family, dropped, pins, names, held in dimensions(p.pins, measured):
            result.append(Variant(family, i, dropped, pins, names, held))
    return tuple(result)


def indices(bits):
    if bits.bit_length() > 4096:
        for offset, byte in enumerate(bits.to_bytes((bits.bit_length()+7)//8, "little")):
            for i in indices(byte):
                yield 8*offset + i
        return
    while bits:
        one = bits & -bits
        yield one.bit_length() - 1
        bits ^= one


def joined_masks(parents, variants):
    nbytes = (len(variants)+7)//8
    public_groups, by_name, by_cut, by_family = (defaultdict(lambda: bytearray(nbytes)) for _ in range(4))
    for index, v in enumerate(variants):
        byte, pos = divmod(index, 8)
        bit = 1 << pos
        row = parents[v.parent]
        by_family[v.family][byte] |= bit
        for name, digit in v.pins:
            by_name[name][byte] |= bit
            if name in row.public:
                public_groups[name, digit][byte] |= bit
        for cut in row.cuts:
            by_cut[cut][byte] |= bit
    return tuple(defaultdict(int, {key: int.from_bytes(bits, "little") for key, bits in mapping.items()})
                 for mapping in (public_groups, by_name, by_cut, by_family))


def union_masks(mask, names):
    result = 0
    for name in names:
        result |= mask[name]
    return result


def raw_blocks(parents, variants, masks, counts=None, *, ordered_kind=None, opposite=False):
    """Count all grouped pairs by bitmaps and yield only the disjoint eight-cut blocks."""
    groups, names, cuts, families = masks
    prefix = "opposite_relative_" if opposite else ""
    require(all(v.held_output == 0 for v in variants), "The normalized physical output sign of a parent changed")

    mask_cache = max(1, min(8192, 16*1024**2 // max(1, (len(variants)+7)//8)))

    @lru_cache(maxsize=mask_cache)
    def forbidden_cuts(own_cuts):
        return union_masks(cuts, own_cuts)

    @lru_cache(maxsize=mask_cache)
    def forbidden_names(measured):
        return union_masks(names, measured)

    for (common, value), group in sorted(groups.items()):
        if not opposite and counts is not None:
            n_a, n_c = ((group & families[k]).bit_count() for k in ("A", "C"))
            for kind, size in zip(CANDIDATE_TYPES, (comb(n_a, 2), n_a*n_c, comb(n_c, 2)), strict=True):
                counts[kind + "_public_group_comparisons"] += size
            counts["public_group_comparisons"] += comb(n_a + n_c, 2)
        remaining = group
        for i in indices(group):
            remaining ^= 1 << i
            v = variants[i]
            options = remaining
            if opposite:
                options = groups.get((common, 1-value), 0) >> (i+1) << (i+1)
                counts[prefix + "public_group_comparisons"] += options.bit_count()
            elif ordered_kind is not None:
                if v.family not in ordered_kind:
                    continue
                other = ordered_kind[1] if v.family == ordered_kind[0] else ordered_kind[0]
                options &= families[other]
            extra_overlap = forbidden_names(v.names - {common})
            measured_ok = options & ~extra_overlap
            eight = measured_ok & ~forbidden_cuts(parents[v.parent].cuts)
            if counts is not None:
                counts[prefix + "sole_shared_measured_public"] += measured_ok.bit_count()
                counts[prefix + "raw_eight_distinct"] += eight.bit_count()
            if eight:
                if counts is not None:
                    for other in ("A", "C"):
                        kind = "".join(sorted((v.family, other)))
                        counts[prefix + kind + "_raw_eight_distinct"] += (eight & families[other]).bit_count()
                if not opposite:
                    yield (common, value), i, eight
    if counts is not None:
        counts[prefix + "wrong_measured_overlap"] = counts[prefix + "public_group_comparisons"] - counts[prefix + "sole_shared_measured_public"]
        if opposite:
            counts["opposite_relative_direct_closing_polarity_mismatch"] = counts[prefix + "sole_shared_measured_public"]
        else:
            counts["reused_lower_cause"] = counts["sole_shared_measured_public"] - counts["raw_eight_distinct"]


def signed_states(witness, n):
    return [witness, hex(int(witness, 16) ^ ((1 << n) - 1))]


def describe_parent(v, p):
    leaves = []
    for i, first in enumerate(p.leaves):
        row = {"public": first.public, "word": "".join(str(b) for _, b in first.signs), "feeds": []}
        for j, (m, h) in enumerate(first.feeds):
            row["feeds"].append({"measured": m, "hidden": h, "lower_index": p.cuts[2*i+j]})
        leaves.append(row)
    return {"parent_id": f"{v.family}-{v.parent}-{v.replaced}", "family": v.family, "replaced_original": v.replaced,
            "original_pins": v.pins, "old_original_pins": p.pins, "output_value_at_canonical_signed_pins": v.held_output,
            "first_joins": leaves, "earlier_original_footprint": sorted(p.footprint)}


def cut_pins(v, parent, slot, fixed):
    role = parent.leaves[slot // 2]
    own, cross = role.feeds[slot % 2][1], role.feeds[1 - slot % 2][1]
    # A moves the old measured sign to the later grown letter. Keep that original free.
    return fixed if v.family == "A" else flags((*fixed, (own, 0), (cross, 1)))


def signed_pairs(board, root_id, parents, variants, n, *, signed_limit=None, save_limit=None, passing_limit=None, watch=(),
                 report_first=None, grouped_structural=False, stage_log=None):
    counts, passing, misses, watched = Counter(), [], [], []
    prefix_hash = sha256()
    candidates_seen = 0
    signed_started = perf_counter()
    original_state = lru_cache(maxsize=32768)(board.witness)

    @lru_cache(maxsize=131072)
    def original_release(fixed, cut):
        return first_actual_cut_return(board, fixed, cut, (0, 1))
    if signed_limit is not None:
        require(signed_limit >= 0, "The signed replay prefix must be nonnegative")
    if save_limit is not None:
        require(save_limit >= 0, "The storage cap must be nonnegative")
    masks = joined_masks(parents, variants)
    blocks = (block for kind in ("CC", "AC", "AA") for block in raw_blocks(parents, variants, masks, ordered_kind=kind))
    for shared, i, remaining in blocks:
        if (signed_limit is not None and candidates_seen >= signed_limit) or (passing_limit is not None and counts["signed_cuts_pass"] >= passing_limit):
            break
        left = variants[i]
        first = parents[left.parent]
        for j in indices(remaining):
            if (signed_limit is not None and candidates_seen >= signed_limit) or (passing_limit is not None and counts["signed_cuts_pass"] >= passing_limit):
                break
            right = variants[j]
            second = parents[right.parent]
            candidates_seen += 1
            counts["signed_candidates_checked"] += 1
            fixed = flags((*left.pins, *right.pins))
            intact = original_state(fixed)
            if intact is None:
                counts["signed_intact_refused"] += 1
                continue
            counts["signed_intact"] += 1
            jobs = ((left, first), (right, second))
            cuts = first.cuts + second.cuts
            witnesses = [original_release(cut_pins(v, parent, slot, fixed), parent.cuts[slot])
                         for v, parent in jobs for slot in range(4)]
            failed = [cut for cut, state in zip(cuts, witnesses, strict=True) if state is None]
            if failed:
                counts["signed_cuts_refused"] += 1
                if len(misses) < 8:
                    misses.append({"rank": candidates_seen, "lower_indices": cuts, "failed_cuts": failed,
                                   "shared_public": shared, "parents": [describe_parent(v, p) for v, p in jobs],
                                   "complete_originals_hex": signed_states(intact, n)})
                continue
            counts["signed_cuts_pass"] += 1
            family = "".join(sorted((left.family, right.family)))
            counts[family + "_signed_cuts_pass"] += 1
            cut_set = frozenset(cuts)
            desired = any(cut_set == w["cuts"] and tuple(shared) == w["shared"] and family == w["family"]
                          and fixed == w["original_pins"] for w in watch)
            case_id = f"{root_id}-eight-{candidates_seen:08d}"
            prefix_hash.update((case_id + "\n").encode())
            if desired or save_limit is None or len(passing) < save_limit:
                word = "".join(str(b) for _, b in fixed)
                candidate = {"rank": candidates_seen, "case_id": case_id, "family": family, "shared_public": shared,
                             "signed_original_pins": fixed, "relative_sign": 1, "complete_originals_hex": signed_states(intact, n),
                             "signed_original_words": [word, word.translate(str.maketrans("01", "10"))],
                             "signed_output_values": [[0, 0], [1, 1]],
                             "cut_originals_hex": [{"lower_index": cut, "states_hex": signed_states(u, n)}
                                                   for cut, u in zip(cuts, witnesses, strict=True)],
                             "parents": [describe_parent(v, p) for v, p in jobs],
                             "original_footprints_intersection": sorted(first.footprint & second.footprint),
                             "earlier_hidden_names_intersection": sorted({h for leaf in first.leaves for _, h in leaf.feeds}
                                                                        & {h for leaf in second.leaves for _, h in leaf.feeds})}
                if desired:
                    watched.append(candidate)
                if save_limit is None or len(passing) < save_limit:
                    passing.append(candidate)
                if report_first is not None and counts["signed_cuts_pass"] == 1:
                    report_first(candidate)
    if stage_log:
        stage_log({"roster_id": root_id, "stage": "signed_window_finished", "seconds": perf_counter()-signed_started,
                   "counts": dict(counts)})
    # Structural denominators do not depend on where native-candidate handoff stops.
    if grouped_structural:
        blocks.close()
        del masks
        structural_counts(parents, variants, counts)
    else:
        for opposite in (False, True):
            for _ in raw_blocks(parents, variants, masks, counts, opposite=opposite):
                pass
    counts["signed_unopened"] = counts["raw_eight_distinct"] - counts["signed_candidates_checked"]
    counts["signed_passes_saved"] = len(passing)
    counts["distinct_intact_cofactor_queries"] = original_state.cache_info().misses
    counts["distinct_omission_cofactor_queries"] = original_release.cache_info().misses
    require(counts["signed_candidates_checked"] == counts["signed_intact_refused"] + counts["signed_intact"]
            and counts["signed_intact"] == counts["signed_cuts_refused"] + counts["signed_cuts_pass"]
            and 0 <= counts["signed_unopened"], "The original supply counts do not partition the registered menu")
    return dict(counts), passing, misses, watched, prefix_hash.hexdigest()


def parents_digest(parents):
    """Hash the legacy compact JSON parent array without materializing that array."""
    digest_ = sha256(b"[")
    for index, p in enumerate(parents):
        if index:
            digest_.update(b",")
        row = (p.pins, p.cuts, tuple(s.feeds for s in p.leaves))
        digest_.update(json.dumps(row, separators=(",", ":")).encode())
    digest_.update(b"]")
    return digest_.hexdigest()


def screen_base(base, *, root_id, n, source_receipt=None, signed_limit=None, save_limit=None, passing_limit=None,
                public_prefix=None, full_public=False, watch=(), stage_log=None, first_pass=None, grouped_structural=False):
    """Evaluate one declared lower, with no upper offers or generation."""
    base = lower_roster(base)
    require(n > 0 and {v for knot in base for v in knot} == set(range(n)), "Provide the complete contiguous original roster")
    started = perf_counter()
    donors = pair_donors(base)
    window = public_window(tuple(donors), n, prefix=public_prefix, full_public=full_public)
    with Section(base) as board:
        first, sources_stats = first_source_rows(board, donors, window["pairs"], FirstJoin, holds_pair)
        first_end = perf_counter()
        if stage_log:
            stage_log({"roster_id": root_id, "stage": "first_sources_finished", "counts": sources_stats, "seconds": first_end-started})
        parents, parent_stats = parents_on(board, first)
        variants = variants_on(parents)
        parents_end = perf_counter()
        if stage_log:
            stage_log({"roster_id": root_id, "stage": "parents_finished", "parent_counts": parent_stats,
                       "variants": len(variants), "seconds": parents_end-first_end})
        counts, passing, misses, watched, match_digest = signed_pairs(
            board, root_id, parents, variants, n, signed_limit=signed_limit, save_limit=save_limit, passing_limit=passing_limit,
            watch=watch, report_first=first_pass, grouped_structural=grouped_structural, stage_log=stage_log)
    elapsed = perf_counter() - started
    return {"schema_version": 1, "roster_id": root_id, "n": n, "base": base, "base_sha256": digest(base), "source_receipt": source_receipt,
            "raw_inventory": raw_supply(base), "public_pair_frame": window, "first_join_counts": sources_stats, "parent_counts": parent_stats,
            "candidate_variants": dict(Counter(v.family for v in variants)),
            "parents_sha256": parents_digest(parents),
            "structural_count_method": "local signature multiplicities" if grouped_structural else "individual role bitmaps",
            "counts": counts, "passing_candidates": passing, "signed_near_misses": misses, "reference_calibration_candidates": watched,
            "ordered_passing_case_ids_sha256": match_digest, "signed_limit": signed_limit, "saved_passing_limit": save_limit,
            "stopping_pass_limit": passing_limit,
            "fully_classified_signed_menu": counts["signed_unopened"] == 0 and window["unopened_within_declared"] == 0,
            "timing_seconds": {"first_joins": first_end-started, "four_cause_parents": parents_end-first_end,
                               "one_overlap_and_signed_cuts": perf_counter()-parents_end, "total": elapsed},
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "raw_growth_draws": 0, "native_upper_candidates_opened": 0}


def old_json(path):
    raw = check_output(["git", "show", f"{OLD_CLOSURE}:{path}"], cwd=ROOT)
    return json.loads(raw), sha256(raw).hexdigest()


def benchmark(which, *, signed_limit=None, save_limit=None):
    j, j_sha = load_j()
    if which == "J":
        return screen_base(j, root_id=which, n=27, source_receipt={"j_base_sha256": j_sha}, signed_limit=signed_limit, save_limit=save_limit)
    if which == "alternate":
        rank, rank_sha = old_json(OLD_RANK)
        row = rank["first_eligible_by_published_order_on_H_ties"]
        return screen_base(lower_for(row), root_id="stratified-11", n=27, source_receipt={"old_rank_sha256": rank_sha},
                           signed_limit=signed_limit, save_limit=save_limit)
    two, receipt_sha = old_json(TWO_COPIES)
    shared = 11
    transport = dict(zip((x for x in range(27) if x != shared), range(27, 53), strict=True)) | {shared: shared}
    base = j + tuple(tuple(sorted(transport[v] for v in row)) for row in j)
    parent_word = two["expected_signed_holes"][0]
    pins = tuple(sorted((v, int(b)) for v, b in zip(two["axes"], parent_word, strict=True) if v < 53))
    witness = {"cuts": frozenset(two["cuts"]), "shared": (shared, dict(pins)[shared]), "family": "CC", "original_pins": pins}
    receipt = screen_base(base, root_id="paired-copy-calibration", n=53, source_receipt={"two_copies_sha256": receipt_sha},
                          signed_limit=signed_limit, save_limit=save_limit, watch=(witness,))
    require(not receipt["fully_classified_signed_menu"] or receipt["reference_calibration_candidates"],
            "The completed screen missed the registered paid paired-copy positive")
    return receipt


def height_three_probe():
    raw = check_output(["git", "show", f"{HEIGHT3_REVISION}:{HEIGHT3}"], cwd=ROOT)
    require(sha256(raw).hexdigest() == HEIGHT3_SHA256, "The frozen height-three calibration changed")
    row = json.loads(raw)["rows"][0]
    require(row["run"] == 0 and row["finished"], "The timing fixture needs the finished thinned roster")
    native = row["thinned list"]
    labels = sorted({v for k in native for v in k})
    remap = {v: i for i, v in enumerate(labels)}
    base = lower_roster(tuple(tuple(sorted(remap[v] for v in k)) for k in native))
    public_pairs = tuple(pair_donors(base))
    count = 12
    started = perf_counter()
    with Section(base) as check:
        _, roles = first_joins(check, cap=count)
    elapsed = perf_counter() - started
    return {"id": "archived-height3-local-timing", "n": len(labels), "base_sha256": digest(base), "source_sha256": HEIGHT3_SHA256,
            "nominal_height_names": 81, "lower_knots": len(base), "held_pairs": len(public_pairs),
            "opened_public_pairs": public_pairs[:count], "local_role_counts": roles,
            "timing_seconds": elapsed, "linear_local_role_extrapolation_seconds": elapsed * len(public_pairs) / count,
            "parent_pairs_evaluated": 0, "raw_eight_candidates_evaluated": 0, "new_growth_draws": 0,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def read_input(path):
    raw = path.read_bytes()
    return json.loads(decompress(raw) if path.suffix == ".gz" else raw), sha256(raw).hexdigest()


def source_snapshot(path, activation, target):
    source, sha = read_input(path)
    registered = check_output(["git", "rev-parse", activation], cwd=ROOT).decode().strip()
    recorded = check_output(["git", "rev-parse", source["release"]], cwd=ROOT).decode().strip()
    require(registered == recorded, "The native growth receipt names a different activation revision")
    plan_blob = check_output(["git", "show", f"{registered}:{(HERE / 'series.json').relative_to(ROOT)}"], cwd=ROOT)
    plan = json.loads(plan_blob)
    assignment = next(row for row in plan["streams"] if row["stream"] == source["stream"])
    require(source["seed"] == assignment["seed"] and source["registered_settings"] == ["height 3", "pair", "s", "k0", 20],
            "The growth receipt changed its assigned native stream")
    frozen = check_output(["git", "show", f"{registered}:{PROTOCOL}"], cwd=ROOT)
    key = "thinned" if target == "thinned" else int(target)
    row = next(s for s in source["snapshots"] if key in s["target_sizes"])
    n, base = row["original_n"], row["roster"]
    names = row["physical_name_for_original_index"]
    physical = [[names[v] for v in law] for law in base]
    require(names == sorted(set(names)) and len(names) == n and digest(base) == row["roster_sha256"]
            and digest(physical) == row["physical_roster_sha256"], "The native compacting map or roster hash changed")
    if key != "thinned":
        require(row["state"] == "retained chronological prefix" and key in assignment["thresholds"]
                and physical == source["all_retained_raw_knots"][:len(base)]
                and len({v for law in physical[:-1] for v in law}) < key <= n, "The checkpoint is not the first retained threshold")
    else:
        require(row["state"] == "completed and thinned" and source["outcome"] == "complete", "No completed thinned lower")
    binding = {"path": str(path), "sha256": sha, "activation": registered, "preregistration_sha256": sha256(frozen).hexdigest(),
               "stream": source["stream"], "seed": source["seed"], "target": key, "state": row["state"], "physical_name_for_original_index": names,
               "physical_roster_sha256": row["physical_roster_sha256"], "birth_count": row["birth_count"]}
    return base, n, f"stream-{source['stream']}-{key}", binding


def write_output(path, data):
    blob = (json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n").encode()
    if path.suffix == ".gz":
        blob = compress(blob, mtime=0)
    with path.open("xb") as file:
        file.write(blob)
    return sha256(blob).hexdigest()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--benchmark", choices=("J", "alternate", "paired-copy", "height3-prefix"))
    inputs.add_argument("--input", type=Path)
    parser.add_argument("--activation")
    parser.add_argument("--target")
    parser.add_argument("--signed-limit", type=int)
    parser.add_argument("--save-limit", type=int)
    parser.add_argument("--passing-limit", type=int)
    parser.add_argument("--public-prefix", type=int)
    parser.add_argument("--full-public-sensitivity", help="Release revision for the separate full thinned-layer frame")
    parser.add_argument("--grouped-structural", action="store_true", help="Count structural aliases with exact weights within each public group")
    parser.add_argument("--progress", action="store_true")
    parser.add_argument("--first-pass-output", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.benchmark == "height3-prefix":
        record = height_three_probe()
        print(json.dumps(record | {"result_sha256": write_output(args.output, record)}), flush=True)
        sys.exit(0)
    if args.benchmark is not None:
        record = benchmark(args.benchmark, signed_limit=args.signed_limit, save_limit=args.save_limit)
    else:
        require(args.activation is not None and args.target is not None, "A fresh roster needs the released revision and target checkpoint")
        base, n, root_id, binding = source_snapshot(args.input, args.activation, args.target)
        if args.full_public_sensitivity:
            require(args.target == "thinned", "The full-pair sensitivity is confined to the completed lower")
            ref = args.full_public_sensitivity
            path = "research/GROWN-LOWER-SUPPLY-20261206-001B/full_finished.md"
            raw = check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT)
            binding["full_public_sensitivity"] = {"revision": ref, "path": path, "sha256": sha256(raw).hexdigest()}
            root_id += "-full-public"
        def stage_log(row):
            print(json.dumps(row), flush=True)

        def first_pass(candidate):
            receipt = {"schema_version": 1, "n": n, "base": base, "base_sha256": digest(base), "roster_id": root_id,
                       "source_receipt": binding, "passing_candidates": [candidate],
                       "classification": "first_exact_signed_supply_witness_before_structural_rollup"}
            checksum = write_output(args.first_pass_output, receipt)
            print(json.dumps({"roster_id": root_id, "case_id": candidate["case_id"], "first_pass_output": str(args.first_pass_output),
                              "sha256": checksum}), flush=True)
        record = screen_base(base, root_id=root_id, n=n, source_receipt=binding, signed_limit=args.signed_limit,
                             save_limit=args.save_limit, passing_limit=args.passing_limit, public_prefix=args.public_prefix,
                             full_public=bool(args.full_public_sensitivity), stage_log=stage_log if args.progress else None,
                             first_pass=first_pass if args.first_pass_output else None, grouped_structural=args.grouped_structural)
    result_sha = write_output(args.output, record)
    print(json.dumps({"id": record["roster_id"], "n": record["n"], "counts": record["counts"], "timing": record["timing_seconds"],
                      "peak_rss_kib": record["peak_rss_kib"], "known_control_matches": len(record["reference_calibration_candidates"]),
                      "result_sha256": result_sha}), flush=True)
