"""Recount saved stage-template rows with no imports from the study."""

import argparse
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import permutations, product
import json
from math import comb, sqrt
from pathlib import Path
from random import Random
from statistics import stdev
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE.parent / "out"

# Written law order determines the cover indexed by each seed.
P6 = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
PATTERNS = {
    "P6": P6,
    "S6": ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)),
    "F5": ((0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)),
    "C7": ((0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)),
    "P6-3": P6[:3] + P6[4:],
    "P6+": P6 + ((0, 4, 6),),
    "T7": ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)),
    "N7": ((0, 3, 6), (0, 3, 7), (0, 3, 8), (0, 4, 6), (0, 5, 6), (1, 3, 6), (2, 3, 6)),
}
STRICT_PATTERNS = ("P6", "S6", "F5", "C7")
MATCHED_PATTERNS = STRICT_PATTERNS + ("T7", "N7")
CLASS_SOURCES = (
    ROOT / "research/ONE-HELD-20261202-001/out/strict_h3.json",
    ROOT / "research/ONE-HELD-20261202-001/out/strict_h3_patterns_5.json",
)

NAME = "the removed cover by name"
HOLDS = "holds the removed cover"
SAME = "in R's class"
BINDS = "binds alone"
LEAST = "least binding alone"
GROWN = "a grown strict class"
CROSSING = "crossing bound in the stage"
SIZE = "laws on the blocks"
STAGE_FIELDS = {"top bound", "laws needed at the top", "laws", "every crossing bound", "strict"}
ROW_FLAGS = (NAME, HOLDS, SAME, BINDS, LEAST, GROWN, CROSSING)
OUTCOME_FIELDS = ("offered", "kept", SIZE, "class", *ROW_FLAGS)


class Run(NamedTuple):
    pattern: str
    h: int
    arm: str
    keep: str
    empty: bool
    seeds: int

    @property
    def tag(self):
        empty = "_empty" if self.empty else ""
        return f"{self.pattern}_h{self.h}_{self.arm}_{self.keep}{empty}_s{self.seeds}"

    @property
    def filename(self):
        return f"template_{self.tag}.json"


def run_roster():
    for pattern in PATTERNS:
        seeds = 500 if pattern in STRICT_PATTERNS else 200
        for arm in "GB":
            yield Run(pattern, 2, arm, "own", False, seeds)
            if pattern in MATCHED_PATTERNS:
                yield Run(pattern, 2, arm, "own", True, seeds)
    for pattern in ("P6", "F5", "N7"):
        for keep in ("zero", "none"):
            yield Run(pattern, 2, "G", keep, False, 200)
    for pattern in ("P6", "F5"):
        yield Run(pattern, 3, "G", "own", False, 40)


@cache
def cover_words(pattern, h):
    return tuple(product(PATTERNS[pattern], repeat=h - 1))


@cache
def two_block_neighbors(pattern, h):
    block_labels = [tuple(zip(*word)) for word in cover_words(pattern, h)]
    return [
        [j for j, other in enumerate(block_labels) if sum(a == b for a, b in zip(labels, other)) == 2]
        for labels in block_labels
    ]


def kept_law(run, cover_index):
    if run.keep == "own":
        return cover_words(run.pattern, run.h)[cover_index][-1]
    if run.keep == "zero":
        return (0, 3, 6)
    return None


@cache
def initial_offer_pool(run, cover_index):
    kept = kept_law(run, cover_index)
    held = [set() if kept is None else {kept[g]} for g in range(3)]
    if not run.empty:
        words = cover_words(run.pattern, run.h)
        prefix = tuple(zip(*words[cover_index]))
        for word in words[:cover_index] + words[cover_index + 1:]:
            for g, digits in enumerate(zip(*word)):
                if digits == prefix[g]:
                    held[g].update(law[g] for law in PATTERNS[run.pattern])
    eligible = frozenset(law for law in LAWS if law != kept and any(law[g] in held[g] for g in range(3)))
    return eligible


# Highest bits represent the first laws in lexicographic order.
LAWS = tuple(reversed(tuple(product(range(3), range(3, 6), range(6, 9)))))
LAW_BITS = {law: 1 << i for i, law in enumerate(LAWS)}
DIGIT_RENAMES = tuple(permutations(range(3)))


def law_mask(laws):
    return sum(LAW_BITS[tuple(law)] for law in laws)


def subset_images(single_law_images):
    images = [0]
    for bit in single_law_images:
        images.extend([image | bit for image in images])
    return images


@cache
def relabelings():
    parts = []
    for group_order in DIGIT_RENAMES:
        for within_groups in product(DIGIT_RENAMES, repeat=3):
            single_law_images = [LAW_BITS[tuple(
                3 * g + within_groups[g][law[old] - 3 * old]
                for g, old in enumerate(group_order)
            )] for law in LAWS]
            parts.append(tuple(subset_images(single_law_images[i:i + 9]) for i in (0, 9, 18)))
    return parts


@cache
def orbit(mask):
    first, middle, last = mask & 511, (mask >> 9) & 511, mask >> 18
    return frozenset(a[first] | b[middle] | c[last] for a, b, c in relabelings())


@cache
def pattern_class(pattern):
    return max(orbit(law_mask(PATTERNS[pattern])))


@cache
def possible_name_and_containment(mask, pattern, kept):
    target = law_mask(PATTERNS[pattern])
    kept_bit = LAW_BITS[kept] if kept is not None else 0
    return frozenset(
        (named == target, named & target == target)
        for named in orbit(mask) if named & kept_bit == kept_bit
    )


@cache
def equal_majority_states():
    states = []
    for state in product((0, 1), repeat=9):
        majorities = [sum(state[i:i + 3]) >= 2 for i in (0, 3, 6)]
        if majorities[0] == majorities[1] == majorities[2]:
            states.append(state)
    return states


@cache
def local_binding(mask):
    """Exhaust the states with three equal majorities, with and without each law."""
    laws = [law for law in LAWS if LAW_BITS[law] & mask]
    deletions_with_witness = set()
    for state in equal_majority_states():
        violated = [law for law in laws if state[law[0]] == state[law[1]] == state[law[2]]]
        if not violated:
            return False, False
        if len(violated) == 1:
            deletions_with_witness.add(violated[0])
    return True, len(deletions_with_witness) == len(laws)


@cache
def grown_classes():
    return {
        law_mask(row["class"])
        for file in CLASS_SOURCES for row in json.loads(file.read_text())["classes"]
        if row.get("strict at height 3") and row["one held distinction"]["grown to the whole stage"]
    }


def validate_row(run, row):
    context = f"{run.tag} seed {row['seed']}"
    for name in ("pattern", "h", "arm", "keep", "empty"):
        assert row[name] == getattr(run, name), (context, name)
    recipe = PATTERNS[run.pattern]
    index = row["seed"] % len(cover_words(run.pattern, run.h))
    assert row["cover index"] == index, context
    assert all(type(row[name]) is bool for name in ROW_FLAGS), context

    kept = kept_law(run, index)
    size = row[SIZE]
    assert kept is None or kept in recipe, context
    assert size == row["kept"] + (kept is not None), context
    assert (0 <= row["kept"] <= row["offered"] and 0 <= size <= 27), context
    if run.arm == "B":
        assert row["offered"] <= 27 - (kept is not None), context

    representative = tuple(map(tuple, row["class"]))
    assert representative == tuple(sorted(set(representative))), context
    assert size == len(representative), context
    mask = law_mask(representative)
    assert mask == max(orbit(mask)), context
    assert (row[BINDS], row[LEAST]) == local_binding(mask), context
    assert row[SAME] == (mask == pattern_class(run.pattern)), context
    assert row[GROWN] == (mask in grown_classes()), context
    possible = possible_name_and_containment(mask, run.pattern, kept)
    assert (row[NAME], row[HOLDS]) in possible, context

    assert not row[BINDS] or row[CROSSING], context
    assert STAGE_FIELDS.intersection(row) == (set() if run.empty else STAGE_FIELDS), context
    if run.empty:
        assert row[CROSSING] == row[BINDS], context
    else:
        assert row["laws"] == len(recipe)**run.h - len(recipe) + size, context
        assert not row["every crossing bound"] or row[CROSSING], context
        needed = row["laws needed at the top"]
        assert (0 <= needed <= row["laws"]) if row["top bound"] else needed is None, context
        strict = row["top bound"] and row["every crossing bound"] and needed == row["laws"]
        assert row["strict"] == strict, context
    return tuple(len({pair[i] for pair in possible}) == 1 for i in (0, 1))


def class_counts(rows):
    return Counter(tuple(map(tuple, row["class"])) for row in rows)


def numbers(rows):
    counts = {name: sum(row[name] for row in rows) for name in ROW_FLAGS}
    counts["rows"] = len(rows)
    for name in ("top bound", "every crossing bound", "strict"):
        counts[name] = sum(row[name] for row in rows) if rows and name in rows[0] else None
    return counts


def check_stored_totals(run, data, counts, sizes, classes):
    for name in (NAME, HOLDS, SAME, LEAST, GROWN, CROSSING):
        assert counts[name] == data[name], (run.tag, name)
    assert (counts["strict"] or 0) == data["strict stage"], run.tag
    assert sizes == data[f"{SIZE} (min, mean, max)"], run.tag
    assert len(classes) == data["classes"], run.tag
    reported_top_classes = [(tuple(map(tuple, json.loads(cls))), n) for cls, n in data["top classes"]]
    assert classes.most_common(5) == reported_top_classes, run.tag


def read_run(run, limit):
    source = OUT / run.filename
    raw = source.read_bytes()
    data = json.loads(raw)
    for name, expected in run._asdict().items():
        assert data[name] == expected, (source, name)
    seeds = [row["seed"] for row in data["rows"]]
    assert sorted(seeds) == list(range(1, run.seeds + 1)), source
    rows = sorted(data["rows"], key=lambda row: row["seed"])[:limit]

    determined_name = determined_holds = 0
    by_cover = defaultdict(list)
    for row in rows:
        name, holds = validate_row(run, row)
        determined_name += name
        determined_holds += holds
        by_cover[row["cover index"]].append(row)

    counts = numbers(rows)
    sizes = [row[SIZE] for row in rows]
    size_summary = [min(sizes), round(sum(sizes) / len(sizes), 2), max(sizes)]
    classes = class_counts(rows)
    if len(rows) == run.seeds:
        check_stored_totals(run, data, counts, size_summary, classes)
    strict = [row for row in rows if row.get("strict")]
    catalog = {pattern_class(pattern): pattern for pattern in STRICT_PATTERNS}
    neighbors = two_block_neighbors(run.pattern, run.h)
    return rows, {
        **counts, "sha256": sha256(raw).hexdigest(),
        "cover size (min, mean, max)": size_summary,
        "offered (min, max)": [min(row["offered"] for row in rows), max(row["offered"] for row in rows)],
        "rows with more attempts than distinct offers in the pool": sum(
            row["offered"] > 27 - (run.keep != "none") for row in rows
        ),
        "classes": len(classes),
        "same class seeds": [row["seed"] for row in rows if row[SAME]],
        "by name seeds": [row["seed"] for row in rows if row[NAME]],
        "grown class rows": [
            {"seed": row["seed"], "cover index": row["cover index"],
             "class of": catalog[law_mask(row["class"])], "strict stage": row.get("strict")}
            for row in rows if row[GROWN]
        ],
        "named flags fixed by class and kept law": {NAME: determined_name, HOLDS: determined_holds},
        "strict rows": {
            "same class": sum(row[SAME] for row in strict),
            "other class": sum(not row[SAME] for row in strict),
            "least alone": sum(row[LEAST] for row in strict),
            "other class and least alone": sum(not row[SAME] and row[LEAST] for row in strict),
            "distinct other classes": len(class_counts([row for row in strict if not row[SAME]])),
        } if not run.empty else None,
        "covers": [
            {"cover index": index, "word": word, "other covers sharing two blocks": neighbors[index],
             "initially eligible offers": len(initial_offer_pool(run, index)),
             **numbers(by_cover[index])}
            for index, word in enumerate(cover_words(run.pattern, run.h))
        ],
    }


def pair_by_seed(left, right):
    other = {row["seed"]: row for row in right}
    pairs = [(row, other[row["seed"]]) for row in left if row["seed"] in other]
    assert all(a["cover index"] == b["cover index"] for a, b in pairs)
    return pairs


def paired_counts(pairs, name):
    counts = Counter((a[name], b[name]) for a, b in pairs)
    return {
        "pairs": len(pairs),
        "first": counts[True, True] + counts[True, False],
        "second": counts[True, True] + counts[False, True],
        "both": counts[True, True],
        "first only": counts[True, False],
        "second only": counts[False, True],
        "neither": counts[False, False],
    }


def outcome_differences(pairs):
    return {
        "pairs": len(pairs),
        "same on all shared outcome fields": sum(all(a[key] == b[key] for key in OUTCOME_FIELDS) for a, b in pairs),
        "different by field": {name: sum(a[name] != b[name] for a, b in pairs) for name in OUTCOME_FIELDS},
    }


def first_offer_differences(run, comparator, pairs):
    differences = []
    for a, b in pairs:
        if not (a["offered"] and b["offered"]):
            continue
        index = a["cover index"]
        first_eligible = initial_offer_pool(run, index)
        second_eligible = initial_offer_pool(comparator, index)
        order = [law for law in reversed(LAWS) if law != kept_law(run, index)]
        Random(a["seed"]).shuffle(order)
        first = next(law for law in order if law in first_eligible)
        second = next(law for law in order if law in second_eligible)
        if first != second:
            differences.append({"seed": a["seed"], "cover index": index, "first": first, "second": second})
    return {"different first eligible offers": len(differences), "first example": differences[0] if differences else None}


def paired_by_cover(run, pairs, name):
    by_cover = defaultdict(list)
    by_neighbor_count = defaultdict(list)
    neighbors = two_block_neighbors(run.pattern, run.h)
    for a, b in pairs:
        index = a["cover index"]
        by_cover[index].append((a, b))
        by_neighbor_count[len(neighbors[index])].append((a, b))
    return {
        "overall": paired_counts(pairs, name),
        "by cover": [
            {"cover index": i, "two-block neighbors": len(indices), **paired_counts(by_cover[i], name)}
            for i, indices in enumerate(neighbors)
        ],
        "by two-block neighbor count": {
            count: paired_counts(group, name) for count, group in sorted(by_neighbor_count.items())
        },
    }


def exact_paired_p(counts):
    gains, losses = counts["first only"], counts["second only"]
    trials = gains + losses
    return min(1.0, 2 * sum(comb(trials, i) for i in range(min(gains, losses) + 1)) / 2**trials)


def standardized_difference(diffs):
    se = sqrt(len(diffs)) * stdev(diffs)
    return {"standard error in counts": se, "difference divided by standard error": sum(diffs) / se if se else None}


def pooled_least(pairs_by_pattern):
    pattern_names = ("P6", "S6", "C7")
    pairs = [pair for name in pattern_names for pair in pairs_by_pattern[name]]
    counts = paired_counts(pairs, LEAST)
    nominal_p = (counts["first"] + counts["second"]) / (2 * len(pairs))
    unpaired_se = sqrt(2 * len(pairs) * nominal_p * (1 - nominal_p))
    seed_differences = Counter()
    individual_differences = []
    for a, b in pairs:
        difference = int(a[LEAST]) - int(b[LEAST])
        seed_differences[a["seed"]] += difference
        individual_differences.append(difference)
    difference = sum(individual_differences)
    return {
        "patterns": pattern_names, **counts, "difference in counts": difference,
        "unpaired binomial approximation": {
            "standard error in counts": unpaired_se,
            "difference divided by standard error": difference / unpaired_se if unpaired_se else None,
        },
        "paired treating pattern and seed pairs as separate units": {
            **standardized_difference(individual_differences),
            "nominal exact two-sided discordant-pair p": exact_paired_p(counts),
        },
        "paired treating each shared seed as one unit": {
            "seeds": len(seed_differences),
            "differences by seed frequency": dict(sorted(Counter(seed_differences.values()).items())),
            **standardized_difference(list(seed_differences.values())),
        },
    }


def compare_runs(all_rows):
    g, b, b_pairs = {}, {}, {}
    for run, rows in all_rows.items():
        if run.empty:
            continue
        comparator = run._replace(empty=True)
        if comparator not in all_rows:
            continue
        pairs = pair_by_seed(rows, all_rows[comparator])
        assert len(pairs) == len(rows) == len(all_rows[comparator]), run
        if run.arm == "G":
            comparison = paired_by_cover(run, pairs, HOLDS)
            comparison["first offers"] = first_offer_differences(run, comparator, pairs)
            neighbors = two_block_neighbors(run.pattern, run.h)
            comparison["template-only containment seeds with no two-block neighbor"] = [
                a["seed"] for a, b in pairs if a[HOLDS] and not b[HOLDS] and not neighbors[a["cover index"]]
            ]
            g[run.pattern] = comparison
        else:
            b_pairs[run.pattern] = pairs
            comparison = paired_by_cover(run, pairs, LEAST)
            comparison["nominal exact two-sided discordant-pair p"] = exact_paired_p(comparison["overall"])
            comparison["first offers"] = first_offer_differences(run, comparator, pairs)
            comparison["shared recorded outcomes"] = outcome_differences(pairs)
            strict_pairs = [(a, b) for a, b in pairs if a["strict"]]
            comparison["strict template rows paired with baseline"] = {
                "baseline least alone": sum(b[LEAST] for a, b in strict_pairs),
                **outcome_differences(strict_pairs),
            }
            b[run.pattern] = comparison

    kept_law_comparisons = {}
    for run, rows in all_rows.items():
        if run.keep == "own":
            continue
        original = run._replace(keep="own", seeds=500 if run.pattern in STRICT_PATTERNS else 200)
        pairs = pair_by_seed(rows, all_rows[original])
        identical_founder = [(a, b) for a, b in pairs if kept_law(run, a["cover index"]) == kept_law(original, b["cover index"])]
        kept_law_comparisons[run.tag] = {
            "first": run.tag, "second": original.tag,
            "paired containment": paired_by_cover(run, pairs, HOLDS),
            "paired by name": paired_by_cover(run, pairs, NAME),
            "recorded outcomes when the kept law is identical": {
                **outcome_differences(identical_founder),
                "same on all stage fields": sum(
                    all(a[k] == b[k] for k in STAGE_FIELDS) for a, b in identical_founder
                ),
            },
        }
    return {
        "G containment, first template and second no template": g,
        "B least binding alone, first template and second no template": b,
        "B pooled least binding alone": pooled_least(b_pairs),
        "G kept-law comparisons at common seeds": kept_law_comparisons,
    }


def controls_from_records():
    hub = json.loads((OUT / "n7_hub.json").read_text())
    assert hub["one-place laws"] == len(PATTERNS["N7"]) - 1
    assert hub["other triples"] == len(LAWS) - len(PATTERNS["N7"])
    assert hub["subsets"] == 2**hub["one-place laws"]
    assert hub["gate calls"] == hub["subsets"] * (1 + hub["other triples"])
    plain_record = ROOT / "research/TAKE-UP-20261202-001/out/control_N7_h2.json"
    plain = json.loads(plain_record.read_text())
    return {
        "N7 hub as recorded, arithmetic checked": hub,
        "N7 unaltered height-two stage as recorded": {
            "source": str(plain_record.relative_to(ROOT)),
            "laws": plain["laws"], "top bound": plain["top bound"], "middle layers": plain["middle layers"],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="time a seed prefix per panel without writing counts.json")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 2:
        parser.error("--limit must be at least 2")
    roster = sorted(run_roster(), key=lambda run: run.tag)
    assert {run.filename for run in roster} == {file.name for file in OUT.glob("template*.json")}
    assert len(grown_classes()) == 4 and all(mask == max(orbit(mask)) for mask in grown_classes())
    all_rows, counts = {}, {}
    for run in roster:
        all_rows[run], counts[run.tag] = read_run(run, args.limit)
    total = sum(len(rows) for rows in all_rows.values())
    comparisons = compare_runs(all_rows)
    controls = controls_from_records()
    print(f"{len(counts)} panels, {total:,} rows, {orbit.cache_info().currsize:,} distinct relabeling classes checked")
    if args.limit is not None:
        return
    result = {
        "panels": len(counts), "rows": total,
        "checks": [
            "Validated the panel roster, seeds, cover indices, law counts, and saved aggregate fields.",
            "Recomputed every saved representative by group and slot relabeling and every local binding and least flag by Boolean states.",
            "Canonical classes and the kept law determine some by-name and containment flags. All remaining flags are compatible with them.",
            "Checked strictness from the saved whole-stage readings and law count. The original whole-stage readings and gate calls require replay.",
            "Paired on pattern, height, arm, seed and cover index. A no-template control keeps the same law and shuffled pool, while replacing the initially held distinctions can change the first eligible offer.",
            "Standard errors and p values describe alternative nominal sampling assumptions for this exploratory set of seeds.",
        ],
        "grown-class sources": {str(file.relative_to(ROOT)): sha256(file.read_bytes()).hexdigest() for file in CLASS_SOURCES},
        "runs": counts, "comparisons": comparisons, "other recorded controls": controls,
    }
    (HERE / "counts.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
