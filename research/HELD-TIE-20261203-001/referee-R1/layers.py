"""Reconstruct the finite stages and read their allowed states independently."""

import argparse
import json
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

from pysat.solvers import Solver


P6_SLOTS = tuple((i, i, (i + shift) % 3) for shift in (0, 1) for i in range(3))
P6 = tuple(tuple(3 * g + s for g, s in enumerate(row)) for row in P6_SLOTS)
T7_SLOTS = ((0, 0, 0), (0, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 1), (2, 1, 2), (2, 2, 2))
RELABELLED_T7_SLOTS = (
    (0, 0, 1), (0, 1, 2), (0, 2, 1), (0, 2, 2), (1, 1, 0), (1, 1, 2), (2, 2, 2)
)
FOUNDER = (0, 9, 18)


def place_under(parent, slots):
    """With group offsets included, appending a base-three digit is 3v+s."""
    return tuple(3 * v + s for v, s in zip(parent, slots))


def parent_of(knot):
    return tuple(v // 3 for v in knot)


def joining(knot):
    """At height two, group 0 and group 1 belong to different pairs of copies."""
    a, b, _ = knot
    return a // 3 != (b - 9) // 3


def height2_pool():
    crossing_blocks = {place_under(crossing, digits)
                       for crossing in P6 for digits in product(range(3), repeat=3)}
    all_groups = product(range(9), range(9, 18), range(18, 27))
    return crossing_blocks | {knot for knot in all_groups if joining(knot)}


def build_height2(variant="tied"):
    if variant in ("plain", "localised", "localised_same_slot"):
        stage = {place_under(crossing, digits) for crossing in P6 for digits in P6_SLOTS}
        if variant != "plain":
            stage.remove((3, 12, 21))
            # The recorded local control uses slot 1 in group 0. Slot 0 is
            # the matched four-knot choice in the full tied construction.
            first = 1 if variant == "localised" else 0
            stage.update(product((first,), (13, 14), (22, 23)))
        return tuple(sorted(stage))
    if variant not in ("tied", "founder", "recorded_t7"):
        raise ValueError(f"unknown height-two stage {variant!r}")

    second_cover = T7_SLOTS if variant == "recorded_t7" else RELABELLED_T7_SLOTS
    stage = set()
    for i in range(3):
        diagonal, shifted = P6[i], P6[3 + i]
        stage.update(place_under(diagonal, digits) for digits in P6_SLOTS if digits != (0, 0, 0))
        stage.update(place_under(shifted, digits) for digits in second_cover)
        join_parents = ((i - 1) % 3, *diagonal[1:])
        stage.update(place_under(join_parents, digits) for digits in product((0,), (1, 2), (1, 2)))
    if variant == "founder":
        transposition = {0: 2, 2: 0, 9: 11, 11: 9}
        stage = {tuple(transposition.get(v, v) for v in knot) for knot in stage}
    return tuple(sorted(stage))


def build_height3(knots, method):
    if method == "write":
        return tuple(sorted(place_under(knot, digits) for knot in knots for digits in P6_SLOTS))
    if method != "copy":
        raise ValueError(f"unknown height-three construction {method!r}")
    cover_slots = defaultdict(list)
    for knot in knots:
        cover_slots[parent_of(knot)].append(tuple(v % 3 for v in knot))
    return tuple(sorted(place_under(knot, digits)
                        for knot in knots for digits in cover_slots[parent_of(knot)]))


def nae_clauses(knots):
    for knot in knots:
        yield tuple(v + 1 for v in knot)
        yield tuple(-(v + 1) for v in knot)


def gate(knots, width=27):
    """Exact registered faithfulness predicate on knots taking one distinction per group.

    Constant states on the three groups with both values present satisfy all knots.
    One group may also be arbitrary when the other two are constant and opposite.
    This supplies allowed states, every pair word, every word of a triple missing
    a group, and every mixed word of a triple meeting all groups. It remains to
    test the all-zero word of every unheld triple meeting all groups. Complement
    gives the all-one case. An unheld distinction cannot cause a missing word.
    """
    if width <= 0 or width % 3 != 0:
        raise ValueError("expected three equally sized groups")
    group_size = width // 3
    stage = set(map(tuple, knots))
    held = [set() for _ in range(3)]
    for knot in stage:
        if tuple(v // group_size for v in knot) != (0, 1, 2):
            raise ValueError("each knot must take one distinction from each group, in group order")
        for group, v in enumerate(knot):
            held[group].add(v)
    with Solver(bootstrap_with=list(nae_clauses(stage))) as solver:
        return all(solver.solve(assumptions=[-(v + 1) for v in knot])
                   for knot in product(*map(sorted, held)) if knot not in stage)


def components(knots, related_sets):
    related = {knot: set() for knot in knots}
    for family in related_sets:
        members = iter(family)
        first = next(members, None)
        for knot in members:
            related[first].add(knot)
            related[knot].add(first)
    remaining = set(related)
    groups = []
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        stack = [first]
        group = [first]
        while stack:
            new = related[stack.pop()] & remaining
            stack.extend(new)
            group.extend(new)
            remaining.difference_update(new)
        groups.append(tuple(sorted(group)))
    return tuple(sorted(groups, key=lambda group: (len(group), group)))


def pair_components(knots):
    holders = defaultdict(list)
    for knot in knots:
        for pair in combinations(knot, 2):
            holders[pair].append(knot)
    return components(knots, holders.values())


class Readings:
    """Majorities by truth tables, then SAT with explicit deletion selectors."""

    def __init__(self, knots, height):
        self.knots = tuple(knots)
        bottom_width = 3 ** (height + 1)
        self.layers = {height: list(range(1, bottom_width + 1))}
        variable = bottom_width
        clauses = []
        for level in range(height - 1, -1, -1):
            finer_variables = iter(self.layers[level + 1])
            level_variables = []
            for children in zip(finer_variables, finer_variables, finer_variables):
                variable += 1
                level_variables.append(variable)
                for values in product((0, 1), repeat=3):
                    forbid_inputs = [v if value == 0 else -v for v, value in zip(children, values)]
                    clauses.append([*forbid_inputs, variable if sum(values) >= 2 else -variable])
            self.layers[level] = level_variables
        self.selectors = tuple(range(variable + 1, variable + 1 + len(self.knots)))
        for knot, selector in zip(self.knots, self.selectors):
            clauses.extend([[-selector, *clause] for clause in nae_clauses((knot,))])
        self.solver = Solver(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def admits_zero(self, level, triple, omit=None):
        demanded_zero = [-self.layers[level][v] for v in triple]
        chosen = (s if i != omit else -s for i, s in enumerate(self.selectors))
        return self.solver.solve(assumptions=[*chosen, *demanded_zero])

    def need_set(self, level, triple):
        # Not-all-equal and each majority commute with complement. It suffices
        # to ask for unanimity at zero, in the full stage and after deletion.
        if self.admits_zero(level, triple):
            return None
        return tuple(knot for i, knot in enumerate(self.knots) if self.admits_zero(level, triple, i))


def read_stage(knots, height, crossings=None, *, all_reading_triples=False):
    """Read strictness, gate, crossing need sets and both notions of components."""
    stage = tuple(sorted(map(tuple, knots)))
    if crossings is None:
        crossings = {1: P6}
    with Readings(stage, height) as reading:
        top_need = reading.need_set(0, (0, 1, 2))
        crossing_needs = {str(level): [{"reading": triple, "need": reading.need_set(level, triple)}
                                      for triple in triples] for level, triples in crossings.items()}
        bound_readings = None
        if all_reading_triples:
            bound_readings = [triple for triple in product(range(3), range(3, 6), range(6, 9))
                              if not reading.admits_zero(1, triple)]
    needs = [entry["need"] for rows in crossing_needs.values() for entry in rows if entry["need"] is not None]
    top_bound = top_need is not None
    bound_crossings = {level: sum(row["need"] is not None for row in rows)
                       for level, rows in crossing_needs.items()}
    work = components(stage, needs)
    return {
        "knots": len(stage),
        "strict": top_bound and len(top_need) == len(stage) and len(needs) == sum(map(len, crossings.values())),
        "top_bound": top_bound,
        "top_needed": len(top_need) if top_bound else None,
        "top_spare": sorted(set(stage) - set(top_need)) if top_bound else None,
        "crossings_bound": bound_crossings,
        "gate": gate(stage, 3 ** (height + 1)),
        "pair_component_sizes": sorted(map(len, pair_components(stage)), reverse=True),
        "work_group_sizes": list(map(len, work)),
        "work_groups": work,
        "crossing_need_sizes": {level: [(row["reading"], None if row["need"] is None else len(row["need"]))
                                        for row in rows] for level, rows in crossing_needs.items()},
        "bound_readings_of_27": bound_readings,
    }


def unrestricted(part, rest):
    """Test the extension condition on all feasible words of the shared distinctions."""
    shared = sorted({v for knot in part for v in knot} & {v for knot in rest for v in knot})
    with (Solver(bootstrap_with=list(nae_clauses(part))) as inside,
          Solver(bootstrap_with=list(nae_clauses(rest))) as outside):
        # One shared value can be fixed by complement. The empty word still
        # has to be tried if no distinctions are shared.
        words = product(*[(0,) if i == 0 else (0, 1) for i in range(len(shared))])
        for word in words:
            literals = [v + 1 if value else -(v + 1) for v, value in zip(shared, word)]
            if inside.solve(assumptions=literals) and not outside.solve(assumptions=literals):
                return False
    return True


def check_height2(variant):
    stage = build_height2(variant)
    row = read_stage(stage, 2, all_reading_triples=True)
    copies = {crossing: tuple(knot for knot in stage if parent_of(knot) == crossing) for crossing in P6}
    row.update({
        "stage": stage,
        "inside_pool": len(set(stage) & height2_pool()),
        "holds_founder": FOUNDER in stage,
        "joining_knots": sum(map(joining, stage)),
        "unrestricted_copies": [crossing for crossing, part in copies.items()
                                if unrestricted(part, sorted(set(stage) - set(part)))],
    })
    return row


def validate_predicates():
    forcing_stage = ((0, 9, 18), (0, 10, 19), (1, 9, 19), (1, 10, 18))
    assert not gate(forcing_stage)
    assert gate(forcing_stage[:-1])
    with Readings((), 2) as reading:
        assert reading.admits_zero(0, (0, 1, 2))
    exchange = (1, 0, 2)
    assert set(RELABELLED_T7_SLOTS) == {(exchange[b], exchange[a], c) for a, b, c in T7_SLOTS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    validate_predicates()
    tied = build_height2()
    smaller = check_height2("tied")
    copied = build_height3(tied, "copy")
    target = {1: P6, 2: tied[:4] if args.smoke else tied}
    copied_result = read_stage(copied, 3, target)
    if args.smoke:
        print(json.dumps({"height2_top_needed": smaller["top_needed"],
                          "height3_top_needed": copied_result["top_needed"],
                          "height3_crossings_checked": sum(map(len, target.values())),
                          "height3_gate": copied_result["gate"]}))
        return

    stages = {"tied": smaller}
    for variant in ("founder", "plain", "localised", "localised_same_slot", "recorded_t7"):
        stages[variant] = check_height2(variant)
    written = build_height3(tied, "write")
    result = {
        "method": "Independent construction and SAT readings. Complement symmetry reduces unanimity to all-zero. "
                  "The gate uses the free words witnessed by group assignments, then tests every remaining word.",
        "local_control_group_0_member": {"localised": 1, "localised_same_slot": 0},
        "negative_controls": {"gate_refused_forced_unheld_triple": True, "empty_stage_top_free": True},
        "height2": stages,
        "height3": {"copy": copied_result, "write": read_stage(written, 3, target)},
    }
    destination = Path(__file__).with_name("layers.json")
    destination.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
