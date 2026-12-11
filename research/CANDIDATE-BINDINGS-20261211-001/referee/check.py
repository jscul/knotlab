"""Independent literal-state checks of current candidate observations."""

import argparse
import json
import pathlib
import sys
from itertools import product

from pysat.solvers import Solver

OLD = pathlib.Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001"
sys.path.insert(0, str(OLD / "finite"))
sys.path.insert(0, str(OLD / "referee"))
from reader import read_knots  # noqa: E402
from replay import Trace, selected  # noqa: E402


def earlier(trace, t):
    blocks = [("H", 1, 0)]
    for p in (1 << k for k in range(t.bit_length() - 1)):
        e, j, x = selected(p)
        step = 5 + 2 * e
        blocks.append(x)
        blocks.extend((f"R{e}", p + s, j - s * step) for s in (1, 2) if s < p)
    blocks.extend((("H", t // 2, 0), ("H", t, 0)))
    names = [trace.a, *(trace.name(block) for block in blocks)]
    assert len(names) == len(set(names))
    return names


def stage(core, t, *, guide_rival, reverse=False):
    tr = Trace(cyclic=core == 5).line(t.bit_length() - 1)
    e, j, x = selected(t)
    _, _, prior = selected(t // 2)
    y = tr.walk(prior, (prior[0], t, j))
    v = tr.walk(("V", t, 0), ("V", t, j))
    if guide_rival:
        g = tr.walk((f"G{e}", 1 + e, (5 + 2 * e) * (1 + e)), (f"G{e}", t, j))
        r = (f"P{e}", t, j)
        candidates = ((v, y, x), (g, v, r))
        for left, right, expected in candidates[::-1] if reverse else candidates:
            assert tr.meet(left, right) == expected
    else:
        g = None
        r = tr.advance(("A", 1, 5))
        assert tr.meet(v, y) == x

    h_name = tr.name(("H", t, 0))
    reading = read_knots(tr.raw, seed_count=core)
    assert len(reading.assignments) == 1
    assert frozenset((h_name, tr.name(x))) in reading.pairs
    assert frozenset((h_name, tr.name(r))) not in reading.pairs
    return tr, x, r, y, g, v


def solve(tr, erased=()):
    return Solver(name="cadical153", bootstrap_with=[tuple(sign * x for x in triple)
                                                     for triple in tr.raw - set(erased) for sign in (1, -1)])


def literal(name, bit):
    return name if bit else -name


def word(names, bits):
    return [literal(n, bit) for n, bit in zip(names, bits)]


def maker(tr, output):
    first, finish = tr.birth[output].knots
    assert finish == (first[-1], tr.a, tr.name(output))
    return first[:2], first[-1], finish[-1]


def isolated(solver, a, candidate):
    parents, d, output = candidate
    observed = [a, *parents, output]
    forbidden = {bits for bits in product((0, 1), repeat=4) if not solver.solve(assumptions=word(observed, bits))}
    assert forbidden == {(0, 1, 1, 0), (1, 0, 0, 1)}
    raw = [a, *parents, d, output]
    assert sum(solver.solve(assumptions=word(raw, bits)) for bits in product((0, 1), repeat=5)) == 18


def saved_control(core, t):
    tr, x, r, y, _, v = stage(core, t, guide_rival=False)
    cs = (maker(tr, x), maker(tr, r))
    a_seed = tr.name(("A", 1, 5))
    j_seed, = set(cs[1][0]) - {a_seed}
    results = []
    with solve(tr) as s:
        for candidate in cs:
            isolated(s, tr.a, candidate)
        for a in (0, 1):
            old = earlier(tr, t)
            assumed = [literal(tr.a, a), *(literal(n, 1 - a) for n in old[1:])]
            assert s.solve(assumptions=assumed)
            forced = [[n for n in c[0] if not s.solve(assumptions=[*assumed, literal(n, a)])] for c in cs]
            positives = []
            for j, candidate in enumerate(cs):
                successful = 0
                for other in cs[1 - j][0]:
                    premise = [*assumed, literal(other, 1 - a)]
                    if s.solve(assumptions=premise) and any(not s.solve(assumptions=[*premise, literal(n, a)])
                                                            for n in candidate[0]):
                        successful += 1
                positives.append(successful)
            assert positives == [1 if t == 4 else 2, 0]
            assert forced == ([[], []] if t == 4 else [[tr.name(v)], []])
            result = {"a": a, "passes_by_rival_input": positives,
                      "forced_inputs_without_rival": list(map(len, forced))}
            if t == 4:
                x_word = [literal(n, a) for n in (*cs[0][0], cs[0][2])]
                r_word = [literal(a_seed, 1 - a), literal(j_seed, a), literal(cs[1][2], a)]
                assert s.solve(assumptions=[*assumed, *x_word])
                assert s.solve(assumptions=[*assumed, *r_word])
                assert not s.solve(assumptions=[*assumed, *x_word, *r_word])
                for visible_true_input in (v, y):
                    true_name = tr.name(visible_true_input)
                    switched = [literal(n, 1 - a if n == true_name else a)
                                for n in (*cs[0][0], cs[0][2], *cs[1][0], cs[1][2])]
                    assert s.solve(assumptions=[*assumed, *switched])
                result["joined_word_excluded_separate_words_allowed_both_input_swaps_release"] = True
            results.append(result)
    return {"T": t, "core": core, "sign_controls": results}


def exact_swap(core, t, reverse):
    tr, x, r, y, g, v = stage(core, t, guide_rival=True, reverse=reverse)
    m1, m2 = maker(tr, x), maker(tr, r)
    names = earlier(tr, t) + [tr.name(v), tr.name(y), tr.name(g), m1[1], m2[1], m1[2], m2[2]]
    assert len(set(names)) == len(names)
    swap = [*range(len(names) - 7), len(names) - 7, len(names) - 5, len(names) - 6,
            len(names) - 3, len(names) - 4, len(names) - 1, len(names) - 2]
    mapping = dict(zip(names, [names[i] for i in swap]))
    actual = {frozenset(knot) for block in (x, r) for knot in tr.birth[block].knots}
    assert {frozenset(mapping[n] for n in knot) for knot in actual} == actual
    satisfying = 0
    with solve(tr) as s:
        isolated(s, tr.a, m1)
        isolated(s, tr.a, m2)
        # Both raw formulas and the permutation commute with global complement.
        for rest in product((0, 1), repeat=len(names) - 1):
            values = (0, *rest)
            flipped = tuple(values[i] for i in swap)
            if flipped < values:
                continue
            here = s.solve(assumptions=word(names, values))
            if values != flipped:
                assert here == s.solve(assumptions=word(names, flipped)), (t, values, flipped)
            if here:
                satisfying += 1 if values == flipped else 2

        # Extra evidence of the original A is deliberately outside the tested observation.
        olds = earlier(tr, t)
        for a in (0, 1):
            fixed = [literal(tr.a, a), *(literal(n, 1 - a) for n in olds[1:]), literal(tr.name(("A", 1, 5)), 1 - a)]
            assert s.solve(assumptions=[*fixed, literal(tr.name(y), 1 - a), literal(tr.name(g), a)])
            assert not s.solve(assumptions=[*fixed, literal(tr.name(y), a), literal(tr.name(g), 1 - a)])
    return {"T": t, "core": core, "P_finished_first": reverse, "observed_names": len(names),
            "joint_words": 2 * satisfying, "swap_preserves_all": True,
            "adding_initial_A_breaks_swap_both_signs": True}


def ancestry(tr, output, depth):
    blocks = {output}
    names = {tr.name(output)}
    for _ in range(depth):
        after = set()
        for block in blocks:
            if block not in tr.birth:
                continue
            prod = tr.birth[block]
            names.update(x for knot in prod.knots for x in knot)
            after.update(prod.inputs)
        blocks = after
    return names


def boundary(core, t):
    tr, x, rival, y, g, _ = stage(core, t, guide_rival=True)
    e, rate, _ = selected(t)
    q = t // 4
    previous_g = tr.name((g[0], q, (rate // t) * q))
    detected = 1 + t // 8
    left, right = (ancestry(tr, block, detected) for block in (x, rival))
    before_right = ancestry(tr, rival, detected - 1)
    assert previous_g in right - before_right and previous_g not in left
    earlier_names = earlier(tr, t)
    free = sorted((left - right) - set(earlier_names))
    assert free
    old_e, old_j, _ = selected(q)
    first_old_r = tr.name((f"R{old_e}", q + 1, old_j - old_j // q))
    assert first_old_r in earlier_names
    with solve(tr) as s:
        for a in (0, 1):
            shown = [literal(tr.a, a), *(literal(n, a if n == first_old_r else 1 - a) for n in earlier_names[1:])]
            assert s.solve(assumptions=shown)
            true_g = s.solve(assumptions=[*shown, literal(previous_g, 1 - a)])
            assert true_g == (t < 32)
            assert s.solve(assumptions=[*shown, literal(previous_g, a)])
            assert all(s.solve(assumptions=[*shown, literal(n, bit)]) for n in free for bit in (0, 1))
    return {"T": t, "core": core, "depth": detected, "earlier_guide_forced_false": t >= 32,
            "right_exclusive_names_individually_free_on_this_word": len(free)}


def small_overlap(core, t):
    tr, x, rival, *_ = stage(core, t, guide_rival=True)
    old = set(earlier(tr, t)) - {tr.a}
    boundary_depth = 1 + t // 4
    assert not (old & ancestry(tr, x, boundary_depth - 1))
    assert (old & ancestry(tr, x, boundary_depth)) == {tr.name(selected(t // 2)[2])}
    assert not (old & ancestry(tr, rival, boundary_depth))
    return {"T": t, "core": core, "first_overlap": boundary_depth}


def missing_words(solver, names):
    return {bits for bits in product((0, 1), repeat=len(names))
            if not solver.solve(assumptions=word(names, bits))}


def carrier_knots(tr, t, y):
    previous = [selected(1 << k)[2] for k in range(t.bit_length() - 1)]
    knots = []
    for x in reversed(previous):
        while y != x:
            adv = tr.birth[y]
            assert adv.mode == "advance"
            knots.extend(adv.knots)
            y = adv.inputs[0]
        prod = tr.birth[x]
        assert prod.mode == "meet"
        y, = (c for c in prod.inputs if c[0] in ("A", "B"))
    assert y == ("A", 1, 5) and len(knots) == 2 * (t - 1)
    return previous, knots


def explanatory_bindings(core, t, guide_rival):
    tr, x, _, y, _, v = stage(core, t, guide_rival=guide_rival)
    previous, paths = carrier_knots(tr, t, y)
    common = [tr.a, tr.name(("A", 1, 5)), *(tr.name(block) for block in previous)]
    lists = (common + [tr.name(y)], common + [tr.name(v), tr.name(x)])
    omitted = [{(0,) + (1,) * (len(names) - 2) + (0,),
                (1,) + (0,) * (len(names) - 2) + (1,)} for names in lists]
    with solve(tr) as s:
        assert [missing_words(s, names) for names in lists] == omitted

    # Removing a knot only adds allowed words. Query the ones previously absent.
    for knot in paths:
        with solve(tr, erased=(knot,)) as s:
            assert all(s.solve(assumptions=word(names, bits))
                       for names, blocked in zip(lists, omitted) for bits in blocked)
    for knot in tr.birth[x].knots:
        with solve(tr, erased=(knot,)) as s:
            assert all(not s.solve(assumptions=word(lists[0], bits)) for bits in omitted[0])
            assert all(s.solve(assumptions=word(lists[1], bits)) for bits in omitted[1])
    other_cuts = (*tr.birth[previous[-1]].knots, *tr.birth[v].knots)
    for knot in other_cuts:
        with solve(tr, erased=(knot,)) as s:
            assert all(not s.solve(assumptions=word(names, bits))
                       for names, blocked in zip(lists, omitted) for bits in blocked)
    return {"T": t, "core": core, "same_guide": guide_rival,
            "widths": list(map(len, lists)), "allowed_words": [(1 << len(names)) - 2 for names in lists],
            "each_carrier_knot_releases_both": len(paths), "current_maker_cuts_release_only_wider": 2,
            "earlier_observed_product_and_V_cuts_release_neither": len(other_cuts)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--small", action="store_true")
    small = p.parse_args().small
    starts = (5,) if small else (5, 6)
    same_t = (4,) if small else (4, 8)
    saved_t = (4,) if small else (4, 8, 16)
    result = {"saved": [saved_control(core, t) for core in starts for t in saved_t],
              "same_guide": [exact_swap(core, t, rev) for core in starts for t in same_t
                             for rev in ((False,) if small else (False, True))],
              "explanatory_bindings": [explanatory_bindings(core, t, rival)
                                       for core in starts for t in saved_t for rival in (False, True)]}
    if not small:
        result["boundary"] = [boundary(core, t) for core in starts for t in (16, 32, 64)]
        result["overlap"] = [small_overlap(core, t) for core in starts for t in (4, 8, 16)]
    print(json.dumps(result, indent=2))
