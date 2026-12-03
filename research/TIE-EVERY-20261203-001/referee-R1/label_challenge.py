"""Challenge rule A by relabelling only the seven-knot cover.

Adding one mod three to all three last slots preserves every first cover
and commutes with the majority readings. It maps a placement with any
labelling to that same placement with the shifted labelling. This action
has three distinct labels in every class: it has no fixed knot, so a set
of seven knots cannot be invariant. No permutation of the upper stage is
needed for this reduction.

For placements, adding one mod three to the first slot in every group
preserves the two upper crossing lists and the first-versus-seven cover
choice at the permuted upper knot. It leaves the last slots untouched.
The two rotations therefore preserve each of the readings independently.
"""

import argparse
import json
import resource
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from construction import build, combine, p6, seven, triple
from read_stages import add_majority, add_not_all_equal, gate, shared_pair_pieces, strictness


HERE = Path(__file__).resolve().parent
SLOTS = (0, 1, 2)
ORDERS = tuple(permutations(SLOTS))
ORIGINAL = tuple(sorted(seven()))


def shift_label(cover, shift):
    return tuple(sorted(triple(((member + shift) % 3 for member in knot), 3) for knot in cover))


def canonical_label(cover):
    return min(shift_label(cover, shift) for shift in SLOTS)


def label_representatives():
    fixed_roles = set()
    covers = set()
    for roles in ORDERS:
        for maps in product(ORDERS, repeat=3):
            cover = tuple(sorted(triple((maps[old][knot[old] % 3] for old in roles), 3) for knot in ORIGINAL))
            covers.add(cover)
            if roles == SLOTS:
                fixed_roles.add(cover)

    fixed = {canonical_label(cover) for cover in fixed_roles}
    all_reps = {canonical_label(cover) for cover in covers}
    if len(covers) != 3 * len(all_reps) or len(fixed_roles) != 3 * len(fixed):
        raise ValueError("Unexpected size of a last-slot rotation class")
    first = canonical_label(ORIGINAL)
    labels = [(ORIGINAL, True)]
    labels += [(cover, True) for cover in sorted(fixed - {first})]
    labels += [(cover, False) for cover in sorted(all_reps - fixed)]
    inventory = {
        "permutations": len(ORDERS) ** 4,
        "role-fixed permutations": len(ORDERS) ** 3,
        "distinct labels": len(covers),
        "distinct role-fixed labels": len(fixed_roles),
        "rotation classes": len(all_reps),
        "role-fixed rotation classes": len(fixed),
    }
    return labels, inventory


def shift_placement(knot, width, shift):
    block_size = width // 3
    return tuple(
        width * group + block_size * (((member % width) // block_size + shift) % 3) + member % block_size
        for group, member in enumerate(knot)
    )


def rank_placements(crossings):
    rows = json.loads((HERE / "stage_counts.json").read_text())["rows"]
    prior = {tuple(row["special"]): row["knots needed"] for row in rows if row["stage"] == "A"}
    if prior.keys() != set(crossings[2]):
        raise ValueError("The original counts and rebuilt placements differ in coverage")
    for level in (1, 2):
        knots = set(crossings[level])
        if {shift_placement(knot, 3**level, 1) for knot in knots} != knots:
            raise ValueError("The upper crossing list is not invariant under first-slot rotation")

    representatives = []
    for knot, needed in prior.items():
        equivalent = sorted(shift_placement(knot, 9, shift) for shift in SLOTS)
        if len(set(equivalent)) != 3 or any(prior[member] != needed for member in equivalent):
            raise ValueError("Unequal original results in a first-slot rotation class")
        if knot == equivalent[0]:
            representatives.append((knot, needed, equivalent))
    return sorted(representatives, key=lambda row: (-row[1], row[0]))


def top_clauses(knots, height):
    distinct = 3 ** (height + 1)
    clauses = []
    level = list(range(1, distinct + 1))
    next_variable = distinct + 1
    while len(level) > 3:
        parent = []
        for start in range(0, len(level), 3):
            add_majority(clauses, level[start : start + 3], next_variable)
            parent.append(next_variable)
            next_variable += 1
        level = parent
    selectors = list(range(next_variable, next_variable + len(knots)))
    for knot, selector in zip(knots, selectors):
        add_not_all_equal(clauses, [member + 1 for member in knot], guard=(-selector,))
    return clauses, selectors, [-reading for reading in level]


def screen(solver, knots, active, top):
    """Find one spare knot or certify the top's binding needs every knot."""
    if solver.solve(assumptions=active + top):
        return {"top bound": False, "deletions tested": 0, "spare knot": None}
    core = set(solver.get_core() or ())
    present = [i for i, selector in enumerate(active) if selector > 0]
    # A present selector omitted from an unsatisfiable core is the cheapest
    # candidate for a spare knot. Check the deletion explicitly in all cases.
    order = sorted(present, key=lambda i: active[i] in core)
    for count, i in enumerate(order, 1):
        active[i] = -active[i]
        spare = not solver.solve(assumptions=active + top)
        active[i] = -active[i]
        if spare:
            return {"top bound": True, "deletions tested": count, "spare knot": knots[i]}
    return {"top bound": True, "deletions tested": len(order), "spare knot": None}


def check_placement(special, labels, substitution, height, crossings):
    start = perf_counter()
    fixed = set(substitution) - {combine(special, child, 2, 1) for child in p6()}
    universe = sorted(fixed | {combine(special, triple(slots, 3), 2, 1) for slots in product(SLOTS, repeat=3)})
    clauses, selectors, top = top_clauses(universe, height)
    rows = []
    witness = None
    with Solver(name="m22", bootstrap_with=clauses) as solver:
        for cover, role_fixed in labels:
            row_start = perf_counter()
            chosen = fixed | {combine(special, child, 2, 1) for child in cover}
            active = [selector if knot in chosen else -selector for knot, selector in zip(universe, selectors)]
            row = {
                "label": ["".join(str(member % 3) for member in knot) for knot in cover],
                "role-fixed class": role_fixed,
                **screen(solver, universe, active, top),
            }
            if row["top bound"] and row["spare knot"] is None:
                knots = sorted(chosen)
                reread = strictness(knots, height, crossings, False)
                if not (reread["top bound"] and reread["knots needed"] == len(knots)):
                    raise ValueError("The fresh solver disagrees with the top-deletion screen")
                row["full reading"] = {
                    **reread,
                    **gate(knots, 3**height, False),
                    "shared-pair piece sizes": shared_pair_pieces(knots),
                }
                verified = row["full reading"]
                if verified["strict"] and verified["gate"] and len(verified["shared-pair piece sizes"]) == 1:
                    witness = {"placement": special, "row": row}
            row["seconds"] = round(perf_counter() - row_start, 6)
            rows.append(row)
            if witness:
                break
    return rows, witness, round(perf_counter() - start, 6)


def pilot_labels(labels):
    separated = [[item for item in labels if item[1] == fixed] for fixed in (True, False)]
    return [choices[i * (len(choices) - 1) // 5] for choices in separated for i in range(6)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    bounds = parser.add_mutually_exclusive_group(required=True)
    bounds.add_argument("--pilot", action="store_true", help="time both types of labels at two placements")
    bounds.add_argument("--limit", type=int, help="test this prefix of the ordered placement and label classes")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    start = perf_counter()
    substitution, height, crossings = build("sub3")
    original = build("A", sorted(crossings[2]).index((1, 10, 21)))[0]
    fixed = set(substitution) - {combine((1, 10, 21), child, 2, 1) for child in p6()}
    if set(original) != fixed | {combine((1, 10, 21), child, 2, 1) for child in ORIGINAL}:
        raise ValueError("The alternate-label builder disagrees on the original label")
    labels, inventory = label_representatives()
    placements = rank_placements(crossings)
    budget = args.limit
    tried = []
    witness = None
    for special, original_needed, equivalent in placements[:2] if args.pilot else placements:
        selected = pilot_labels(labels) if args.pilot else labels[:budget]
        rows, witness, seconds = check_placement(special, selected, substitution, height, crossings)
        tried.append({
            "placement": special,
            "equivalent placements": equivalent,
            "knots needed with original label": original_needed,
            "label classes tested": len(rows),
            "label classes omitted": len(labels) - len(rows),
            "seconds": seconds,
            "rows": rows,
        })
        if budget is not None:
            budget -= len(rows)
        if witness or budget == 0:
            break

    count_by_type = Counter(row["role-fixed class"] for trial in tried for row in trial["rows"])
    tested = sum(count_by_type.values())
    eligible = len(placements) * len(labels)
    result = {
        "pilot": args.pilot,
        "case limit": args.limit,
        "within each placement": inventory,
        "placement rotation classes": len(placements),
        "classes tested": tested,
        "role-fixed classes tested": count_by_type[True],
        "classes requiring changed roles tested": count_by_type[False],
        "classes omitted": eligible - tested,
        "top-bound cases with a spare knot": sum(
            row["top bound"] and row["spare knot"] is not None for trial in tried for row in trial["rows"]
        ),
        "fully reread cases": sum("full reading" in row for trial in tried for row in trial["rows"]),
        "witness": witness,
        "seconds": round(perf_counter() - start, 6),
        "peak RSS KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "placements": tried,
    }
    if not args.pilot or witness:
        (HERE / "label_counts.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        **{key: value for key, value in result.items() if key != "placements"},
        "placements": [{key: value for key, value in trial.items() if key != "rows"} for trial in tried],
    }, indent=2))


if __name__ == "__main__":
    main()
