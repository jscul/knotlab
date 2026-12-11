"""Project the existing product-helper roster with the products hidden."""

import argparse
import importlib.util
import json
import sys
from itertools import product
from pathlib import Path
from time import monotonic

from knotlab.relations import Relation
from pysat.solvers import Solver


def width_replay():
    path = Path(__file__).resolve().parents[1] / "width" / "check.py"
    spec = importlib.util.spec_from_file_location("product_helper_width_check", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


WIDTH = width_replay()
TOOLS = WIDTH.PRIOR
INITIAL_A = ("A", 1, 5)


def guide_v(count):
    return ("V", count, (5 if count % 3 == 1 else 7) * count)


def build(limit):
    piece = WIDTH.build(limit)
    # The width replay stopped after H(T+1). Complete just the next
    # interior R and the H advance that uses it on the same typed roster.
    later_r = piece.advance(piece.returns[limit][0])
    piece.advance(("H", limit + 1, 0), later_r)
    return piece, later_r


def observed(piece, limit, later_r):
    earlier_r = tuple(key for count, course in piece.returns.items()
                      if count < limit for key in course[1:min(3, count)])
    return (("H", 1, 0), INITIAL_A, *(guide_v(i) for i in (1, 2, 4) if i <= limit),
            *earlier_r, ("H", limit + 1, 0), later_r, ("H", limit + 2, 0))


def allowed(solver, names, row):
    return solver.solve(assumptions=[n if letter else -n for n, letter in zip(names, row)])


def cut_control(piece, names, intact, limit, target, side, opened):
    physical = piece.physical(target, side)
    assert len(physical) == len(piece.knots) - 1 and physical.items() <= piece.knots.items()
    # Removing a clause pair cannot delete any old allowed word. Ask
    # about every formerly excluded word on the full surviving roster.
    excluded = set(product((0, 1), repeat=len(names))) - intact
    with Solver(name="glucose4", bootstrap_with=TOOLS.formula(physical)) as solver:
        restored = {row for row in excluded if allowed(solver, names, row)}
    assert restored == (excluded if opened else set()), (limit, target, side, restored)
    return intact | restored


def redundant_v(piece, keys, names, original, limit):
    extra = guide_v(8)
    assert extra not in keys
    names = (*names, piece.signals[extra])
    with Solver(name="glucose4", bootstrap_with=TOOLS.formula(piece.knots)) as solver:
        extended = WIDTH.projection(solver, names)
    assert {row[:-1] for row in extended} == original
    expected = {row + (letter,) for row in original for letter in (0, 1)}
    counts = {8: 4, 16: 10}
    excludes = set(product((0, 1), repeat=len(names))) - extended
    assert len(excludes) == counts[limit], (limit, excludes)
    if limit == 8:
        assert extended == expected
    else:
        # At T=16 the earlier observations that already imply V8
        # are a proper subset of the premises for H17.
        spare = set(piece.returns[8][1:3])
        assert len(spare) == 2 and spare <= set(keys[:-3])
        earlier = tuple(i for i in range(len(keys) - 3) if keys[i] not in spare)
        head = len(keys) - 3

        def permits(row, a):
            return (
                (row[head] != a or any(row[i] == a for i in range(head)))
                and (row[head + 2] != a or row[head] == a or row[head + 1] == a)
                and (row[-1] != a or any(row[i] == a for i in earlier))
            )

        all_words = product((0, 1), repeat=len(names))
        assert extended == {row for row in all_words if permits(row, 0) or permits(row, 1)}
    labels = tuple(f"v{n}" for n in names)
    relation = Relation(labels, extended)
    reduced = relation.project(labels[:-1])
    assert reduced.rows == original and not reduced.is_full()
    assert not relation.is_full() and not relation.is_empty()
    return {
        "observed_extra": extra,
        "words": len(extended), "excluded": TOOLS.word_text(excludes),
        "K1_K2_K3": [True, False, True],
        "projection_without_extra": len(reduced.rows),
        "free_extra_coordinate_on_the_complete_reading": extended == expected,
    }


def compare(limit):
    piece, later_r = build(limit)
    keys = observed(piece, limit, later_r)
    names = tuple(piece.signals[key] for key in keys)
    assert len(set(names)) == len(names) == 2 * (limit.bit_length() - 1) + 5
    n = len(names)
    universe = frozenset(product((0, 1), repeat=n))
    word = (1,) * (n - 3) + (0, 0, 1)
    predicted = {word, tuple(1 - letter for letter in word)}
    with Solver(name="glucose4", bootstrap_with=TOOLS.formula(piece.knots)) as solver:
        intact = WIDTH.projection(solver, names)
    assert intact == universe - predicted, (limit, TOOLS.word_text(universe - intact))
    result = WIDTH.knotlab_words(intact, names)
    assert result["K1_K2_K3"] == [True, True, True]

    controls = {"birth": {}, "H_use": {}, "Q_use": {}}
    for i, x in piece.products.items():
        q = (f"Q{int(x[0] == 'A')}", i, x[2])
        for side in (0, 1):
            birth = cut_control(piece, names, intact, limit, x, side, opened=True)
            use = cut_control(piece, names, intact, limit, ("H", i + 1, 0), side, opened=True)
            q_use = cut_control(piece, names, intact, limit, q, side, opened=False)
            controls["birth"][f"{i}:{side}"] = len(birth)
            controls["H_use"][f"{i}:{side}"] = len(use)
            controls["Q_use"][f"{i}:{side}"] = len(q_use)
    released = WIDTH.knotlab_words(use, names)
    assert released["K1_K2_K3"] == [False, True, True]
    result.update({"measured_blocks_in_order": keys, "width": n,
                   "physical_knots": len(piece.knots), "single_knot_cuts": controls,
                   "canonical_opened_reading": released})
    if limit in (8, 16):
        result["extra_V8"] = redundant_v(piece, keys, names, intact, limit)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = monotonic()
    results = {i: compare(i) for i in ((2,) if args.pilot else (2, 4, 8, 16))}
    print(json.dumps({"comparisons": results, "seconds": round(monotonic() - start, 3)}, indent=2))


if __name__ == "__main__":
    main()
