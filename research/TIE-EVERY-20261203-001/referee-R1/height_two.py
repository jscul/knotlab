"""Recount the height-two parts and check the search in rules.reach.

Run from the repository root with a 2 GiB address-space limit and both
OMP_NUM_THREADS and OPENBLAS_NUM_THREADS set to 1, using .venv/bin/python -B.
Use --pilot to time a prefix before the census. Use --all-reach to replay the
generalised search on every part as well as the independent exact census.
"""

import argparse
import json
import resource
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from construction import combine, p6, s2


HERE = Path(__file__).resolve().parent
HELD = HERE.parents[1] / "HELD-TIE-20261203-001"
CAP = 200_000
COPY_ORDER = tuple((i, 3 + i, 6 + (i + step) % 3) for step in (0, 1) for i in range(3))


def read_json(path):
    return json.loads(path.read_text())


def bit_mask(positions):
    result = 0
    for i in positions:
        result |= 1 << i
    return result


def distinctions(knots):
    return {x for k in knots for x in k}


def clauses(knots):
    return [[sign * (x + 1) for x in k] for k in knots for sign in (1, -1)]


def word(model):
    return bit_mask(x - 1 for x in model if x > 0)


def allows(knot_mask, state):
    return (state & knot_mask) not in (0, knot_mask)


def choices(group_masks):
    unions = [0]
    for mask in group_masks:
        unions += [prior | mask for prior in unions]
    return unions


def selected(items, selection):
    return [item for i, item in enumerate(items) if selection >> i & 1]


def make_family(knots):
    assert set(COPY_ORDER) == set(p6())
    groups = {p: [] for p in COPY_ORDER}
    joining = []
    for i, knot in enumerate(knots):
        grouping = tuple(x // 3 for x in knot)
        if grouping in groups:
            groups[grouping].append(i)
        else:
            joining.append(i)
    copies = list(groups.values())
    assert tuple(map(len, copies)) == (5, 5, 5, 7, 7, 7)
    assert len(joining) == 12 and len(knots) == len(set(knots)) == 48
    return copies, joining


def deletion_states(knots, knot_masks):
    """For each omitted knot, find and verify a state breaking just that knot."""
    states = []
    for i, knot in enumerate(knots):
        remainder = knots[:i] + knots[i + 1:]
        with Solver(name="g4", bootstrap_with=clauses(remainder)) as solver:
            assert solver.solve(assumptions=[-1 - x for x in knot])
            state = word(solver.get_model())
        assert state & knot_masks[i] == 0
        assert [j for j, mask in enumerate(knot_masks) if not allows(mask, state)] == [i]
        states.append(state)
    return states


def explicit_shared_words(part, rest):
    """Try shared assignments directly, by fixing every shared distinction.

    Fixing the first shared value at zero suffices by complement symmetry.
    A word that the part admits and the rest rejects is exactly a restriction.
    Retain a full table when no such word exists.
    """
    shared = sorted(distinctions(part) & distinctions(rest))
    counts = dict.fromkeys(("both", "part only", "rest only", "neither"), 0)
    leading_zero = (0,) if shared else ()
    multiplier = 2 if shared else 1
    with Solver(name="g4", bootstrap_with=clauses(part)) as left:
        with Solver(name="g4", bootstrap_with=clauses(rest)) as right:
            for suffix in product((0, 1), repeat=len(shared) - len(leading_zero)):
                fixed = [x + 1 if bit else -x - 1 for x, bit in zip(shared, leading_zero + suffix)]
                in_part = left.solve(assumptions=fixed)
                in_rest = right.solve(assumptions=fixed)
                if in_part and not in_rest:
                    witness = word(left.get_model()) & bit_mask(distinctions(part))
                    assert all(allows(bit_mask(k), witness) for k in part)
                    assert all(bool(witness & (1 << x)) == (lit > 0)
                               for x, lit in zip(shared, fixed))
                    return True, shared, None, witness
                category = ("both" if in_rest else "part only") if in_part else (
                    "rest only" if in_rest else "neither"
                )
                counts[category] += multiplier
    assert sum(counts.values()) == 1 << len(shared)
    return False, shared, counts, None


def all_knots_settled(right_masks, state, given):
    fixed_zero, fixed_one = given & ~state, given & state
    return all(k & fixed_zero and k & fixed_one for k in right_masks)


def generalised_search(part, rest, counts, redundant=None):
    """Reconstruct rules.reach using its per-knot retention rule.

    Check each blocked set separately. The chosen right-private assignment
    together with the retained shared values must show both values in every
    right knot. Its restriction to the shared distinctions must agree with
    the current candidate, so the blocked set also removes that candidate.
    """
    part_names, rest_names = distinctions(part), distinctions(rest)
    shared = sorted(part_names & rest_names)
    private = bit_mask(rest_names - part_names)
    right_masks = [bit_mask(k) for k in rest]
    with Solver(name="g4", bootstrap_with=clauses(part)) as left:
        with Solver(name="g4", bootstrap_with=clauses(rest)) as right:
            for iteration in range(1, CAP + 2):
                if not left.solve():
                    return False, iteration - 1
                if iteration > CAP:
                    return None, iteration
                first = left.get_model()
                fixed = [first[x] for x in shared]
                assert all(abs(lit) == x + 1 for x, lit in zip(shared, fixed))
                if not right.solve(assumptions=fixed):
                    counts["witnesses found"] += 1
                    return True, iteration
                second = right.get_model()
                assert all(abs(second[x]) == x + 1 for x in rest_names)
                state = word(second)
                hold = 0
                for knot, knot_mask in zip(rest, right_masks):
                    retained_here = knot_mask & private
                    for x in knot:
                        if state & retained_here and ~state & retained_here:
                            break
                        if retained_here >> x & 1:
                            continue
                        member = 1 << x
                        same_value = state if state & member else ~state
                        if not retained_here & same_value:
                            hold |= member
                            retained_here |= member
                assert not (hold & private)
                assert all(bool(state >> x & 1) == (lit > 0) for x, lit in zip(shared, fixed))
                assert all_knots_settled(right_masks, state, private | hold)
                if redundant is not None and not redundant:
                    for x in shared:
                        bit = 1 << x
                        if hold & bit and all_knots_settled(right_masks, state, private | (hold ^ bit)):
                            redundant.update({"iteration": iteration, "rest state as an integer": state,
                                              "shared distinctions retained": [y for y in shared if hold >> y & 1],
                                              "shared distinction that can be dropped": x})
                            break
                counts["generalised blocks checked"] += 1
                counts["strictly fewer shared distinctions retained"] += hold.bit_count() < len(shared)
                left.add_clause([-literal for x, literal in zip(shared, fixed) if hold >> x & 1])
                if hold == 0:
                    counts["no shared distinctions retained"] += 1
                    return False, iteration


def outside_autarky(rest, part_names, right_masks):
    """Require one fixed assignment on private distinctions to work throughout."""
    minimum = min((k & ~part_names).bit_count() for k in right_masks)
    if minimum < 2:
        return False, minimum
    reduced = [tuple(x for x in k if not (part_names >> x & 1)) for k in rest]
    with Solver(name="g4", bootstrap_with=clauses(reduced)) as solver:
        return solver.solve(), minimum


def compare_saved(knots, copies, joining, unrestricted, counts, verdicts):
    prior = read_json(HELD / "referee-R1/parts_counts.json")
    assert prior["copy bit order (group names at height one)"] == list(map(list, COPY_ORDER))
    prior = prior["all joining placements with a nonempty proper union of the six copies"]
    earlier_rows = {(r["copy mask"], r["joining mask"]): r
                    for r in prior["unrestricted directed parts"]}
    new_rows = {(r["copy mask"], r["joining mask"]): r for r in unrestricted}
    compared_fields = ("knots", "all shared words")
    assert prior["joining bit order"] == [list(knots[i]) for i in joining]
    differences = set(earlier_rows) ^ set(new_rows)
    differences.update(key for key in set(earlier_rows) & set(new_rows)
                       if any(earlier_rows[key][f] != new_rows[key][f] for f in compared_fields))

    raw_unions = []
    for filename, section, join_choice in (
        ("replay.json", "unions of copies (joining knots in the rest)", 0),
        ("nextheight.json", "unions of copies with the joining knots", (1 << len(joining)) - 1),
    ):
        rows = read_json(HELD / "out" / filename)[section]
        seen = set()
        mismatches = []
        for row in rows:
            ci = bit_mask(COPY_ORDER.index(tuple(parent)) for parent in row["copies"])
            opposite = ((1 << len(copies)) - 1) ^ ci
            reverse_joins = (1 << len(joining)) - 1 - join_choice
            seen.add(ci)
            if (row["rest reaches it"] != verdicts[ci, join_choice]
                    or row["it reaches the rest"] != verdicts[opposite, reverse_joins]):
                mismatches.append(ci)
        assert seen == set(range(1, (1 << len(copies)) - 1)) and len(rows) == len(seen)
        raw_unions.append({"file": filename, "directions checked": 2 * len(rows),
                           "mismatching copy masks": sorted(mismatches)})

    starting = read_json(HERE.parent / "out/height3.json")
    original_count = starting["height-2 parts never restricted (outside autarky), of 253,952"]
    control = starting["rows"][0]
    labels = control["parts the rest never restricts"] + control["parts undecided"]
    return {
        "HELD-TIE referee census": {"counts agree": prior["counts of directed parts"] == counts,
                                    "mismatching unrestricted rows": sorted(differences)},
        "HELD-TIE original whole-copy unions": raw_unions,
        "height3.py outside-autarky count": original_count,
        "height3.py Q parts separately named and marked undecided": [
            label for label in control["parts undecided"] if label.startswith("Q_")],
        "height3.py additional named parts from its height-two screen": [
            label for label in labels if label.startswith("part ")],
    }


def substitution_check(knots, copies, joining, unrestricted):
    """Check the parts the original height-three control omitted or left undecided."""
    started = perf_counter()
    children = [[combine(k, w, 2, 1) for w in p6()] for k in knots]
    stats = Counter()
    checked = []
    for row in unrestricted:
        ci, ji = row["copy mask"], row["joining mask"]
        parents = {i for copy in selected(copies, ci) for i in copy} | set(selected(joining, ji))
        part = [k for i in sorted(parents) for k in children[i]]
        rest = [k for i in range(len(knots)) if i not in parents for k in children[i]]
        restricted, iterations = generalised_search(part, rest, stats)
        checked.append({"copy mask": ci, "joining mask": ji, "height-three knots": len(part),
                        "restricted": restricted, "iterations": iterations})
    return {"parts checked": checked, "seconds": round(perf_counter() - started, 6), **stats}


def census(pilot, all_reach):
    start = perf_counter()
    knots = s2()
    copies, joining = make_family(knots)
    knot_masks = [bit_mask(k) for k in knots]
    deletion = deletion_states(knots, knot_masks)
    copy_choices = choices([bit_mask(copy) for copy in copies])
    join_choices = choices([1 << i for i in joining])
    copy_names = choices([bit_mask(x for i in copy for x in knots[i]) for copy in copies])
    join_names = choices([knot_masks[i] for i in joining])
    full = (1 << len(knots)) - 1

    reach = Counter()
    reach_time = 0.0
    mismatches = []
    redundant = {}
    counts = Counter()
    counts_by_copy = {}
    minimum_private = Counter()
    outside_count = 0
    verdicts = {}
    unrestricted = []
    explicit_witnesses = []
    induced = {}
    mask_indices = sorted((1, 9, 21, 31, 57, 62)) if pilot else range(1, len(copy_choices) - 1)
    for ci in mask_indices:
        copy_totals = Counter()
        join_indices = range(len(join_choices)) if not pilot or ci == 1 else range(0, len(join_choices), 16)
        for ji in join_indices:
            selection = copy_choices[ci] | join_choices[ji]
            names = copy_names[ci] | join_names[ji]
            if names not in induced:
                induced[names] = bit_mask(i for i, m in enumerate(knot_masks) if m & names == m)
            missing = induced[names] & ~selection

            if missing:
                restricted = True
                why = "restricted by a missing knot on the part's distinctions"
                # All candidate states include the omitted knot's distinctions.
                # Its verified deletion state therefore witnesses restriction.
                minimum_private[0] += 1
            else:
                part = selected(knots, selection)
                rest = selected(knots, full ^ selection)
                candidate, minimum = outside_autarky(rest, names, selected(knot_masks, full ^ selection))
                minimum_private[minimum] += 1
                outside_count += candidate
                restricted, shared, table, witness = explicit_shared_words(part, rest)
                why = "restricted, induced on its distinctions" if restricted else "unrestricted"
                if restricted:
                    explicit_witnesses.append({"copy mask": ci, "joining mask": ji,
                                               "state on the part as a 27-bit integer": witness})
                else:
                    unrestricted.append({"copy mask": ci, "joining mask": ji, "knots": len(part),
                                         "joining knots": selected(knots, join_choices[ji]),
                                         "all shared words": {"shared": shared, **table},
                                         "outside autarky": candidate,
                                         "example rest knot with fewer than two private distinctions":
                                             next((k for k in rest if (bit_mask(k) & ~names).bit_count() < 2), None)})

            verdicts[ci, ji] = restricted
            copy_totals[why] += 1
            if pilot or all_reach or not missing or ji in (0, len(join_choices) - 1) or ji % 127 == 0:
                part = selected(knots, selection)
                rest = selected(knots, full ^ selection)
                before_reach = perf_counter()
                already_found = bool(redundant)
                observed, iterations = generalised_search(part, rest, reach, redundant)
                if not already_found and redundant:
                    redundant.update({"copy mask": ci, "joining mask": ji})
                reach_time += perf_counter() - before_reach
                reach["parts checked"] += 1
                reach["induced parts checked" if not missing else "parts with missing knots checked"] += 1
                reach["maximum iterations for a part"] = max(reach["maximum iterations for a part"], iterations)
                reach["undecided"] += observed is None
                if observed != restricted:
                    mismatches.append({"copy mask": ci, "joining mask": ji, "census restriction": restricted,
                                       "generalised search restriction": observed, "iterations": iterations})
        counts.update(copy_totals)
        counts_by_copy[ci] = dict(copy_totals)

    summary = {
        "parts classified": sum(counts.values()),
        "counts of directed parts": dict(counts),
        "minimum number of private distinctions over the rest's knots": dict(minimum_private),
        "outside autarkies": outside_count,
        "generalised search": {**reach, "mismatches with independent census": mismatches,
                               "seconds": round(reach_time, 6)},
        "census seconds": round(perf_counter() - start, 6),
        "peak resident KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    if pilot:
        return {**summary, "copy masks in pilot": mask_indices,
                "per-copy tested placements": {k: sum(v.values()) for k, v in counts_by_copy.items()},
                "height-three substitution descendants of unrestricted parts": substitution_check(
                    knots, copies, joining, unrestricted)}
    return {
        "scope": "Every nonempty proper union of the six whole copies, plus any subset of the twelve joining knots.",
        "restriction": "A state on the part's distinctions satisfies the part and has no extension to the whole stage.",
        "method": "Verify each single-knot deletion witness. Reject a part missing a knot on its own distinctions by that witness. For every other part, test shared assignments directly, using complement symmetry. The one-way generalised search is a separate check.",
        **summary,
        "copy bit order": COPY_ORDER,
        "joining bit order": [knots[i] for i in joining],
        "knots in deletion-witness order": knots,
        "deletion witnesses as 27-bit integers": deletion,
        "counts by copy mask": counts_by_copy,
        "unrestricted parts": unrestricted,
        "unrestricted sizes": dict(sorted(Counter(r["knots"] for r in unrestricted).items())),
        "restricted parts checked by shared assignments": explicit_witnesses,
        "example of a redundant retained shared distinction": redundant,
        "saved comparisons": compare_saved(knots, copies, joining, unrestricted, counts, verdicts),
        "height-three substitution descendants of the unrestricted parts": substitution_check(
            knots, copies, joining, unrestricted),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--all-reach", action="store_true")
    args = parser.parse_args()
    result = census(args.pilot, args.all_reach)
    if args.pilot:
        print(json.dumps(result, indent=2))
    else:
        (HERE / "height_two_counts.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: result[k] for k in ("parts classified", "counts of directed parts",
                                                 "generalised search", "census seconds", "peak resident KiB")}))


if __name__ == "__main__":
    main()
