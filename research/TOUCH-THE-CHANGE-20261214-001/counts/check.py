"""Compare next separation at stages that preserve both groupings."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
PREVIOUS = RESEARCH / "RENEWED-USE-20261214-001"
sys.path.insert(0, str(PREVIOUS / "counts"))
from match import (
    State, checked_step, factor_step, issue, layout, match_layout, part_sets, payer_classes,
    seed_part, separation, shape, sorted_sets, var_names, verify_mapping, weighted_separation,
)
from literal_histories import Diagram, History, SEED
from literal_named_follow import parity_counts

sys.path.insert(0, str(PREVIOUS / "census"))
import count as original


FIRST_WITNESS = ("01", (18, 51), (24, 81))
SECOND_WITNESS = ("01", (24, 75), (18, 81))
NAMED_CONTROL = (("00", (35, 36), (18, 81)), ("00", (59, 60), (18, 81)))


def saved(relative):
    return json.loads((PREVIOUS / relative).read_text())


def stem(settings, first, second):
    return settings, tuple(sorted(first)), tuple(sorted(second))


def initial_bank(census):
    entries = defaultdict(set)
    for row in census:
        for path in row["paths"]:
            first, second = (draw["pair"] for draw in path["draws"][:2])
            entries[stem(row["settings"], first, second)].add("actual_success_stem")
    assert sum("actual_success_stem" in sources for sources in entries.values()) == 8

    for setting, review in saved("review/physical.json").items():
        for route in review["routes"]:
            for control in route["first_controls"].values():
                key = stem(setting, control["alternative"], route["payers"][1])
                entries[key].add("reviewed_first_alternative")

    literal = saved("replay/results.json")
    for row in [literal["other_contribution"], *literal["rivals"]]:
        if row.get("second", {}).get("status") == "paid":
            entries[stem("00", row["first"]["pair"], row["second"]["pair"])].add("literal_first_alternative")

    named = saved("review/controls.json")["direct_physical_controls"]
    for case in ("bypass", "advance_second_loss", "other_four_in_same_arm", "other_four_in_other_arm"):
        first, second = (pay["payment"] for pay in named[case][:2])
        entries[stem("00", first, second)].add("named_first_alternative")
    assert len(entries) == 121
    return entries


def extension_bank(census):
    """Reproduce every class satisfying the original first-use test."""
    entries = set()
    coverage = {}
    for row in census:
        setting = row["settings"]
        tape, world, groups, reserve = original.entrance(setting)
        assert list(map(list, tape)) == row["preparation"]
        w, y = original.issue(13), original.issue(14)
        checks = 0
        mass = 0
        for first in original.draw_classes(world, groups):
            if set(first.pair).intersection(reserve):
                continue
            middle, _ = original.pay(world, first.pair, w)
            if len(middle.parts) != 1:
                continue
            for second in original.draw_classes(middle, dict(groups, W=w)):
                if len(set(second.pair).intersection(w)) != 1 or set(second.pair).intersection(reserve):
                    continue
                _, survivors = original.pay(middle, second.pair, y)
                if len(survivors) < 2:
                    continue
                z, = set(second.pair).difference(w)
                _, older_survivors = original.pay(middle, (min(reserve), z), y)
                if len(older_survivors) > 1:
                    continue
                key = stem(setting, first.pair, second.pair)
                assert key not in entries
                entries.add(key)
                checks += 1
                mass += first.weight * second.weight
        assert checks == row["B2_classes"] and str(mass) == row["probabilities"]["B2"]
        coverage[setting] = {"qualifying_classes": checks, "mass": str(mass)}
    assert len(entries) == 230
    return entries, coverage


@dataclass
class Cut:
    state: State
    factors: tuple
    rows: tuple

    def next(self, pair):
        state, row, move = checked_step(self.state, self.rows, tuple(pair))
        factors = factor_step(self.factors, tuple(pair), row.fresh)
        assert part_sets(state.parts) == part_sets(factors)
        return Cut(state, factors, self.rows + (row,)), row, move

    @classmethod
    def from_seed(cls, tape):
        cut = cls(State.seed(), (seed_part(),), ())
        for payers in tape:
            cut, _, _ = cut.next(payers)
        return cut

    def groups(self):
        parts = sorted_sets(part_sets(self.state.parts))
        physical = defaultdict(list)
        for name in sorted(n for part in parts for n in part):
            physical[issue(name)].append(name)
        operational = [var_names(v) for part in self.factors for block in part.blocks for v in block.vars]
        return {"parts": parts, "issuers": sorted_sets(physical.values()), "operational": sorted_sets(operational)}

    def risk(self):
        p, offered, lost, classes = weighted_separation(self.state, self.rows, self.factors)
        return {"next_separation_probability": str(p), "legal_pairs": offered,
                "separating_pairs": lost, "payer_classes": classes}


def cut_at(key, starts):
    setting, first, second = key
    after_first, _, _ = starts[setting].next(first)
    after_second, _, _ = after_first.next(second)
    return after_second


def missing_words(cut):
    """Count actual missing words in the represented relation by parity."""
    totals = []
    for part in cut.factors:
        even, odd = 1, 0
        for block in part.blocks:
            mixed = [(i, len(v)) for i, v in enumerate(block.vars) if isinstance(v, tuple)]
            block_totals = [0, 0]
            for word in block.words:
                counts = []
                for index, size in mixed:
                    bit = (word >> index) & 1
                    counts.append((1 << (size - 1)) - (bit == 0) - (bit == size % 2))
                block_totals[word.bit_count() % 2] += prod(counts)
            a, b = block_totals
            even, odd = even * a + odd * b, even * b + odd * a
        totals.append([even, odd][part.parity])
    return prod(totals)


def literal_missing_words(cut):
    diagram = Diagram()
    history = History(diagram.primitive(SEED), frozenset(SEED))
    for row in cut.rows:
        history = history.after(diagram, (row.x, row.y))
    return sum(parity_counts(diagram, diagram.negate(history.allowed), sorted(history.live)))


def factor_description(cut, mapping):
    """Record each exact factor in name order after applying a proposed map."""
    found = []
    for part in cut.factors:
        blocks = []
        for block in part.blocks:
            groups = [tuple(sorted(mapping.get(n, n) for n in var_names(v))) for v in block.vars]
            ordering = sorted(range(len(groups)), key=groups.__getitem__)
            words = tuple(sorted(sum(((w >> j) & 1) << k for k, j in enumerate(ordering)) for w in block.words))
            blocks.append((tuple(groups[j] for j in ordering), words))
        found.append((part.parity, tuple(sorted(blocks))))
    return tuple(sorted(found))


def factor_order_bijection(left, right):
    def block_kind(block):
        return tuple(len(var_names(v)) for v in block.vars), tuple(sorted(block.words))

    def part_kind(part):
        return part.parity, tuple(sorted(map(block_kind, part.blocks)))

    sides = [sorted(cut.factors, key=lambda p: (part_kind(p), p.names)) for cut in (left, right)]
    assert list(map(part_kind, sides[0])) == list(map(part_kind, sides[1]))
    mapping = {}
    for a, b in zip(*sides, strict=True):
        for u, v in zip(sorted(a.blocks, key=block_kind), sorted(b.blocks, key=block_kind), strict=True):
            for x, y in zip(u.vars, v.vars, strict=True):
                mapping.update(zip(sorted(var_names(x)), sorted(var_names(y)), strict=True))
    return mapping


def mapped_offer_scores(left, right, mapping):
    """Use one fixed map and count each direction by physical issuing classes."""
    directions = Counter()
    changes = []
    for payers, number, size in payer_classes(left.state):
        other = tuple(sorted(mapping[n] for n in payers))
        a, row_a, move_a = left.next(payers)
        b, row_b, move_b = right.next(other)
        effect_a = separation(move_a, row_a)[0]
        effect_b = separation(move_b, row_b)[0]
        directions[size, effect_a, effect_b] += number
        if effect_a != effect_b:
            changes.append({
                "payers": [payers, other], "legal_named_pairs": number,
                "separates_in_left": effect_a, "separates_in_right": effect_b,
                "resulting_part_sizes": [sorted(map(len, cut.state.parts)) for cut in (a, b)],
            })
    return {
        "counts_by_paid_part_and_left_right_score": {
            f"{size}/{int(a)}/{int(b)}": n for (size, a, b), n in sorted(directions.items())
        },
        "changed_pair_classes": changes,
    }


def witness(starts):
    left, right = (cut_at(key, starts) for key in (FIRST_WITNESS, SECOND_WITNESS))
    first, second = (cut.groups() for cut in (left, right))
    moving = {19: 25, 20: 26, 25: 19, 26: 20, 75: 51}
    for a, b in zip(range(52, 57), range(76, 81), strict=True):
        moving[a], moving[b] = b, a
    mapping = {name: moving.get(name, name) for part in first["parts"] for name in part}
    verify_mapping(first, second, "both", mapping)
    chance = [cut.risk() for cut in (left, right)]
    assert [risk["next_separation_probability"] for risk in chance] == ["583/976", "607/976"]
    guards = []
    for cut in (left, right):
        large = max(cut.factors, key=lambda part: len(part.names))
        block, = (b for b in large.blocks if len(b.vars) > 1)
        guard, tied = block.vars[:2], block.vars[2:]
        assert all(isinstance(v, int) for v in guard) and all(isinstance(v, tuple) for v in tied)
        assert len(tied) == 4
        # The two low bits are the guard and the other four are group parities.
        assert block.words == {w for w in range(64) if (w & 3) in (1, 2)
                               or (w >> 2).bit_count() % 2 == 1 - (w & 1)}
        guards.append({"guard_names": guard, "tied_mixed_groups": tied})

    watches = []
    for payers in ((27, 35), (27, 64)):
        offered_after = []
        for cut, watch in ((left, (6, 25)), (right, (6, 19))):
            assert cut.state.can_meet(*watch) and not set(payers).intersection(watch)
            after, _, _ = cut.next(payers)
            offered_after.append(after.state.can_meet(*watch))
        watches.append({"payers": payers, "matched_meetings": [[6, 25], [6, 19]],
                        "retained_at_left_right": offered_after})
    assert [row["retained_at_left_right"] for row in watches] == [[True, False], [False, True]]
    words = [missing_words(cut) for cut in (left, right)]
    assert words == [literal_missing_words(cut) for cut in (left, right)]
    return {"stems": [FIRST_WITNESS, SECOND_WITNESS], "groups": [first, second], "name_bijection": mapping,
            "chances": chance, "missing_word_counts": words,
            "guard_conditions": guards, "named_watches": watches,
            **mapped_offer_scores(left, right, mapping)}


def initial_checks(starts, entries):
    cuts = {key: cut_at(key, starts) for key in sorted(entries)}
    groups = {key: cut.groups() for key, cut in cuts.items()}
    probabilities = {key: cut.risk() for key, cut in cuts.items()}
    words = {key: missing_words(cut) for key, cut in cuts.items()}
    descriptions = {key: factor_description(cut, {}) for key, cut in cuts.items()}
    matched = defaultdict(list)
    matched_layouts = {key: layout(g, "both") for key, g in groups.items()}
    for key, hierarchy in matched_layouts.items():
        matched[shape(hierarchy)].append(key)

    summary, actual = Counter(), Counter()
    comparisons = []
    for pool in matched.values():
        for left, right in combinations(pool, 2):
            a, b = probabilities[left], probabilities[right]
            assert a["next_separation_probability"] == b["next_separation_probability"]
            assert words[left] == words[right]
            mapping = match_layout(matched_layouts[left], matched_layouts[right], {})
            method = "matching_group_order"
            if factor_description(cuts[left], mapping) != descriptions[right]:
                mapping = factor_order_bijection(cuts[left], cuts[right])
                method = "matching_factor_order"
            verify_mapping(groups[left], groups[right], "both", mapping)
            assert factor_description(cuts[left], mapping) == descriptions[right]
            summary[method] += 1
            if all("actual_success_stem" in entries[key] for key in (left, right)):
                actual[method] += 1
            comparisons.append({"stems": [left, right], "full_relation_copy_by": method})
    assert sum(summary.values()) == 555 and sum(actual.values()) == 12
    return {
        "by_stem": [{"stem": k, "sources": sorted(entries[k]), **probabilities[k], "groups": groups[k],
                     "missing_word_count": words[k]} for k in cuts],
        "simultaneous_matches": comparisons,
        "comparison_counts": {"matching_pairs": sum(summary.values()), "equal_probability": sum(summary.values()),
                              "complete_relation_copies": sum(summary.values()), "noncopies": 0, "unresolved": 0,
                              "map_found_by": dict(summary)},
        "actual_to_actual": {"matching_pairs": sum(actual.values()), "complete_relation_copies": sum(actual.values()),
                             "map_found_by": dict(actual)},
        "first_named_control": [{"stem": key, **probabilities[key], "groups": groups[key]} for key in NAMED_CONTROL],
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--witness-only", action="store_true")
    args = parser.parse_args()
    census = saved("census/results.json")["rows"]
    starts = {row["settings"]: Cut.from_seed(row["preparation"]) for row in census}
    result = {"witness": witness(starts)}
    if not args.witness_only:
        entries = initial_bank(census)
        result["initial_bank"] = initial_checks(starts, entries)
        extension, counts = extension_bank(census)
        assert FIRST_WITNESS in extension and SECOND_WITNESS in extension
        assert FIRST_WITNESS not in entries and SECOND_WITNESS not in entries
        result["extension"] = {"coverage": counts, "distinct_stems": len(extension),
                               "outside_initial_bank": len(extension.difference(entries)), "stopped_on_witness": True}
    text = json.dumps(result, indent=2) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as out:
            out.write(text)


if __name__ == "__main__":
    main()
