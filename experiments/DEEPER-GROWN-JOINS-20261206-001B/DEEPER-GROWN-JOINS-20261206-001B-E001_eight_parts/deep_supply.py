"""Match eight preassigned original causes before opening any depth-three offers."""

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from itertools import combinations, product
from pathlib import Path
import sys

from deep_menu import FLIP, event, load_parent


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "experiments/COMPOSE-GROWN-JOINS-20261206-001B/COMPOSE-GROWN-JOINS-20261206-001B-E001_composed_join"))
from top_population import Pair, exact_top_table, lower_cut_assignments, paired_sources, proper_gaps, signature_table, sources
from top_physical import candidate_variants, choices, chronology, traced_parts


@dataclass(frozen=True)
class Skeleton:
    first_joins: Pair
    causes: tuple
    public_mask: int
    measured_mask: int
    footprint: int
    cut_mask: int

    @property
    def pins(self):
        return dict(self.first_joins.pins)

    @property
    def feeds(self):
        return self.first_joins.left.feeds + self.first_joins.right.feeds

    def definition(self):
        return asdict(self.first_joins) | {"designated_lower": self.causes, "public_mask": self.public_mask,
                                           "measured_mask": self.measured_mask, "original_footprint": self.footprint}


@dataclass(frozen=True)
class Variant:
    type: str
    skeleton: int
    replaced: int | None
    pins: tuple
    measured_mask: int


def name_mask(names):
    return sum(1 << n for n in set(names))


def available_sources(frame, sealed_rows, *, direct_only=False):
    side_index, stats = sources(frame, sealed_rows, direct_only=direct_only)
    pairs = (*paired_sources(side_index, strict=True), *paired_sources(side_index, strict=False))
    results = []
    builds = Counter()
    for pair in pairs:
        pins = dict(pair.pins)
        if not frame.book().mask(pair.pins):
            builds["no_common_intact_original_within_parent"] += 1
            continue
        public = set(pair.left.public) | set(pair.right.public)
        own_feed_mask = name_mask((*pair.left.operands, *pair.right.operands))
        # One measured private feeder already equals one, so use it as the
        # redundant fixed third in the previous generic cut helper.
        third = pair.left.measured[0]
        surviving = tuple(lower_cut_assignments(frame, pair, third))
        if not surviving:
            builds["no_four_disjoint_crossed_lower_returns"] += 1
            continue
        for cuts, _ in surviving:
            original = name_mask(pins) | own_feed_mask | name_mask(n for i in cuts for n in frame.base[i])
            results.append(Skeleton(pair, cuts, name_mask(public), name_mask(pins), original, name_mask(cuts)))
            builds["cut_assigned_parent_skeletons"] += 1
    return tuple(results), {"first_join_census": stats, "original_side_pairs": len(pairs), "cohorts": builds}


def transport_variants(skeletons, *, include_a=True):
    for i, skeleton in enumerate(skeletons):
        yield Variant("C", i, None, tuple(skeleton.pins.items()), skeleton.measured_mask)
        if include_a:
            for v in sorted({feed.measured for feed in skeleton.feeds}):
                pins = tuple((name, bit) for name, bit in skeleton.pins.items() if name != v)
                yield Variant("A", i, v, pins, skeleton.measured_mask ^ (1 << v))


def potential_return(frame, variant, skeleton, feed_index, pins):
    cut = skeleton.causes[feed_index]
    book = frame.book(cut)
    common = book.mask(tuple(pins.items()))
    if variant.type == "A":
        # Removing the old measured v can change the live sector. The actual
        # lost A word still requires a return violating this named omitted row.
        old = frame.base[cut]
        mono = book.mask(tuple((n, 0) for n in old)) | book.mask(tuple((n, 1) for n in old))
        possible = common & mono
    else:
        own, crossed = skeleton.feeds[feed_index], skeleton.feeds[feed_index ^ 1]
        if own.hidden in pins:
            return None
        possible = common & book.polarity[own.hidden][0] & book.polarity[crossed.hidden][1]
    return book.describe(possible) if possible else None


def exact_eight_screen(frame, skeletons, variants):
    """Only incidence and original states. Absence here cannot be repaired by a top offer."""
    joined = defaultdict(list)
    originals_by_public = defaultdict(int)
    ones = []
    for index, choice in enumerate(variants):
        parent = skeletons[choice.skeleton]
        assignment = tuple(sorted(choice.pins))
        originals_by_public[assignment] |= parent.public_mask
        ones.append(name_mask(n for n, value in assignment if value))
        for name, bit in choice.pins:
            if parent.public_mask & 1 << name:
                joined[name, bit].append(index)
    counts, blocked, possible, overlap_sizes, minimum = Counter(), [], [], Counter(), {}
    cut_sizes, nearest, nearest_live = Counter(), {}, {}
    for (name, value), group in sorted(joined.items()):
        shared = 1 << name
        for i, j in combinations(group, 2):
            first, second = variants[i], variants[j]
            left, right = skeletons[first.skeleton], skeletons[second.skeleton]
            kinds = "".join(sorted((first.type, second.type)))
            counts[kinds + "_public_group_comparisons"] += 1
            common_public = left.public_mask & right.public_mask & ~(ones[i] ^ ones[j])
            overlap = first.measured_mask & second.measured_mask
            # Charge each unordered physical role pair to its numerically first
            # compatible shared public name, even if it appears in several groups.
            if not common_public & (shared - 1):
                width = overlap.bit_count()
                overlap_sizes[kinds, width] += 1
                if kinds not in minimum or width < minimum[kinds]["measured_overlap"]:
                    minimum[kinds] = {"measured_overlap": width, "variants": (i, j),
                                      "common_names": tuple(v for v in range(27) if overlap & (1 << v))}
            if overlap != shared:
                counts["wrong_measured_intersection"] += 1
                continue
            counts["one_measured_public_original"] += 1
            different = (left.cut_mask | right.cut_mask).bit_count()
            cut_sizes[kinds, different] += 1
            example = {"variants": (i, j), "shared_public_name": name, "shared_value_at_low_output": value,
                       "left_lower_indices": left.causes, "right_lower_indices": right.causes,
                       "reused_lower": tuple((d, frame.base[d]) for d in left.causes if d in right.causes),
                       "different_lower_knots": different}
            if kinds not in nearest or different > nearest[kinds]["different_lower_knots"]:
                nearest[kinds] = example
            if kinds not in nearest_live or different > nearest_live[kinds]["different_lower_knots"]:
                joint = tuple(sorted((dict(first.pins) | dict(second.pins)).items()))
                live = frame.book().mask(joint)
                if live:
                    nearest_live[kinds] = example | {"signed_measured_originals": joint, "intact_original_example": frame.book().describe(live)}
            if left.cut_mask & right.cut_mask:
                counts["overlapping_designated_lower_knots"] += 1
                continue
            pins = dict(first.pins) | dict(second.pins)
            intact = frame.book().mask(tuple(pins.items()))
            if not intact:
                counts["no_common_intact_original"] += 1
                continue
            counts["intact_and_eight_distinct_cuts"] += 1
            strict_original_overlap = left.footprint & right.footprint == shared
            lower_returns = [potential_return(frame, v, source, slot, pins) for v, source in ((first, left), (second, right))
                             for slot in range(4)]
            row = {"pair": (i, j), "shared_public_name": name, "shared_value_at_low_output": value,
                   "parent_types": kinds, "original_target": tuple(sorted(pins.items())), "strict_original_overlap_lower_bound": strict_original_overlap,
                   "combined_original_count": intact.bit_count(), "lower_returns": lower_returns,
                   "eight_fixed_causes": left.causes + right.causes}
            if all(lower_returns):
                counts["survives_original_layer"] += 1
                counts[kinds + "_survives_original_layer"] += 1
                if strict_original_overlap:
                    counts["survives_with_one_full_original_name"] += 1
                possible.append(row)
            else:
                counts["a_designated_original_cut_has_no_coupled_return"] += 1
                counts[kinds + "_a_designated_cut_fails"] += 1
                blocked.append(row)
    roles = [(assignment, public, name_mask(n for n, value in assignment if value)) for assignment, public in sorted(originals_by_public.items())]
    same_sign, opposite_sign, min_any = 0, 0, None
    for (left, lp, l1), (right, rp, r1) in combinations(roles, 2):
        common_public = lp & rp
        if not common_public:
            continue
        same_sign += bool(common_public & ~(l1 ^ r1))
        opposite_sign += bool(common_public & (l1 ^ r1))
        if common_public & ~(l1 ^ r1):
            overlap = len({n for n, _ in left} & {n for n, _ in right})
            min_any = overlap if min_any is None else min(min_any, overlap)
    return {"counts": counts, "minimum_by_type": minimum,
            "unique_unordered_labeled_pairs_by_type_and_overlap": {f"{k}-{width}": n for (k, width), n in sorted(overlap_sizes.items())},
            "exact_one_measured_original_pairs_by_distinct_cut_count": {f"{k}-{n}": c for (k, n), c in sorted(cut_sizes.items())},
            "nearest_eight_cut_distinctness": nearest, "nearest_eight_cut_distinctness_with_common_original": nearest_live,
            "unique_original_assignments": len(roles), "unique_unordered_distinct_same_sign_original_assignment_pairs": same_sign,
            "distinct_pairs_with_a_public_value_agreement_after_reversing_one_parent": opposite_sign,
            "min_measured_overlap_of_distinct_same_sign_original_assignments": min_any,
            "direct_lower_obstructions": blocked, "surviving_skeleton_pairs": possible,
            "pairing_units": "one compatible shared measured public name; no reassignment of the eight causes",
            "A_domains": "inherit each B source's signed word minus its declared replaced private original"}


def c_source_table(frame, skeleton, fresh):
    """Exact raw C table for the eligible two-write lift before any gate search."""
    original = frame.book()
    axes = tuple(n for n, _ in skeleton.first_joins.pins)
    feed_names = {n for feed in skeleton.feeds for n in feed.pair}
    before, after = [], []
    for value in (0, 1):
        forced_other = original.mask(tuple((n, value) for n in sorted(feed_names)))
        sign_table = signature_table(original, axes, original.all)
        live = signature_table(original, axes, original.all ^ forced_other)
        before.extend(w + str(value) for w in sign_table)
        after.extend(w + str(value) for w in live)
    lost = tuple(sorted(set(before) - set(after)))
    source_word = "".join(str(b) for _, b in skeleton.first_joins.pins) + "1"
    desired = (source_word, source_word.translate(FLIP))
    return {"axes": axes + (fresh,), "before": tuple(sorted(before)), "after": tuple(sorted(after)),
            "wanted": desired, "lost": lost, "matches": all(w in lost for w in desired),
            "proper_gaps": proper_gaps(axes + (fresh,), after)}


def c_parents(frame, skeleton):
    """Physical spellings for the C type on one already frozen original parent skeleton."""
    pair = skeleton.first_joins
    source_table = c_source_table(frame, skeleton, 33)
    if not source_table["matches"] or source_table["proper_gaps"]:
        return
    serial = ((0, 1), (1, 0))
    for variant, leaf_order, sponsor_side in product(product(choices(pair.left), choices(pair.right)), serial, (0, 1)):
        ordering = tuple((side, i) for side in leaf_order for i in range(4))
        # The old top is only used to read the existing constructor's two parts and is never offered.
        prefix, meta = chronology(pair, variant, variant[0][1], None, ordering, 0)
        prefix = prefix[:8]
        source_rows = traced_parts(pair, prefix, meta)
        source = source_rows[sponsor_side]
        helper = meta["symbolic_to_real"][27 + 3 * sponsor_side]
        output = source["output"]
        other = source_rows[1 - sponsor_side]["output"]
        incoming = event(prefix, (helper, output), 33, True, "source_introduce_output")
        close = event(prefix + (incoming,), (output, 33), other, False, "source_hold_output")
        causes = []
        for i, cut in enumerate(skeleton.causes):
            parent_side, slot = divmod(i, 2)
            owner = source_rows[parent_side]
            first_join = owner["source"]
            lost_word = first_join.setting + "110"
            causes.append({"index": cut, "knot": frame.base[cut], "leaf_axes": owner["axes"],
                           "leaf_lost": (lost_word, lost_word.translate(FLIP)), "leaf_output": owner["output"],
                           "operand": owner["operands"][slot], "hidden_original": skeleton.feeds[i].hidden})
        label = f"C {skeleton.causes} {pair.pins} {variant} {leaf_order} {sponsor_side}"
        yield load_parent(frame.base, {"label": label, "family": "C", "events": prefix + (incoming, close),
                                        "axes": source_table["axes"], "output": 33, "lost": source_table["wanted"],
                                        "causes": causes, "public": sorted(set(pair.left.public) | set(pair.right.public)),
                                        "mark": 10, "earlier_marks": meta["source_closes"],
                                        "source_reference": "regenerated from the sealed signed original cause population"})


def literal_a_menu(base, old, source_role):
    """All two-write private replacements on this exact old closing history."""
    stage = base + tuple(e["knot"] for e in old)
    for measured, hidden, operand in source_role:
        carrier = tuple(sorted((measured, hidden, operand)))
        if carrier not in stage:
            continue
        for donor in stage:
            if measured not in donor or donor == carrier:
                continue
            first_pair = tuple(n for n in donor if n != measured)
            fresh = max(n for law in stage for n in law) + 1
            intro = event(old, first_pair, fresh, True, "A_private_before_use")
            close = event(old + (intro,), (hidden, operand), fresh, False, "A_hold_private_output")
            yield {"events": old + (intro, close), "replaced": measured, "admitted_output": fresh,
                   "first_donor": donor, "second_donor": carrier, "first_is_original_knot": donor in base}


def a_parents(frame, skeleton, replaced):
    """Nominate all inherited signed A replacements on the registered old join forms."""
    pair = skeleton.first_joins
    for length in (9, 10):
        for third in range(27):
            if length == 9 and third not in pair.left.measured + pair.right.measured:
                continue
            if not any(c == skeleton.causes for c, _ in lower_cut_assignments(frame, pair, third)):
                continue
            dimensions = (False, True) if len(pair.pins) == 6 and third not in dict(pair.pins) else (False,)
            for measure_third in dimensions:
                table = exact_top_table(frame.book(), pair, third, measure_third)
                if not table["is_loss"] or table["proper_gaps"]:
                    continue
                for (variant, sponsor, payer), leaf_order in product(candidate_variants(pair, third, length), ((0, 1), (1, 0))):
                    ordering = tuple((side, i) for side in leaf_order for i in range(4))
                    old, meta = chronology(pair, variant, third, sponsor, ordering, payer)
                    if len({e["knot"] for e in old}) != len(old):
                        continue
                    parts = traced_parts(pair, old, meta)
                    roles = tuple((feed.measured, feed.hidden, parts[i // 2]["operands"][i % 2])
                                  for i, feed in enumerate(skeleton.feeds) if feed.measured == replaced)
                    for new in literal_a_menu(frame.base, old, roles):
                        replacement = new["admitted_output"]
                        axes = tuple(replacement if v == replaced else v for v in table["axes"])
                        # The former full word's bit is now measured on the separate fresh name.
                        label = f"A {skeleton.causes} {table['axes']} /{replaced} {new['first_donor']} {new['second_donor']} {variant} {leaf_order} {sponsor} {payer}"
                        causes = tuple({"index": i, "knot": frame.base[i]} for i in skeleton.causes)
                        yield load_parent(frame.base, {"label": label, "family": "A", "events": new["events"], "axes": axes,
                                                        "output": replacement, "lost": table["wanted"], "causes": causes,
                                                        "public": sorted(set(pair.left.public) | set(pair.right.public)),
                                                        "mark": length + 2, "earlier_marks": (*meta["source_closes"], length),
                                                        "source_reference": "transported private feeder replacement at the inherited signed setting"})
