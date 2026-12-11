"""Allowed-state comparison of one shared helper with the closed finite piece."""

import argparse
import importlib.util
import json
import sys
from itertools import product
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver


def previous_checker():
    path = Path(__file__).resolve().parents[2] / "FRESH-RETURNS-20261211-001" / "logic" / "check.py"
    spec = importlib.util.spec_from_file_location("fresh_returns_word_check", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


PRIOR = previous_checker()
A, B = PRIOR.A, PRIOR.B
WORDS3 = PRIOR.WORDS3
MIXED = PRIOR.MIXED
FIVE = PRIOR.FIVE


def local_controls():
    """Directly exhibit failure of the former unary witness on two advances."""
    a, b, e, c, d, r, dd, rr = range(1, 9)
    helper = (a, b, e)
    first_knot = (c, e, d)
    following_knot = (r, e, dd)
    seed = {(a, b, c): (0, 1), helper: (0, 1)}
    later = (first_knot, (d, a, r), following_knot, (dd, a, rr))
    physical = {**seed, **{knot: (0, 1) for knot in later}}
    state = {n: int(n in {b, d, dd}) for n in range(1, 9)}
    assert PRIOR.fits(state, physical)

    def flip(names):
        return {n: value ^ (n in names) for n, value in state.items()}

    former = flip({e, d, r})
    assert {knot for knot in physical if not PRIOR.fits(former, {knot: (0, 1)})} == {following_knot}
    assert tuple(former[n] for n in following_knot) == (1, 1, 1)
    assert PRIOR.fits(flip({c, d, r}), physical)
    assert PRIOR.fits(flip({e}), physical)
    second_helper = 9
    private_helpers = {knot: reject for knot, reject in physical.items() if knot != following_knot}
    private_helpers[(a, b, second_helper)] = (0, 1)
    private_helpers[(r, second_helper, dd)] = (0, 1)
    assert PRIOR.fits({**former, second_helper: 0}, private_helpers)

    old_states = {word for word in product((0, 1), repeat=4)
                  if PRIOR.fits(dict(enumerate(word, start=1)), seed)}
    prefix_checks = 0
    for knot in later:
        prefix_checks += len(old_states)
        extended = {word + (bit,) for word in old_states for bit in (0, 1)
                    if PRIOR.fits(dict(enumerate(word + (bit,), start=1)), {knot: (0, 1)})}
        assert {word[:-1] for word in extended} == old_states
        old_states = extended

    names = (a, b, rr)
    reads = {"intact": PRIOR.knotlab_check(physical, names, MIXED)}
    for label, marked in (("input_knot", first_knot), ("first_finish", (d, a, r)), ("shared_helper", helper)):
        damaged = {knot: reject for knot, reject in physical.items() if knot != marked}
        reads[label] = PRIOR.knotlab_check(damaged, names, WORDS3)
    helper_reading = {
        "intact": PRIOR.knotlab_check(physical, helper, MIXED),
        "helper_knot_removed": PRIOR.knotlab_check(
            {knot: reject for knot, reject in physical.items() if knot != helper}, helper, WORDS3,
        ),
    }

    # Retaining the old e makes a conditional difference even if a and b differ.
    with Solver(name="glucose4", bootstrap_with=PRIOR.formula(physical)) as solver:
        assert not solver.solve(assumptions=[-a, b, e, c, -r])
        assert solver.solve(assumptions=[-a, b, -e, c, -r])
    return {"former_witness_with_separate_helpers": True, "former_witness_forbidden_word": "111",
            "corrected_witness_flip_count": 3,
            "earlier_assignments_checked": prefix_checks, "raw_knotlab_second_advance": reads,
            "raw_knotlab_helper_reading": helper_reading}


class SharedPiece:
    def __init__(self, prior):
        self.last = B
        self.knots = {}
        self.names = {}
        self.writes = {}
        for key in PRIOR.SEED:
            self.names[key] = self.add(A, B)
        self.helper = self.add(A, B)
        self.helper_knot = (A, B, self.helper)
        for key, writer in prior.writes.items():
            given = tuple(self.names[parent] for parent in writer.inputs)
            shared = len(given) == 1
            before = (*given, self.helper) if shared else given
            d = self.add(*before)
            out = self.add(d, A)
            self.names[key] = out
            self.writes[key] = PRIOR.Write(
                writer.inputs, self.helper if shared else None, d, out, ((*before, d), (d, A, out)),
            )

    def add(self, left, right):
        assert left != right and max(left, right) <= self.last
        self.last += 1
        self.knots[(left, right, self.last)] = (0, 1)
        return self.last

    def physical(self, removed, side, repair, helper_cut):
        patch = self.knots.copy()
        if removed is not None:
            del patch[self.writes[removed].private_knots[side]]
        if helper_cut:
            del patch[self.helper_knot]
        for key in repair:
            patch[(A, B, self.names[key])] = (0, 1)
        return patch

    def made(self, removed, repair, helper_cut):
        made = set(PRIOR.SEED) | set(repair)
        for key, writer in self.writes.items():
            if key != removed and (not helper_cut or writer.helper is None) and set(writer.inputs) <= made:
                made.add(key)
        return made

    def source(self):
        current = {write.d: (key, write) for key, write in self.writes.items()}
        baseline = {n: int(n == B or n in current) for n in range(1, self.last + 1)}
        assert PRIOR.fits(baseline, self.knots)
        maximum = 0
        for n in baseline:
            change = {n}
            if n == B:
                change.add(A)
            if n in current:
                key, writer = current[n]
                given = writer.inputs[1] if len(writer.inputs) == 2 and key[0] in {"A", "B"} else writer.inputs[0]
                kinds = frozenset((given[0], key[0]))
                assert kinds not in {frozenset(rule[:2]) for rule in PRIOR.MEETINGS}
                change.update((writer.output, self.names[given]))
            assert PRIOR.fits({n: value ^ (n in change) for n, value in baseline.items()}, self.knots), change
            maximum = max(maximum, len(change))
        return {"distinctions": len(baseline), "largest_change": maximum, "including_shared_helper": True}


def piece_controls():
    old = PRIOR.finite_piece()
    medium = SharedPiece(old)
    five_names = PRIOR.supplement(old)
    first = five_names[1][2]
    next_pulse = ("V", 2, 0)
    bridge = ("B", 2, 14)
    relative = (("V", 1, 0), next_pulse, ("V", 4, 0))
    start = (A, B, medium.helper, *(medium.names[key] for key in PRIOR.SEED))
    seed_words = tuple(product((0, 1), repeat=len(start)))
    seed_projection = {word for word in seed_words if word[0] != word[1] or all(v != word[0] for v in word[2:])}
    helper_released = {word for word in seed_words if word[0] != word[1] or all(v != word[0] for v in word[3:])}
    with_pair = tuple(product((0, 1), repeat=7))
    records = {}

    cases = {
        "intact": (None, 0, (), False, [1, 2, 4]),
        "first_product_input_knot": (first, 0, (), False, [1]),
        "first_product_finish": (first, 1, (), False, [1]),
        "advance_input_knot": (bridge, 0, (), False, [1, 2]),
        "advance_finish": (bridge, 1, (), False, [1, 2]),
        "different_product": (("B", 2, 8), 0, (), False, [1, 2, 4]),
        "repair_the_next_pulse": (first, 0, (next_pulse,), False, [1, 2]),
        "repair_the_product": (first, 0, (first,), False, [1, 2, 4]),
        "shared_helper_removed": (None, 0, (), True, [1]),
    }
    for label, (removed, side, repair, helper_cut, surviving) in cases.items():
        knots = medium.physical(removed, side, repair, helper_cut)
        old_knots = old.with_omission(removed, side, repair)
        if helper_cut:
            for writer in old.writes.values():
                if writer.helper is not None:
                    del old_knots[(A, B, writer.helper)]
        made = medium.made(removed, repair, helper_cut)
        assert [key[1] for key in relative if key in made] == surviving
        if helper_cut:
            assert made == set(PRIOR.SEED)
        readings = {}
        with (Solver(name="glucose4", bootstrap_with=PRIOR.formula(knots)) as solver,
              Solver(name="glucose4", bootstrap_with=PRIOR.formula(old_knots)) as private_solver):
            assert PRIOR.reads(solver, start, seed_words) == (helper_released if helper_cut else seed_projection)
            for key, n in medium.names.items():
                actual = PRIOR.reads(solver, (A, B, n), WORDS3)
                assert actual == (MIXED if key in made else WORDS3), (label, key)
                assert actual == PRIOR.reads(private_solver, (A, B, old.signals[key]), WORDS3)
            for knot in knots:
                assert PRIOR.reads(solver, knot, WORDS3) == MIXED
            for i, keys in five_names.items():
                shown = tuple(medium.names[key] for key in keys)
                private = tuple(old.signals[key] for key in keys)
                assert (PRIOR.reads(solver, (A, B, *shown), with_pair)
                        == PRIOR.reads(private_solver, (A, B, *private), with_pair))
                wanted = PRIOR.WORDS5 if removed == keys[2] else FIVE
                actual = PRIOR.reads(solver, shown, PRIOR.WORDS5)
                assert actual == wanted, (label, i)
                flags = PRIOR.knot_flags(actual, 5)
                assert flags == [wanted == FIVE, True, True]
                readings[i] = {"words": len(actual), "excluded": PRIOR.word_text(PRIOR.WORDS5 - actual),
                               "K1_K2_K3": flags}
        records[label] = {"physical_knots": len(knots), "remaining_pulses": surviving,
                          "made_primary_signals": len(made), "five_signal_readings": readings,
                          "start_words": len(helper_released if helper_cut else seed_projection)}

    keys = five_names[2]
    local_pair = (*medium.writes[keys[2]].private_knots, *medium.writes[keys[4]].private_knots)
    raw = {knot: (0, 1) for knot in local_pair}
    shown = tuple(medium.names[key] for key in keys)
    later_knot = PRIOR.knotlab_check(raw, shown, FIVE)
    opened = PRIOR.knotlab_check({knot: raw[knot] for knot in local_pair[1:]}, shown, PRIOR.WORDS5)
    return {"shared_physical_knots": len(medium.knots), "private_helper_physical_knots": len(old.knots),
            "primary_signals": len(medium.names), "source": medium.source(), "finished_roster_cases": records,
            "raw_knotlab_later_five_name_reading": {"intact": later_knot, "opened": opened}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true")
    args = parser.parse_args()
    then = monotonic()
    result = {"two_advances": local_controls()}
    if not args.local:
        result["assembled_piece"] = piece_controls()
    result["seconds"] = round(monotonic() - then, 3)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
