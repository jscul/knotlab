"""Recount the not-all-equal patterns and their majority substitutions."""

import argparse
from collections import Counter
from itertools import combinations, permutations, product
import json
from math import comb
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "out"
DIGITS = tuple(product(range(3), repeat=3))
DIGIT_INDEX = {law: i for i, law in enumerate(DIGITS)}
BASE_LAWS = tuple(tuple(3 * g + v for g, v in enumerate(law)) for law in DIGITS)
STATES = tuple(product(range(2), repeat=9))
WORDS = {n: tuple(product(range(2), repeat=n)) for n in (2, 3)}
NAE_WORDS = WORDS[3][1:-1]
ZERO_WORD = (0, 0, 0)
ONE_WORD = (1, 1, 1)
ALL_STATES = (1 << len(STATES)) - 1
PROJECTIONS = {
    watched: {
        word: sum(1 << i for i, s in enumerate(STATES) if tuple(s[x] for x in watched) == word)
        for word in WORDS[len(watched)]
    }
    for size in (2, 3)
    for watched in combinations(range(9), size)
}
BREAKS = tuple(PROJECTIONS[t][ZERO_WORD] | PROJECTIONS[t][ONE_WORD] for t in BASE_LAWS)
EQUAL_TOP = sum(
    1 << i for i, s in enumerate(STATES)
    if (sum(s[0:3]) >= 2) == (sum(s[3:6]) >= 2) == (sum(s[6:9]) >= 2)
)
P6 = ((0, 3, 6), (0, 3, 7), (1, 4, 7), (1, 4, 8), (2, 5, 6), (2, 5, 8))
T7 = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8))


def relabelling_masks():
    for reorder in permutations(range(3)):
        for rename in product(tuple(permutations(range(3))), repeat=3):
            yield tuple(
                1 << DIGIT_INDEX[tuple(rename[g][law[g]] for g in reorder)]
                for law in DIGITS
            )


RELABEL = tuple(relabelling_masks())


def images(ids):
    return {sum(translation[j] for j in ids) for translation in RELABEL}


def to_ids(laws):
    return tuple(DIGIT_INDEX[tuple(v - 3 * g for g, v in enumerate(t))] for t in laws)


def law_key(laws):
    return sum(1 << i for i in to_ids(laws))


def components(laws, shared_count):
    by_key = {}
    for i, law in enumerate(laws):
        for key in combinations(law, shared_count):
            by_key.setdefault(key, set()).add(i)

    remaining = set(range(len(laws)))
    sizes = []
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        reached = {first}
        to_check = list(reached)
        while to_check:
            i = to_check.pop()
            for key in combinations(laws[i], shared_count):
                new = by_key[key] & remaining
                remaining.difference_update(new)
                reached.update(new)
                to_check.extend(sorted(new, reverse=True))
        sizes.append(len(reached))
    return sizes


def base_read(ids, laws):
    failed = [BREAKS[j] for j in ids]
    union = 0
    for bad in failed:
        union |= bad
    if EQUAL_TOP & ~union:
        return False, False, None

    allowed = ALL_STATES ^ union
    held = set(laws)
    faithful = bool(allowed) and all(
        bool(allowed & states) == (watched not in held or word in NAE_WORDS)
        for watched, reads in PROJECTIONS.items()
        for word, states in reads.items()
    )
    if not faithful:
        return True, False, None

    seen = 0
    repeated = 0
    for bad in failed:
        repeated |= seen & bad
        seen |= bad
    exclusive_equal_words = EQUAL_TOP & ~repeated
    needed = sum(bool(exclusive_equal_words & bad) for bad in failed)
    return True, True, needed


def count_base(sizes, limit):
    by_size = {}
    selected = []
    for size in sizes:
        visited = bytearray(1 << len(DIGITS))
        counts = Counter()
        by_slots = {}
        seen = 0
        for ids in combinations(range(len(DIGITS)), size):
            if limit is not None and seen >= limit:
                break
            seen += 1
            key = sum(1 << i for i in ids)
            if visited[key]:
                continue
            copies = images(ids)
            for copy in copies:
                visited[copy] = 1
            weight = len(copies)
            laws = tuple(BASE_LAWS[i] for i in ids)
            slots = len(set().union(*map(set, laws)))
            subcount = by_slots.setdefault(slots, Counter())
            subcount["patterns"] += weight
            subcount["classes"] += 1
            top, faithful, needed = base_read(ids, laws)
            subcount["top bound"] += weight * top
            subcount["top bound and faithful"] += weight * faithful
            if not faithful:
                continue

            is_strict = needed == size
            subcount["strict at height 1"] += weight * is_strict
            subcount["classes strict at height 1"] += is_strict
            differing = sorted({
                changed[0] for a, b in combinations(laws, 2)
                if len(changed := [g for g in range(3) if a[g] != b[g]]) == 1
            })
            pair_parts = components(laws, 2)
            one_parts = components(laws, 1)
            candidate = 5 <= size <= 7 and slots == 9 and len(differing) < 3 and len(one_parts) == 1
            if slots == 9:
                counts["patterns"] += weight
                counts["classes"] += 1
                counts["pair-connected"] += weight * (len(pair_parts) == 1)
                counts["pair-connected without a differing pair in every group"] += (
                    weight * (len(pair_parts) == 1 and len(differing) < 3)
                )
                counts["differing pair in every group (height 3 refused under any proposal)"] += (
                    weight * (len(differing) == 3)
                )
                counts["not pair-connected (held pairs never grow the whole tower)"] += (
                    weight * (len(pair_parts) > 1)
                )
                counts["neither pair-connected nor a differing pair in every group"] += (
                    weight * (len(pair_parts) > 1 and len(differing) < 3)
                )
                counts["distinction-connected"] += weight * (len(one_parts) == 1)
                counts["distinction-connected lacking a differing pair in some group"] += (
                    weight * (len(differing) < 3 and len(one_parts) == 1)
                )
                counts["neither distinction-connected nor missing any differing group"] += (
                    weight * (len(one_parts) > 1 and len(differing) == 3)
                )
            if candidate or is_strict:
                selected.append({
                    "class": laws,
                    "laws": size,
                    "slots held": slots,
                    "patterns in the class": weight,
                    "shared-pair part sizes": sorted(pair_parts),
                    "shared-distinction part sizes": sorted(one_parts),
                    "differing pair in groups": differing,
                    "strict at height 1": is_strict,
                    "laws needed at height 1": needed,
                    "in archived open-pattern denominator": candidate,
                })
        total = comb(len(DIGITS), size)
        if seen == total:
            assert sum(group["patterns"] for group in by_slots.values()) == total
        by_size[size] = {
            "all labelled patterns": total,
            "labelled patterns traversed": seen,
            "orbits classified, including all their images": sum(g["classes"] for g in by_slots.values()),
            "by slots held": by_slots,
            "all nine slots, top bound and faithful": counts,
        }
    return {"sizes": by_size, "classes selected for tower checks": selected}


def substitutions(laws, h):
    """A law at the next height chooses one named slot under each previous slot."""
    digits = tuple(tuple(v - 3 * g for g, v in enumerate(t)) for t in laws)
    levels = [()]
    old = [(1, 2, 3)]
    for _ in range(h):
        old = [
            tuple(3 * (slot - 1) + d + 1 for slot, d in zip(row, child))
            for row in old for child in digits
        ]
        levels.append(old)
    return levels


def majority_clauses(children, output):
    for word in WORDS[3]:
        blockers = [(-v if bit else v) for v, bit in zip(children, word)]
        yield [*blockers, output if sum(word) >= 2 else -output]


def hierarchy(h):
    n = 3 ** (h + 1)
    layers = [list(range(1, n + 1))]
    clauses = []
    for _ in range(h):
        current = layers[-1]
        later = list(range(n + 1, n + len(current) // 3 + 1))
        for i, parent in enumerate(later):
            clauses.extend(majority_clauses(current[3 * i:3 * i + 3], parent))
        n += len(later)
        layers.append(later)
    return layers, clauses, n


def enabled_laws(laws, start):
    selectors = list(range(start, start + len(laws)))
    clauses = [
        [-selector, *(sign * v for v in law)]
        for law, selector in zip(laws, selectors)
        for sign in (1, -1)
    ]
    return selectors, clauses


def three_value(literals, values):
    return tuple(v in values for v in literals)


def majority_values(values, n, height):
    result = [list(v in values for v in range(1, n + 1))]
    for _ in range(height):
        now = result[-1]
        result.append([sum(now[i:i + 3]) >= 2 for i in range(0, len(now), 3)])
    return result


def exact_read(pattern, levels, h):
    laws = levels[h]
    layers, reading, n = hierarchy(h)
    selectors, law_clauses = enabled_laws(laws, n + 1)
    top = layers[-1]
    top_equal = [-v for v in top]
    with Solver(name="minisat-gh", bootstrap_with=reading + law_clauses) as sat:
        words = [
            word for word in WORDS[3]
            if sat.solve(assumptions=selectors + [v if b else -v for v, b in zip(top, word)])
        ]
        top_bound = tuple(words) == NAE_WORDS
        needed = []
        if top_bound:
            for i, selector in enumerate(selectors):
                active = selectors[:i] + [-selector] + selectors[i + 1:]
                if sat.solve(assumptions=active + top_equal):
                    values = {v for v in sat.get_model() if v > 0}
                    assert [
                        j for j, law in enumerate(laws)
                        if len(set(three_value(law, values))) == 1
                    ] == [i]
                    assert majority_values(values, len(layers[0]), h)[-1] == [False] * 3
                    needed.append(i)

        crossings = []
        for li in range(1, h):
            crossing_words = []
            layer = layers[li]
            for crossing in levels[h - li]:
                watched = tuple(layer[v - 1] for v in crossing)
                crossing_words.append(tuple(
                    word for word in WORDS[3]
                    if sat.solve(assumptions=selectors + [v if b else -v for v, b in zip(watched, word)])
                ))
            crossings.append({
                "layer": li,
                "crossing triples": len(crossing_words),
                "bound": sum(w == NAE_WORDS for w in crossing_words),
            })

    pair_parts = components(laws, 2)
    # At every step each crossing repeats the base constraints on its three
    # blocks. The exact base projection therefore also checks the next read
    # from the crossings alone, with all three blocks' distinctions free.
    crossings_alone = base_read(to_ids(pattern), pattern)[0]
    return {
        "laws": len(laws),
        "top words": len(words),
        "top bound": top_bound,
        "laws needed at the top": len(needed) if top_bound else None,
        "laws needed at the top (one-based substitution order)": [i + 1 for i in needed],
        "crossings": crossings,
        "crossings alone bind each next layer": crossings_alone,
        "strict": top_bound and crossings_alone and len(needed) == len(laws)
        and all(r["bound"] == r["crossing triples"] for r in crossings),
        "first law's shared-pair part size": pair_parts[0],
        "shared-pair part sizes": sorted(pair_parts),
        "shared-distinction part sizes": sorted(components(laws, 1)),
    }


def self_forcing(laws, n):
    """Remove every law breakable with all other remaining laws kept."""
    selectors, clauses = enabled_laws(laws, n + 1)
    live = list(range(len(laws)))
    removals = []
    with Solver(name="minisat-gh", bootstrap_with=clauses) as sat:
        while live:
            active = [selectors[i] for i in live]
            removable = set()
            for pos, i in enumerate(live):
                others = active[:pos] + [-active[pos]] + active[pos + 1:]
                if sat.solve(assumptions=others + [-v for v in laws[i]]):
                    values = {v for v in sat.get_model() if v > 0}
                    assert [
                        j for j in live if len(set(three_value(laws[j], values))) == 1
                    ] == [i]
                    removable.add(i)
            removals.append(len(removable))
            if not removable:
                break
            live = [i for i in live if i not in removable]
    return {
        "largest self-forcing set": len(live),
        "laws implied by the others in the full stage": len(laws) - removals[0],
        "laws removed per pass": removals,
    }


def read_towers(base, limit):
    classes = base["classes selected for tower checks"]
    # The finite probe starts at the largest towers that need full readings.
    ordered = sorted(classes, key=lambda r: (not r["strict at height 1"], -r["laws"], r["class"]))
    output = []
    for row in ordered[:limit]:
        pattern = tuple(map(tuple, row["class"]))
        levels = substitutions(pattern, 3)
        heights = {}
        for h in (2, 3):
            readings = exact_read(pattern, levels, h) if row["strict at height 1"] else {}
            readings.update(self_forcing(levels[h], 3 ** (h + 1)))
            heights[h] = readings
        output.append({**row, "heights": heights})
    assert len(output) == (len(classes) if limit is None else min(len(classes), limit))
    return output


def read_json(path):
    return json.loads(path.read_text())


def compare_base(base):
    counts = base["sizes"]
    selected = base["classes selected for tower checks"]
    verified = {}
    for sizes, filename in [((5,), "patterns_5.json"), ((6, 7), "patterns.json")]:
        archive = read_json(ARCHIVE / filename)
        for size in sizes:
            actual = counts[size]["all nine slots, top bound and faithful"]
            assert all(actual[k] == v for k, v in archive[f"size {size}"].items()), size
        rows = {}
        for row in selected:
            if row["laws"] in sizes and row["in archived open-pattern denominator"]:
                rows.update((copy, row) for copy in images(to_ids(row["class"])))
        archived = archive["open patterns"]
        assert set(rows) == {law_key(entry["laws"]) for entry in archived}
        assert len(rows) == len(archived)
        for raw in archived:
            actual = rows[law_key(raw["laws"])]
            assert raw["size"] == actual["laws"]
            expected_signature = [
                len(actual["shared-pair part sizes"]) == 1,
                len(actual["shared-distinction part sizes"]) == 1,
            ]
            assert [raw["pair-connected"], raw["distinction-connected"]] == expected_signature
            # Relabelling changes the group labels, so compare the labelled raw words.
            raw_laws = raw["laws"]
            differing = []
            for g in range(3):
                projections = {tuple(v for j, v in enumerate(law) if j != g) for law in raw_laws}
                if len(projections) < len(raw_laws):
                    differing.append(g)
            assert raw["differing pair in groups"] == differing
        verified[filename] = len(archived)

    expected8 = read_json(ARCHIVE / "patterns8.json")
    all_nine = counts[8]["by slots held"][9]
    assert all_nine["top bound and faithful"] == expected8["eight-law patterns (all nine slots, faithful, top bound)"]
    assert all_nine["strict at height 1"] == expected8["strict at height 1"]
    return verified


def compare_towers(rows):
    by_key = {law_key(r["class"]): r for r in rows}
    controls = {}
    for archive in ("strict_open_patterns_5.json", "strict_open.json", "paired_strict.json"):
        raw = read_json(ARCHIVE / archive)
        source = raw["classes"] if "rows" not in raw else raw["rows"]
        for record in source:
            r = by_key[law_key(record["class"])]
            assert r["strict at height 1"] == record["strict at height 1"]
            count_key = "patterns in the class" if "patterns in the class" in record else "patterns"
            assert r["patterns in the class"] == record[count_key]
            if "strict at height 2" in record:
                h2 = r["heights"][2]
                assert h2["strict"] == record["strict at height 2"]
                assert h2["laws needed at the top"] == record["laws needed at the top, height 2"]
        controls[archive] = len(source)

    for archive in ("strict_h3_patterns_5.json", "strict_h3.json"):
        source = read_json(ARCHIVE / archive)["classes"]
        for record in source:
            r = by_key[law_key(record["class"])]
            h3 = r["heights"][3]
            assert h3["strict"] == record["strict at height 3"]
            assert h3["laws"] == record["laws at height 3"]
            assert h3["laws needed at the top"] == record["laws needed at the top"]
            assert h3["crossings"] == record["crossings"]
            assert h3["first law's shared-pair part size"] == record["held pair: laws reached"]
        controls[archive] = len(source)

    by_image = {}
    for r in rows:
        if r["in archived open-pattern denominator"]:
            by_image.update((k, r) for k in images(to_ids(r["class"])))
    for archive in ("patterns_5.json", "patterns.json"):
        source = read_json(ARCHIVE / archive)["open patterns"]
        for raw in source:
            row = by_image[law_key(raw["laws"])]
            assert [row["heights"][h]["largest self-forcing set"] for h in (2, 3)] == raw[
                "largest 1-robust set at heights 2, 3"
            ]
            if "no law implied by the others at heights 2, 3" in raw:
                assert [
                    row["heights"][h]["laws implied by the others in the full stage"] == 0 for h in (2, 3)
                ] == raw["no law implied by the others at heights 2, 3"]
        controls[archive] = len(source)

    for name, pattern in [("P6", P6), ("T7", T7)]:
        r = next(r for r in rows if law_key(pattern) in images(to_ids(r["class"])))
        for h in (2, 3):
            h_result = r["heights"][h]
            archive = f"onedist_{name}_h{h}.json"
            raw = read_json(ARCHIVE / archive)
            assert h_result["laws"] == raw["laws"]
            assert h_result["top words"] == raw["top words"]
            assert h_result["top bound"] == raw["top bound"]
            assert h_result["laws needed at the top"] == raw["laws needed at the top"]
            assert h_result["crossings"] == raw["crossing triples bound"]
            assert h_result["laws implied by the others in the full stage"] == raw["laws forced by the others"]
            raw_parts = raw["parts under shared pairs"]
            if isinstance(raw_parts, int):
                assert len(h_result["shared-pair part sizes"]) == raw_parts
            else:
                assert h_result["shared-pair part sizes"] == raw_parts
            controls[archive] = 1
    return controls


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("base", "towers"))
    parser.add_argument("--sizes", type=int, nargs="+", default=list(range(1, 9)))
    parser.add_argument("--limit", type=int)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    if args.phase == "base":
        output = count_base(args.sizes, args.limit)
        if args.limit is None and {5, 6, 7, 8} <= set(args.sizes):
            output["archive open rows matched"] = compare_base(output)
        short = {
            size: {
                "total": row["labelled patterns traversed"],
                "orbits": row["orbits classified, including all their images"],
                "eligible": row["all nine slots, top bound and faithful"].get("patterns", 0),
                "height-1 strict classes by slots held": {
                    slots: tallies["classes strict at height 1"]
                    for slots, tallies in row["by slots held"].items()
                    if tallies["classes strict at height 1"]
                },
            }
            for size, row in output["sizes"].items()
        }
    else:
        base = read_json(HERE / "census_base.json")
        output = {"classes": read_towers(base, args.limit)}
        if args.limit is None:
            output["matched archive rows by file"] = compare_towers(output["classes"])
        short = {
            "classes checked": len(output["classes"]),
            "strict at heights 2 and 3": [
                {k: r[k] for k in ("class", "laws", "slots held", "patterns in the class")}
                for r in output["classes"]
                if all(r["heights"][h].get("strict") for h in (2, 3))
            ],
        }
    if args.write:
        assert args.limit is None
        (HERE / f"census_{args.phase}.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(short))


if __name__ == "__main__":
    main()
