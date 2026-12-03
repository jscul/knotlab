"""Replay height-two terminal readings and compare structural relabelling classes.

Use the saved knot lists as inputs. Majority and single-knot deletion are
checked by truth-table constraints, and faithfulness by exact projections.
Classify via shared exact refinement and resolve any remaining comparisons by
branching on a possible correspondence inside one refinement class.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAIR = HERE.parent / "out"
ABOVE = ROOT / "research" / "CHECK-ABOVE-20261203-001" / "out"
DERIVATIVE_SUFFIXES = ("_dead.json", "_core.json", "_margin.json", "_cadence.json")
P6 = tuple(sorted((i, i + 3, 6 + (i + step) % 3) for i in range(3) for step in (0, 1)))
BITS = tuple(product((0, 1), repeat=3))
UPPER_STATES = tuple(
    state
    for state in product((0, 1), repeat=9)
    if state[0] == 0 and all(0 < sum(state[i] for i in knot) < 3 for knot in P6)
)


def load_json(path, inputs):
    content = path.read_bytes()
    inputs[str(path.relative_to(ROOT))] = sha256(content).hexdigest()
    return json.loads(content)


def knot_list(value, width):
    knots = tuple(tuple(sorted(row)) for row in value)
    assert len(set(knots)) == len(knots)
    assert all(len(knot) == 3 and tuple(x // width for x in knot) == (0, 1, 2) for knot in knots)
    return knots


def put_table(clauses, inputs, output, fn):
    for bits in BITS:
        denied = [-var if bit else var for var, bit in zip(inputs, bits)]
        clauses.append(denied + [output if fn(bits) else -output])


def raw_clauses(knots):
    # Declare every distinction for projection queries, even those held by no knot.
    yield [27, -27]
    for knot in knots:
        yield [x + 1 for x in knot]
        yield [-x - 1 for x in knot]


def first_unlisted_relation(knots):
    """Only the all-equal word on a triple taking one member per group can be missing.

    Opposite constants on two groups leave the third group free. This extends
    each word involving at most two groups, since one represented group has
    at most one fixed member when two groups are involved. The group constants
    themselves realize all six nonconstant words on each mixed triple. Global
    complementation reduces the remaining two words to the all-zero case.
    """
    listed = set(knots)
    with Solver(name="maplesat", bootstrap_with=raw_clauses(knots)) as solver:
        assert solver.solve()
        for triple in product(range(9), range(9, 18), range(18, 27)):
            if triple not in listed and not solver.solve(assumptions=[-x - 1 for x in triple]):
                return triple
    return None


def read_layer(knots):
    clauses = []
    blocks = list(range(28, 37))
    top = list(range(37, 40))
    for i, block in enumerate(blocks):
        put_table(clauses, range(3 * i + 1, 3 * i + 4), block, lambda bits: sum(bits) >= 2)
    for i, group in enumerate(top):
        put_table(clauses, blocks[3 * i : 3 * i + 3], group, lambda bits: sum(bits) >= 2)

    violations = list(range(40, 40 + len(knots)))
    for knot, violation in zip(knots, violations):
        put_table(clauses, [x + 1 for x in knot], violation, lambda bits: sum(bits) in (0, 3))
    full = [-x for x in violations]
    zeros = [-x for x in top]
    with Solver(bootstrap_with=clauses) as solver:
        assert solver.solve(assumptions=full)
        top_bound = not solver.solve(assumptions=full + zeros)
        crossings = sum(
            not solver.solve(assumptions=full + [-blocks[x] for x in crossing]) for crossing in P6
        )
        needed = None
        if top_bound:
            # Every witness after a single deletion must break the deleted knot.
            needed = sum(
                solver.solve(assumptions=full[:i] + [v] + full[i + 1 :] + zeros)
                for i, v in enumerate(violations)
            )
        missing = 2 * sum(
            not solver.solve(assumptions=full + [var if value else -var for var, value in zip(blocks, state)])
            for state in UPPER_STATES
        )

    return {
        "knots": len(knots),
        "top bound": top_bound,
        "crossings bound": crossings,
        "knots needed at the top": needed,
        "strict": top_bound and needed == len(knots) and crossings == len(P6),
        "gate": first_unlisted_relation(knots) is None,
        "off the crossings": sum(tuple(x // 3 for x in knot) not in P6 for knot in knots),
        "states of P6 lost": missing,
    }


def substitute(upper):
    return tuple(sorted(tuple(3 * x + (lower[i] % 3) for i, x in enumerate(knot))
                        for knot in upper for lower in P6))


def membership(knots):
    sizes = (27, 9, 3, len(P6), len(knots))
    kinds = tuple(kind for kind, size in enumerate(sizes) for _ in range(size))
    links = [set() for _ in kinds]

    def attach(left, right):
        links[left].add(right)
        links[right].add(left)

    for member in range(27):
        attach(member, 27 + member // 3)
    for block in range(9):
        attach(27 + block, 36 + block // 3)
    for crossing_id, crossing in enumerate(P6, 39):
        for block in crossing:
            attach(crossing_id, 27 + block)
    for knot_id, knot in enumerate(knots, 39 + len(P6)):
        for member in knot:
            attach(knot_id, member)
    return links, kinds


def refine(link_lists, color_lists):
    """Exact equality of signatures, using the same palette for every input."""
    while True:
        palette = {}
        new = []
        for links, colors in zip(link_lists, color_lists):
            signatures = [(colors[i], tuple(sorted(colors[j] for j in js))) for i, js in enumerate(links)]
            new.append(tuple(palette.setdefault(sig, len(palette)) for sig in signatures))
        if len(palette) == len({c for colors in color_lists for c in colors}):
            return new
        color_lists = new


def color_groups(colors):
    group = defaultdict(list)
    for i, color in enumerate(colors):
        group[color].append(i)
    return group


def compatible(left, right, left_colors, right_colors):
    left_colors, right_colors = refine([left, right], [left_colors, right_colors])
    a, b = color_groups(left_colors), color_groups(right_colors)
    if a.keys() != b.keys() or any(len(a[c]) != len(b[c]) for c in a):
        return False
    ambiguous = [color for color in a if len(a[color]) > 1]
    if not ambiguous:
        mapping = {a[color][0]: b[color][0] for color in a}
        return all({mapping[j] for j in links} == right[mapping[i]] for i, links in enumerate(left))

    color = min(ambiguous, key=lambda c: len(a[c]))
    fresh = max(a) + 1
    first = a[color][0]
    ls = left_colors[:first] + (fresh,) + left_colors[first + 1 :]
    return any(
        compatible(left, right, ls, right_colors[:j] + (fresh,) + right_colors[j + 1 :]) for j in b[color]
    )


def classes(stages):
    names = list(stages)
    links, initial = zip(*(membership(stages[name]) for name in names))
    colors = refine(links, initial)
    buckets = defaultdict(list)
    for i, color in enumerate(colors):
        buckets[tuple(sorted(Counter(color).items()))].append(i)
    groups = []
    tests = 0
    for members in buckets.values():
        representatives = []
        for index in members:
            for group in representatives:
                rep = group[0]
                tests += 1
                if compatible(links[index], links[rep], colors[index], colors[rep]):
                    group.append(index)
                    break
            else:
                representatives.append([index])
        groups.extend([[names[i] for i in group] for group in representatives])
    return groups, {"refinement classes": len(buckets), "exact pair tests": tests}


def comparison_controls(plain):
    def renamed(x):
        group, offset = divmod(x, 9)
        slot, member = divmod(offset, 3)
        return 9 * (1, 0, 2)[group] + 3 * ((slot + 1) % 3) + (member + slot + 1) % 3

    alternative = tuple(tuple(sorted(map(renamed, knot))) for knot in reversed(plain))
    mutant = tuple(sorted((plain[0][0], plain[0][1] + 3, plain[0][2])))
    assert tuple(x // 3 for x in mutant) not in P6 and mutant not in plain
    swapped = {"plain": plain, "renamed": alternative, "changed crossing blocks": (mutant,) + plain[1:]}
    partition, _ = classes(swapped)
    assert normalized(partition) == normalized([["plain", "renamed"], ["changed crossing blocks"]])

    removed = read_layer(plain[1:])
    assert not removed["top bound"] and not removed["strict"] and removed["crossings bound"] == 5
    gate_failure = first_unlisted_relation(((0, 9, 19), (0, 10, 18), (1, 9, 18), (1, 10, 19)))
    assert gate_failure == (0, 9, 18)
    return {
        "permuted groups, blocks, members and knot order": partition,
        "plain substitution with one knot removed": removed,
        "unlisted relation detected in four-knot control": gate_failure,
    }


def normalized(groups):
    return sorted(sorted(group) for group in groups)


def restrict(groups, labels):
    return normalized(remaining for group in groups if (remaining := set(group) & labels))


def partition_summary(groups):
    return {
        "layers": sum(map(len, groups)),
        "classes": len(groups),
        "repeated classes": [group for group in groups if len(group) > 1],
    }


def expected_profile(row, pair):
    profile = dict(row)
    if pair:
        profile["crossings bound"] = profile["crossings bound"]["1"]
        profile["states of P6 lost"] = profile.pop("states of the layer above lost")
    else:
        profile["states of P6 lost"] = profile.pop("states of P6 not realised")
    return profile


def replay_file(path, inputs, pair, limit, stages, strict, differences):
    data = load_json(path, inputs)
    rows = data["rows"]
    if pair:
        assert data["argv"][:2] == ["2", "P6"] and tuple(sorted(knot_list(data["layers"]["1"], 3))) == P6
        assert len(rows) == int(data["argv"][7])
    assert len({row["run"] for row in rows}) == len(rows)

    def selected(row):
        finished = row["finished"] if pair else row["stop"] in ("finished", "bound")
        assert finished == ("thinned list" in row) == ("thinned" in row)
        return finished

    terminal = [row for row in rows if selected(row)]
    sample = rows if pair else terminal
    if limit:
        sample = sample[:limit]
        if terminal and terminal[0] not in sample:
            sample = sample + terminal[:1]
    counts = Counter()
    for row in sample:
        finished = selected(row)
        label = f"{'PG' if pair else 'CA'}:{path.name}#{row['run']}"
        for phase, list_key in (("grown", "knots list"), ("thinned", "thinned list")):
            if phase == "thinned" and not finished:
                continue
            knots = knot_list(row[list_key], 9)
            if phase == "thinned":
                assert set(knots) <= {tuple(sorted(knot)) for knot in row["knots list"]}
            observed = read_layer(knots)
            expected = expected_profile(row[phase], pair)
            diff = {key: [expected[key], value] for key, value in observed.items() if expected[key] != value}
            if diff:
                differences.append({"row": label, "phase": phase, "stored and observed": diff})
            counts[f"{phase} profiles checked"] += 1
            if observed["strict"]:
                counts[f"{phase} strict"] += 1
            if not observed["gate"]:
                counts[f"{phase} gate failures"] += 1
            if observed["states of P6 lost"]:
                counts[f"{phase} profiles losing P6 states"] += 1
                if phase == "grown" and finished:
                    counts["finished grown profiles losing P6 states"] += 1
            if phase == "grown" and not finished and observed["crossings bound"] == len(P6):
                counts["unfinished grown profiles binding all crossings"] += 1
            if phase == "thinned":
                stages[label] = knots
                if observed["strict"]:
                    strict.add(label)

    return {"rows saved": len(rows), "finished or bound": len(terminal),
            "stop values": dict(Counter(str(row["finished"] if pair else row["stop"]) for row in rows)),
            **dict(counts)}


def main(smoke):
    inputs = {}
    differences = []
    plain = substitute(P6)
    controls = comparison_controls(plain)
    stages = {"P6^2": plain}
    strict = set()
    runs = {}
    assert len(plain) == 36 and len(UPPER_STATES) * 2 == 126
    plain_profile = read_layer(plain)
    assert plain_profile["strict"] and plain_profile["gate"] and not plain_profile["states of P6 lost"]
    pair_files = sorted(PAIR.glob("h2_*.json"))
    above_outputs = sorted(ABOVE.glob("grow_*.json"))
    derivatives = [path.name for path in above_outputs if path.name.endswith(DERIVATIVE_SUFFIXES)]
    above_files = [path for path in above_outputs if path.name not in derivatives]
    for files, pair in ((pair_files, True), (above_files, False)):
        for file in files:
            runs[str(file.relative_to(ROOT))] = replay_file(
                file, inputs, pair, 1 if smoke else None, stages, strict, differences
            )

    full_groups, search = classes(stages)
    pair_all = {label for label in stages if label.startswith("PG:")}
    above_all = {label for label in stages if label.startswith("CA:")}
    pair_strict = pair_all & strict
    above_strict = above_all & strict
    pair_official = restrict(full_groups, pair_strict)
    above_official = restrict(full_groups, above_strict)
    joint_official = restrict(full_groups, strict | {"P6^2"})
    partition = {
        "pair growth, strict": partition_summary(pair_official),
        "check from above, strict": partition_summary(above_official),
        "both strict samples and the written substitution": partition_summary(joint_official),
        "pair growth, all thinnings": partition_summary(restrict(full_groups, pair_all)),
        "all pair growth thinnings, strict check from above, and the written substitution": partition_summary(
            restrict(full_groups, pair_all | above_strict | {"P6^2"})
        ),
        "all thinnings and the written substitution": partition_summary(normalized(full_groups)),
    }

    if not smoke:
        joint_saved = load_json(PAIR / "iso_with_check_above.json", inputs)
        pair_saved = load_json(PAIR / "iso_h2.json", inputs)
        above_saved = load_json(ABOVE / "iso.json", inputs)
        partition["agrees with the saved partitions"] = {
            "pair growth": normalized([label.replace("PG:", "out/", 1) for label in group]
                                      for group in pair_official) == normalized(pair_saved["classes"]),
            "check from above": normalized([label.removeprefix("CA:").replace(".json#", "#", 1)
                                            for label in group] for group in above_official)
            == normalized(above_saved["classes"]),
            "combined": normalized(joint_official) == normalized(joint_saved["classes"]),
        }

    output = {
        "counts by file": runs,
        "profile disagreements": differences,
        "structural classes": partition,
        "class search": search,
        "comparison controls": controls,
        "reconstructed substitution": {"knots": plain, "reading": plain_profile},
        "coverage": {
            "pair growth": "Every saved height-two growth row and its thinning where one exists.",
            "check from above": "Terminal grown and thinned rows of the original, current, top-level growth files.",
            "excluded derived files": derivatives,
            "excluded populations": ["Superseded batches of check from above", "Alternative thinnings of the same run",
                                     "Supplied comparators other than the written substitution",
                                     "Other earlier growth and supplied samples"],
            "equivalence": "A distinction permutation preserving blocks, the group partition and P6 crossings, "
                           "and carrying one unordered knot set to the other.",
            "not run": ["Proposal histories and retries", "A census of every possible height-two layer"],
        },
        "input sha256": inputs,
    }
    print(json.dumps({"files": len(runs), "profile disagreements": differences, "classes": partition,
                      "search": search}, indent=2))
    if not smoke:
        (HERE / "height_two.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Read at most one saved row per file and a terminal row.")
    main(parser.parse_args().smoke)
