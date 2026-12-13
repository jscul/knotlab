"""Check the matched spending schedules by literal physical writes."""

import argparse
import importlib.util
import json
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("combination_replay", HERE.parent / "combination/replay.py")
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def pairs(names):
    assert len(names) % 2 == 0
    return list(zip(names[::2], names[1::2]))


def schedule(roles, first):
    return [R.step(role, inputs, first + 6*i) for i, (role, inputs) in enumerate(roles)]


def write_all(state, births):
    receipts = []
    for birth in births:
        state, receipt = R.write(state, birth)
        receipts.append(receipt)
    return state, receipts


def correspondence(left, right, private):
    fixed = {n: n for n in left.live & right.live}
    renamed = dict(private)
    assert fixed.keys().isdisjoint(renamed) and set(fixed).isdisjoint(renamed.values())
    whole = {**fixed, **renamed}
    assert whole.keys() == left.live and set(whole.values()) == right.live and len(left.live) == len(right.live)
    return whole


def match_writes(left, right, old_map):
    """Check one survivor correspondence and extend it only by matched births."""
    assert len(left) == len(right)
    names = old_map.copy()
    for a, b in zip(left, right):
        assert tuple(names.pop(n) for n in a.pair) == b.pair
        assert not set(a.output) & set(names) and not set(b.output) & set(names.values())
        names.update(zip(a.output, b.output))
    return names


def local_future(plan, choice, first):
    h, k, l, m, nn = (birth.output for birth in plan.prep)
    g1, _, _, g4 = plan.q[2:]
    private = k[4] if choice == "X" else k[3]
    other = m[0] if choice == "X" else g1
    direct = [("K pair", (private, k[5])), ("T", (other, g4)), ("H6 with M2", (h[5], m[1]))]
    for role, group in (("L remainder", l[2:]), ("M remainder", m[2:]), ("N", nn),
                        ("decision output", plan.rival[choice].output)):
        direct.extend((role, inputs) for inputs in pairs(group))
    rows = schedule(direct, first)
    assert len(rows) == 13
    return rows


def sectors(q, choice):
    if choice == "X":
        return {f"{v}0" for v in range(q + 1)}
    return {f"{v}{w}" for v, w in product((0, 1), repeat=2) if v*w <= q}


def check_modes(state, plan, settings, choice):
    found = {}
    for q, setting in settings.items():
        rows = R.modes(state, (plan.v, plan.w), setting)
        assert rows.keys() == sectors(q, choice), (choice, q, rows)
        found[q] = rows
    return found


def full_replacement(seed, entrance, settings, pilot=False):
    plan = R.make_plan(entrance, 0)
    joined = {}
    states = {}
    for choice in ("X",) if pilot else ("X", "Y"):
        before, main_receipts = R.round_history(seed, plan, choice)
        old_at_cut = {entrance[5]} if choice == "X" else {entrance[2], entrance[5]}
        assert set(entrance) & before.live == old_at_cut
        early = check_modes(before, plan, settings, choice)
        cleanup = local_future(plan, choice, 2000)
        spectators = seed.live - set(entrance)
        old_nonmarkers = before.live - spectators - set(plan.v + plan.w)
        assert {n for b in cleanup for n in b.pair} == old_nonmarkers
        after, receipts = write_all(before, cleanup)
        assert not old_nonmarkers & after.live and not set(entrance) & after.live
        actual = check_modes(after, plan, settings, choice)
        active = after.live - spectators
        target_groups = (plan.v, plan.w, *(b.output for b in cleanup))
        assert len(target_groups) == 15 and set().union(*map(set, target_groups)) == active and len(active) == 90
        joined[choice] = {"eight_initial_writes": main_receipts, "masses_before_cleanup": early,
                          "cleanup_writes": receipts, "masses_after_cleanup": actual, "active_sixes": 15}
        states[choice] = before, after, cleanup
    if pilot:
        return joined, states, plan

    h, k, _, m, _ = (birth.output for birth in plan.prep)
    private = [(k[4], k[3]), (m[0], entrance[2]), *zip(plan.rival["X"].output, plan.rival["Y"].output)]
    initial = correspondence(states["X"][0], states["Y"][0], private)
    end = match_writes(states["X"][2], states["Y"][2], initial)
    assert end == correspondence(states["X"][1], states["Y"][1], [])
    joined["private_matching_for_cleanup"] = private

    negative = {"X": R.step("alternate cleanup", (h[5], m[0]), 2200),
                "Y": R.step("alternate cleanup", (h[5], entrance[2]), 2200)}
    match_writes([negative["X"]], [negative["Y"]], initial)
    for choice in ("X", "Y"):
        state, receipt = R.write(states[choice][0], negative[choice])
        erased = check_modes(state, plan, settings, "X")
        joined[choice]["alternate_cleanup"] = {"birth": receipt, "masses": erased}
    return joined, states, plan


def pin_entrances():
    seed, opening = R.opening(R.OPENING[:1])
    q = R.fresh(9)
    exterior = sorted(seed.live - set(q))
    settings = {0: dict(zip(exterior, (1, 0, 0, 0, 0, 0))), 1: dict(zip(exterior, (1, 1, 0, 0, 0, 0)))}
    for bit, fixed in settings.items():
        assert list(R.modes(seed, (q,), fixed)) == [str(bit)]
    return seed, q, settings, opening


def refresh(state, marked, begin, tag):
    old = schedule([(f"{tag} double", p) for p in pairs(marked)], begin)
    state, read_receipts = write_all(state, old)
    a, b, c = [s.output for s in old]
    cross = R.step(f"{tag} read", (a[0], b[0]), begin + 18)
    state, receipt = R.write(state, cross)
    read_receipts.append(receipt)
    replacement = [("first five", p) for p in pairs(a[1:5])] + [("second five", p) for p in pairs(b[1:5])]
    replacement += [("last two", (a[5], b[5]))] + [("read output", p) for p in pairs(cross.output)]
    cleanup = schedule(replacement, begin + 24)
    assert {n for s in cleanup for n in s.pair} == set(a[1:] + b[1:] + cross.output)
    state, spent = write_all(state, cleanup)
    assert set(c) <= state.live and not set(marked + a + b + cross.output) & state.live
    return state, c, {"preparations_and_read": read_receipts, "cleanup": spent, "retained": c}


def ordinary_and_refresh():
    seed, opening = R.opening()
    assert list(R.modes(seed, (R.ROOT,))) == ["0"]
    out, states, plan = full_replacement(seed, R.ROOT, {0: None})
    for choice in ("X", "Y"):
        state = states[choice][1]
        state, w, w_steps = refresh(state, plan.w, 3000, "W")
        w_rows = R.modes(state, (plan.v, w))
        assert w_rows.keys() == sectors(0, choice)
        state, v, v_steps = refresh(state, plan.v, 4000, "V")
        both = R.modes(state, (v, w))
        assert both.keys() == sectors(0, choice)
        marks = [("V", v), ("W", w)]
        reads = [R.readout(state, group, tag, {0: None}, {0: choice == "Y"}) for tag, group in marks]
        assert out[choice]["masses_after_cleanup"][0].keys() == w_rows.keys() == both.keys()
        out[choice]["refresh_W_then_V"] = {"refresh_W": w_steps, "next_masses": w_rows, "refresh_V": v_steps,
                                          "final_masses": both, "literal_fresh_proposals": reads,
                                          "collective_requests": R.collective_readout(state, marks, choice, {0: None})}
    return {"opening": opening, "outcomes": out}


def forget(d, root, names):
    for n in sorted(names):
        root = d.hide(root, n)
    return root


def one_word(d, root, names):
    picked = {}
    for n in sorted(names):
        bit = int(not d.fix(root, n, 0))
        root = d.fix(root, n, bit)
        assert root
        picked[n] = bit
    assert root == 1
    return picked


def short_fiber(state, spares, marks, other, choice):
    d, h = R.missing_diagram(state)
    active, spectators = forget(d, h, spares), forget(d, h, state.live - spares)
    assert h == d.both(active, spectators)
    u, v, w = marks
    even, l, p, *decisions = other
    groups = (*marks, l, p, *decisions)
    mixed = d.all(d.weight(g, range(1, 6)) for g in groups)
    total = d.parity(tuple(n for g in groups for n in g), 0)
    guards = ((w, p), tuple(decisions), (u, v, l) if choice == "X" else (u, v))
    accepts = d.all(d.negate(d.all(d.parity(g, 1) for g in guard)) for guard in guards)
    assert active == d.all((d.weight(even, (2, 4)), mixed, total, accepts))

    fixed = one_word(d, spectators, spares)
    for group in (u[1:], v[1:], w[2:], *other):
        fixed.update({n: int(i < 2) for i, n in enumerate(group)})
    names = (u[0], v[0], w[0], w[1])
    assert set(fixed) | set(names) == state.live and not set(fixed) & set(names)
    remaining = R.pin(d, h, fixed)
    actual = {''.join(map(str, word)) for word in product((0, 1), repeat=4) if d.evaluate(remaining, dict(zip(names, word)))}
    expected = {''.join(map(str, word)) for word in product((0, 1), repeat=4)
                if sum(word) % 2 == 0 and (choice == "X" or not (word[0] and word[1]))}
    assert actual == expected
    parities = {word[:2] + str((int(word[2]) + int(word[3])) % 2) for word in actual}
    projected = {"000", "110", "101", "011"}
    assert parities == (projected if choice == "X" else projected - {"110"})
    reports = (R.step("I", (u[0], w[0]), 2500), R.step("K", (v[0], w[1]), 2506))
    assert all(R.attempt(state, birth)[0] is not None and R.POLICY.joint(d, remaining, [birth.pair]) for birth in reports)
    assert R.POLICY.joint(d, h, [birth.pair for birth in reports]) == (choice == "X")
    orders = R.both_orders(state, reports, {0: None, 1: fixed}, {0: choice == "X", 1: choice == "X"})
    return {"whole_active_projection_matches_formula": True, "common_pin": fixed, "four_names": names,
            "four_bit_missing_words": sorted(actual), "pinned_parities_of_U_V_W": sorted(parities),
            "proposals": [b.pair for b in reports], "both_orders": orders}


def short_fork():
    seed, opening = R.opening()
    prep = schedule([("double", (39, 40)), ("cross", (41, 45))], 45)
    initial, prep_receipts = write_all(seed, prep)
    forks = {"X": R.step("X", (42, 46), 57), "Y": R.step("Y", (43, 51), 600)}
    common = schedule([("U", (52, 53)), ("V", (54, 55)), ("W", (47, 48))], 63)
    spares = seed.live - set(R.ROOT)
    spare_pairs = [(13, 14), *(p for start in (15, 21, 27, 33) for p in pairs(R.fresh(start)))]
    assert {n for p in spare_pairs for n in p} == spares
    spend_spares = schedule([("independent spare", p) for p in spare_pairs], 900)
    results, middles, cleanups, ends = {}, {}, {}, {}
    for choice in ("X", "Y"):
        selected, receipt = R.write(initial, forks[choice])
        rival, forbidden = R.attempt(selected, forks["Y" if choice == "X" else "X"])
        assert rival is None
        middle, common_receipts = write_all(selected, common)
        middles[choice] = middle
        first, second = (43, 51) if choice == "X" else (42, 46)
        cleanup = [("opposite G pair", (first, 44)), ("L", (second, 56)), ("P", (49, 50)),
                   *(("decision output", p) for p in pairs(forks[choice].output))]
        cleanups[choice] = schedule(cleanup, 81) + spend_spares
        final, spent = write_all(middle, cleanups[choice])
        ends[choice] = final
        assert not initial.live & final.live
        marks = [s.output for s in common]
        parts = [s.output for s in cleanups[choice][:6]]
        later_spares = set().union(*(set(b.output) for b in spend_spares))
        results[choice] = {"choice": receipt, "refused_rival": forbidden, "common_writes": common_receipts,
                           "cleanup_writes": spent, "unspent_names_from_fork": [],
                           "projections_and_trials": short_fiber(final, later_spares, marks, parts, choice)}
    private = [(43, 42), (51, 46), *zip(forks["X"].output, forks["Y"].output)]
    matched = correspondence(middles["X"], middles["Y"], private)
    assert match_writes(cleanups["X"], cleanups["Y"], matched) == correspondence(ends["X"], ends["Y"], [])
    assert results["X"]["projections_and_trials"]["common_pin"] == results["Y"]["projections_and_trials"]["common_pin"]
    return {"opening": opening, "preparations": prep_receipts, "private_matching_for_cleanup": private,
            "outcomes": results}


def run(pilot):
    seed, entrance, settings, opening = pin_entrances()
    pinned, _, _ = full_replacement(seed, entrance, settings, pilot)
    result = {"fixed_entrances": {"opening": opening, "settings": settings, "outcomes": pinned}}
    if not pilot:
        result.update(ordinary_released=ordinary_and_refresh(), short_fork=short_fork())
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(run(parser.parse_args().pilot), indent=2))
