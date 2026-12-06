"""Independent finite census of the original-role supply registered for B."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from screen import Section, first_actual_cut_return, flags, local_catalogue
from supply import ROOT, digest, load_j, lower_for, pair_donors, require


HERE = Path(__file__).resolve().parent
PROTOCOL = Path("research/DEEPER-GROWN-JOINS-20261206-001B/preregistration.md")


@dataclass(frozen=True)
class FirstJoin:
    public: tuple
    signs: tuple
    feeds: tuple
    cuts: tuple

    @property
    def measured(self):
        return tuple(m for m, _ in self.feeds)


@dataclass(frozen=True)
class Parent:
    pins: tuple
    public: frozenset
    feeds: tuple
    cuts: tuple
    original_footprint: frozenset


@dataclass(frozen=True)
class Variant:
    parent_index: int
    kind: str
    replaced_original: int | None
    pins: tuple
    names: frozenset


def holds_pair(donors, p, cut):
    return any(i != cut for i in donors[tuple(sorted(p))])


def proper_first_word(board, public, feeds):
    """The four-write source admits output b iff at least one old feeder has b."""
    axes = (*public, *(m for m, _ in feeds))
    contributors = tuple(v for pair in feeds for v in pair)
    allowed = set()
    for value in product((0, 1), repeat=4):
        pinned = tuple(zip(axes, value, strict=True))
        if board.witness(pinned) is None:
            return False
        for b in (0, 1):
            if any(board.witness(flags((*pinned, (v, b)))) is not None for v in contributors):
                allowed.add((*value, b))
    return len(allowed) != 32 and all(len({w[:i] + w[i+1:] for w in allowed}) == 16 for i in range(5))


def first_joins(board, cap=None):
    donors = pair_donors(board.base)
    roster_pairs = tuple(donors) if cap is None else tuple(donors)[:cap]
    catalogue, counts = [], Counter()
    for p in roster_pairs:
        for values in product((0, 1), repeat=2):
            signs = tuple(zip(p, values, strict=True))
            roles = local_catalogue(board, signs, 1, donors=donors)
            choices = {}
            for r in roles:
                pair = (r["measured"], r["hidden"])
                cuts = tuple(i for i in r["locally_releasing_rows"] if holds_pair(donors, pair, i))
                if cuts:
                    choices[pair] = cuts
            for first, second in combinations(sorted(choices), 2):
                if set(first) & set(second):
                    continue
                feeds = (first, second)
                if board.witness(flags((*signs, (first[0], 1), (second[0], 1)))) is None:
                    continue
                counts["two_forced_feeders"] += 1
                if not proper_first_word(board, p, feeds):
                    continue
                counts["proper_source_reading"] += 1
                releases = []
                for own, cross in ((first, second), (second, first)):
                    wanted = flags((*signs, (own[0], 1), (own[1], 0), (cross[0], 1), (cross[1], 1)))
                    bypass = flags((*signs, (cross[0], 1), (cross[1], 0)))
                    releases.append(tuple(i for i in choices[own] if holds_pair(donors, cross, i)
                                          and board.witness(bypass, omitted=i) is None and board.witness(wanted, omitted=i) is not None))
                assigns = tuple((i, j) for i, j in product(*releases) if i != j)
                if assigns:
                    catalogue.append(FirstJoin(p, signs, feeds, assigns))
                    counts["two_crossed_lower_cuts"] += 1
                    counts["source_cut_assignments"] += len(assigns)
    counts["held_public_pairs_opened"] = len(roster_pairs)
    return tuple(catalogue), dict(counts)


def old_parents(board, sources):
    donors = pair_donors(board.base)
    parents, counts = [], Counter()
    for left, right in combinations(sources, 2):
        if len(set(left.public) & set(right.public)) != 1:
            continue
        public = frozenset((*left.public, *right.public))
        measurements = set(left.measured + right.measured)
        if len(measurements) not in (3, 4) or measurements & public:
            continue
        pins = flags((*left.signs, *right.signs, *((m, 1) for m in sorted(measurements))))
        feeds = left.feeds + right.feeds
        hidden = {h for _, h in feeds}
        if pins is None or hidden & dict(pins).keys():
            continue
        counts["different_overlapping_public_pairs"] += 1
        if board.witness(pins) is None:
            counts["no_common_parent_original"] += 1
            continue
        found = False
        for a, b in product(left.cuts, right.cuts):
            cuts = (*a, *b)
            if len(set(cuts)) != 4 or any(not holds_pair(donors, p, cut) for p, cut in product(feeds, cuts)):
                continue
            requests = [flags((*pins, (own[1], 0), (feeds[i ^ 1][1], 1))) for i, own in enumerate(feeds)]
            if not all(board.witness(w, omitted=cut) is not None for cut, w in zip(cuts, requests, strict=True)):
                continue
            found = True
            footprint = frozenset((*dict(pins), *hidden, *(v for index in cuts for v in board.base[index])))
            parents.append(Parent(pins, public, feeds, cuts, footprint))
            counts["cut_assigned_parent_skeletons"] += 1
        if not found:
            counts["no_four_independent_crossed_returns_at_parent"] += 1
    return tuple(parents), dict(counts)


def transported(parents):
    variants = []
    for i, p in enumerate(parents):
        variants.append(Variant(i, "C", None, p.pins, frozenset(dict(p.pins))))
        for replace in sorted({m for m, _ in p.feeds}):
            pins = tuple((v, b) for v, b in p.pins if v != replace)
            variants.append(Variant(i, "A", replace, pins, frozenset(dict(pins))))
    return tuple(variants)


def eight_rows(board, parents, variants):
    index = defaultdict(list)
    for i, v in enumerate(variants):
        parent = parents[v.parent_index]
        for n, b in v.pins:
            if n in parent.public:
                index[n, b].append(i)
    counts, possible, blocked = Counter(), [], []
    width_counts = Counter()
    common_measured_counts = defaultdict(Counter)
    cut_overlap_counts = defaultdict(Counter)
    old_width_on_shared_name = defaultdict(Counter)
    for (name, spin), rows in sorted(index.items()):
        for i, j in combinations(rows, 2):
            left, right = variants[i], variants[j]
            left_parent, right_parent = parents[left.parent_index], parents[right.parent_index]
            category = "".join(sorted((left.kind, right.kind)))
            counts[category + "_public_group_comparisons"] += 1
            common_names = left.names & right.names
            common_measured_counts[category][len(common_names)] += 1
            if common_names != {name}:
                counts["wrong_measured_intersection"] += 1
                continue
            counts["one_measured_public_original"] += 1
            cuts = left_parent.cuts + right_parent.cuts
            cut_overlap_counts[category][8 - len(set(cuts))] += 1
            old_width_on_shared_name[category][len(left.names | right.names)] += 1
            if len(set(cuts)) < 8:
                counts["overlapping_designated_lower_knots"] += 1
                continue
            common = flags((*left.pins, *right.pins))
            sample = board.witness(common)
            if sample is None:
                counts["no_common_intact_original"] += 1
                continue
            counts["intact_and_eight_distinct_cuts"] += 1
            exact_pair = {"variants": [(v.kind, v.replaced_original, v.parent_index) for v in (left, right)],
                          "common_original": [name, spin], "common_pins": common, "intact_witness": sample,
                          "earlier_all_original_names_intersection": sorted(left_parent.original_footprint & right_parent.original_footprint),
                          "incidental_common_hidden": sorted({h for _, h in left_parent.feeds} & {h for _, h in right_parent.feeds}),
                          "eight_preassigned_original_indices": cuts}
            returns = []
            for v, p in ((left, left_parent), (right, right_parent)):
                for slot, (_, own) in enumerate(p.feeds):
                    cross = p.feeds[slot ^ 1][1]
                    # For transported A, the old sign belongs to the new measured letter.
                    # No old feeder reversal is stipulated for the necessary supply test.
                    pinned = flags((*common, (own, 0), (cross, 1))) if v.kind == "C" else common
                    returns.append(first_actual_cut_return(board, pinned, p.cuts[slot], (0, 1)))
            exact_pair["signed_cut_witnesses"] = returns
            if all(w is not None for w in returns):
                counts["survives_original_layer"] += 1
                counts[f"{category}_survives_original_layer"] += 1
                width_counts[len(common)] += 1
                if exact_pair["earlier_all_original_names_intersection"] == [name]:
                    counts["survives_with_one_full_original_name"] += 1
                possible.append(exact_pair)
            else:
                counts["a_designated_original_cut_has_no_coupled_return"] += 1
                counts[f"{category}_a_designated_cut_fails"] += 1
                blocked.append(exact_pair)
    return {"counts": dict(counts), "possible_by_number_of_retained_originals": dict(sorted(width_counts.items())),
            "comparison_counts_by_measured_original_intersection": common_measured_counts,
            "sole_measured_overlap_counts_by_number_of_shared_lower_cuts": cut_overlap_counts,
            "sole_measured_overlap_counts_by_number_of_distinct_original_letters": old_width_on_shared_name,
            "blocked": blocked, "possible": possible}


def lower_input(alternate):
    if not alternate:
        base, fingerprint = load_j()
        return base, fingerprint, "J", None
    raw = (HERE / "rank.json").read_bytes()
    row = json.loads(raw)["first_eligible_by_published_order_on_H_ties"]
    require(row["eligible_for_fallback"], "No registered alternate selected")
    return lower_for(row), row["roster_sha256"], f'{row["method"]}-{row["index"]}', sha256(raw).hexdigest()


def records(registered, pilot, alternate):
    raw = check_output(["git", "show", f"{registered}:{PROTOCOL}"], cwd=ROOT)
    require(raw == (ROOT / PROTOCOL).read_bytes(), "Current preregistration differs from the activation revision")
    base, fingerprint, lower_label, rank_sha = lower_input(alternate)
    started = perf_counter()
    with Section(base) as board:
        first, first_stats = first_joins(board, cap=4 if pilot else None)
        first_end = perf_counter()
        if not pilot and not alternate:
            require((len(first), sum(len(s.cuts) for s in first)) == (237, 265), "J did not reproduce the published 237/265 source counts")
        print(lower_label, "first sources", first_stats, round(first_end-started, 3), flush=True)
        parent, parent_stats = old_parents(board, first)
        variants = transported(parent)
        paired_at = perf_counter()
        print(lower_label, "parents", parent_stats, dict(Counter(v.kind for v in variants)), round(paired_at-first_end, 3), flush=True)
        result = eight_rows(board, parent, variants)
    result.update(activation=registered, preregistration_sha256=sha256(raw).hexdigest(), lower_roster_sha256=fingerprint,
                  lower=lower_label, fallback_rank_sha256=rank_sha, pilot=pilot, first_source_counts=first_stats,
                  older_parent_counts=parent_stats,
                  independent_signed_parent_catalogue_sha256=digest([(p.pins, p.feeds, p.cuts) for p in parent]),
                  template_variants=dict(Counter(v.kind for v in variants)),
                  sources_seconds=first_end-started, parent_seconds=paired_at-first_end,
                  eight_seconds=perf_counter()-paired_at, new_growth_draws=0, native_upper_candidates_opened=0)
    print(lower_label, result["counts"], round(result["eight_seconds"], 3), flush=True)
    return result


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--release", required=True, help="Immutable activation revision containing the registered B preregistration")
    cli.add_argument("--pilot", action="store_true", help="First four lexicographic public pairs for timing after activation")
    cli.add_argument("--alternate", action="store_true", help="Use the sole released maximum-H alternate")
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    report = records(args.release, args.pilot, args.alternate)
    if args.output:
        with args.output.open("x") as output:
            json.dump(report, output, indent=2)
            output.write("\n")
