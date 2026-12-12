"""Build the changed schedules and test the physical knots with literal SAT."""

import argparse
import hashlib
import importlib.util
import json
import pathlib
import random
import sys
from itertools import product

from pysat.solvers import Solver

ROOT = pathlib.Path(__file__).resolve().parents[3]
RESEARCH = ROOT / "research"
TERMINAL = RESEARCH / "PRODUCT-HELPER-20261211-001"
sys.path[:0] = [str(TERMINAL / "referee"), str(TERMINAL / "finite")]
from replay import Trace, meeting, selected, shifted  # noqa: E402


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, RESEARCH / path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = result
    spec.loader.exec_module(result)
    return result


STATIC = module("WRITTEN-CHOICES-20261211-001/referee/check.py", "chosen_static_read")
CANONICAL = module("RIVAL-RETURNS-20261211-001/referee/check.py", "chosen_canonical")

SCHEDULES = {
    "ordinary_guide": (False, "ordinary", "guide"),
    "early_arrival": (False, "early", "guide"),
    "late_arrival": (False, "late", "guide"),
    "early_both": (True, "early", "first"),
    "late_both": (True, "late", "past"),
    "ordinary_V4_then_variable": (True, "early", "alternating_after_4"),
}


def active(trace):
    return sorted(trace.raw, key=max)


def binary_solver(raw):
    return Solver(name="minisat22", bootstrap_with=[tuple(sign * v for v in row)
                                                    for row in raw for sign in (-1, 1)])


def words(width):
    return product((0, 1), repeat=width)


def spell(word):
    return "".join(map(str, word))


def possible(solver, names, bits):
    return solver.solve(assumptions=[v if b else -v for v, b in zip(names, bits, strict=True)])


def all_missing(raw, names):
    with binary_solver(raw) as solver:
        return {value for value in words(len(names)) if not possible(solver, names, value)}


def two_missing(width):
    zero = (0,) + (1,) * (width - 2) + (0,)
    return {zero, tuple(1 - b for b in zero)}


def binding(raw, names, required):
    missing = all_missing(raw, names)
    matches = missing == two_missing(len(names))
    assert matches == required, (names, required, missing)
    masks = tuple(sorted(map(spell, missing)))
    if matches:
        CANONICAL.check_knot(len(names), masks)
    return {"names": names, "allowed": (1 << len(names)) - len(missing), "missing": masks, "matches": matches}


def trial(raw, a, roots, v, u, required):
    d = max(max(row) for row in raw) + 1
    z = d + 1
    return binding([*raw, (v, u, d), (d, a, z)], (a, *sorted(roots), v, z), required)


def locate_h(v, makers):
    remembered = None
    while v in makers:
        p, q = makers[v]
        links = [(previous, later) for previous, later in ((p, q), (q, p)) if previous in makers.get(later, ())]
        if not links:
            break
        (remembered, v), = links
    assert remembered in makers
    return remembered


def current_requirements(trace, raw, v):
    pattern = STATIC.decode(raw)
    makers = pattern.makers
    actual_roles = {name: role for role, name in trace.names.items()}
    h = locate_h(trace.name(v), makers)
    current_h = h
    used = set()
    while h in makers:
        previous, = (u for u in makers[h] if actual_roles.get(u, (None,))[0] == "H")
        helper, = makers[h] - {previous}
        if actual_roles.get(helper, (None,))[0] in ("A", "B"):
            used.add(helper)
        h = previous
    source, = pattern.original & set.union(*(set(makers[x]) for x in used))
    return pattern, used | {source}, current_h


def old_meet(trace, v, u):
    assert meeting(v, u) is not None
    if v[0] in ("A", "B", "V") and u[0] in ("A", "B", "V") and v[1] >= 4:
        assert v[2] != selected(v[1])[1], "the old two directions at the guide are suppressed"
    return trace.meet(v, u)


def advance_previous(trace, t, mode):
    p = t // 2
    _, j, x = selected(p)
    i = {"ordinary": t, "early": p + 1, "late": t + 1}[mode]
    increment = 9 if x[0] == "B" else 3
    return trace.walk(x, (x[0], i, j + (i - p) * increment))


def v_count(t, guide, mode):
    if mode == "first" or (mode == "alternating_after_4" and t == 8):
        return 1
    if mode == "past" or (mode == "alternating_after_4" and t >= 16):
        return guide + 1
    return guide


def reverse_control(trace, t, x, guide_v):
    old_arrival = ("A" if x[0] == "B" else "B", *x[1:])
    present = old_arrival in trace.names
    pair = tuple(map(trace.name, (guide_v, x)))
    assert meeting(guide_v, x) == old_arrival and frozenset(pair) not in trace.inputs
    return {"through": len(trace.raw), "pair": pair, "would_target": old_arrival,
            "old_arrival_present": present, "offered_under_changed_rule": False,
            "offered_if_reverse_unsuppressed": not present}


def other_trial_controls(trace, pattern, roots, v, u, variable):
    raw = active(trace)
    a = pattern.finishing
    result = {}
    if v[1] == 4 and variable:
        zero = trace.name(("V", 4, 0))
        result["V_zero_trial"] = {"reading": trial(raw, a, roots, zero, trace.name(u), True),
                                  "legal": False}
    return result


def check_offguide(start):
    trace = Trace(cyclic=start == 5).line(2)
    advance_previous(trace, 4, "early")
    arriving = trace.walk(("A", 1, 5), ("A", 4, 14))
    v = trace.walk(("V", 4, 0), ("V", 4, 14))
    before = active(trace)
    pattern, roots, _ = current_requirements(trace, before, v)
    vn, un = map(trace.name, (v, arriving))
    input_reading = binding(before, (pattern.finishing, *sorted(roots), un), False)
    trial_reading = trial(before, pattern.finishing, roots, vn, un, False)
    x = old_meet(trace, v, arriving)
    raw = active(trace)
    x_name = trace.name(x)
    output_reading = binding(raw, (pattern.finishing, *sorted(roots), x_name), False)
    reverse_trial = trial(raw, pattern.finishing, roots, vn, x_name, False)
    assert arriving in trace.names and meeting(v, x) == arriving
    return {"rows": raw, "before": len(before), "old_meeting_pair": (vn, un), "old_target": x,
            "ordinary_pair_legal": True, "guide_input_reading": input_reading, "guide_trial": trial_reading,
            "offguide_product_reading": output_reading, "reverse_trial_as_guide": reverse_trial}


def build(start, schedule, last):
    variable, u_mode, v_mode = SCHEDULES[schedule]
    trace = Trace(cyclic=start == 5).line(2)
    fixtures = []
    stops = {}
    for t in (1 << n for n in range(2, last.bit_length())):
        e, j, x = selected(t)
        g = j // t
        guide_v = ("V", t, j)
        old_y = ("A" if x[0] == "B" else "B", t, j)
        u = advance_previous(trace, t, u_mode)
        v = trace.walk(("V", t, 0), ("V", t, v_count(t, j, v_mode)))
        assert variable or v == guide_v
        assert v[2] > 0 and u != v and x not in trace.names
        raw = active(trace)
        pattern, roots, h = current_requirements(trace, raw, v)
        assert pattern.makers == {trace.name(tag): frozenset(birth.knots[0][:2]) for tag, birth in trace.birth.items()}
        assert h == trace.name(("H", t, 0))
        assert roots == {trace.name(("A", 1, 5)), *(trace.name(selected(1 << n)[2]) for n in range(t.bit_length() - 1))}
        vn, un = map(trace.name, (v, u))
        assert un not in roots and un in pattern.makers and vn in pattern.makers and frozenset((vn, un)) not in trace.inputs
        earlier = binding(raw, (trace.a, *sorted(roots), un), True)
        widened = trial(raw, trace.a, roots, vn, un, True)
        control = other_trial_controls(trace, pattern, roots, v, u, variable)
        alternative = None
        previous_choices = [tag for tag in trace.birth if tag[0] == u[0] and t // 2 < tag[1] < u[1]
                            and tag[2] == u[2] - (u[1] - tag[1]) * (9 if u[0] == "B" else 3)]
        if previous_choices:
            rival, = sorted(previous_choices, key=lambda tag: tag[1])[-1:]
            alternate = trace.name(rival)
            assert frozenset((alternate, vn)) not in trace.inputs
            alternative = {"pair": (vn, alternate), "reading": binding(raw, (trace.a, *sorted(roots), alternate), True)}
        info = {"T": t, "before": len(raw), "pair": (vn, un), "target": x, "S": sorted(roots),
                "old_arrival": trace.names.get(old_y), "V": vn, "u": un,
                "earlier_input_reading": earlier, "trial_reading": widened, "controls": control}

        trace.finish("meet", (v, u), x)
        claim, finish = trace.birth[x].knots
        info.update({"claim": claim, "finish": finish, "pending": len(raw) + 1,
                     "finished": len(raw) + 2, "X": trace.name(x)})
        if alternative is not None:
            alternative.update({"pending_prefix": len(raw) + 1, "finished_prefix": len(raw) + 2,
                                "target_occupied_at_both": True})
            info["alternative_same_target"] = alternative

        assert trace.walk(("V", t, 0), guide_v) == guide_v
        info["reverse_control"] = reverse_control(trace, t, x, guide_v)
        g_source = (f"G{e}", 1 + e, g * (1 + e))
        guide = trace.walk(g_source, (f"G{e}", t, j))
        p = old_meet(trace, guide, guide_v)
        q = old_meet(trace, x, p)
        r = old_meet(trace, q, guide)
        for i in range(t, 2 * t):
            final_h = trace.advance(("H", i, 0), x if i == t else r)
            if i == t + 1:
                stops[t] = len(trace.raw)
            r = trace.advance(r)
        next_v = old_meet(trace, r, final_h)
        assert next_v == ("V", 2 * t, 0)
        trace.advance(next_v)
        first = trace.advance(x)
        assert trace.birth[first].inputs == (x, u)
        info["first_advance"] = {"name": trace.name(first), "helper": un, "knots": trace.birth[first].knots}
        fixtures.append(info)
    return trace, fixtures, stops


def r_name(trace, p, i):
    e, j, _ = selected(p)
    return trace.name((f"R{e}", p + i, j - (j // p) * i))


def hidden(trace, t, old_v4):
    s = [trace.name(("H", 1, 0)), trace.name(("A", 1, 5))]
    s += [trace.name(("V", p, selected(p)[1])) for p in (1, 2)]
    s.append(old_v4)
    for p in (1 << k for k in range(t.bit_length() - 1)):
        s.extend(r_name(trace, p, i) for i in range(1, min(p, 3)))
    return (*s, trace.name(("H", t + 1, 0)), r_name(trace, t, 1), trace.name(("H", t + 2, 0)))


def hidden_reading(raw, a, names, expect_binding):
    assert len(set(names)) == len(names)
    contents = []
    with binary_solver(raw) as solver:
        for sign in (0, 1):
            actual = set()
            for word in words(len(names)):
                *s, u, d, w = (bit ^ sign for bit in word)
                expected = (not expect_binding or not all(s) or u) and (not (u and d) or w)
                got = possible(solver, (a, *names), (sign, *word))
                assert got == bool(expected), (names, sign, word, expected, got)
                if got:
                    actual.add(word)
            contents.append(actual)
    missing = set(words(len(names))) - (contents[0] | contents[1])
    base = (0,) * (len(names) - 3) + (1, 1, 0)
    two = {base, tuple(1 - b for b in base)}
    assert missing == (two if expect_binding else set())
    masks = tuple(sorted(map(spell, missing)))
    if missing:
        CANONICAL.check_knot(len(names), masks)
    return {"names": names, "allowed": (1 << len(names)) - len(missing), "missing": masks,
            "signed_counts": [len(table) for table in contents],
            "signed_sha256": [hashlib.sha256("\n".join(sorted(map(spell, table))).encode("ascii")).hexdigest()
                              for table in contents], "canonical_checked": bool(missing)}, sorted(two)


def check_omissions(trace, raw, t, names, cuts_to_read, expect_binding):
    written = set(raw)
    result = {}
    for p in (1 << k for k in range(t.bit_length())):
        e, j, x = selected(p)
        targets = (("X", x), ("H_use", ("H", p + 1, 0)), ("Q_use", (f"Q{e}", p, j)))
        for kind, tag in targets:
            retained = kind == "Q_use" and expect_binding
            individual = []
            for knot in trace.birth[tag].knots:
                assert knot in written
                with binary_solver(written - {knot}) as solver:
                    signs = [[a for a in (0, 1) if possible(solver, (trace.a, *names), (a, *word))]
                             for word in cuts_to_read]
                assert all(bool(s) == (not retained) for s in signs), (t, p, kind, knot, signs)
                individual.append({"omitted": knot, "a_for_each_control_word": signs})
            result[f"{kind}_{p}"] = {"all_words": not retained, "by_knot": individual}
    return result


def check_pending_and_relabel(rows, choices):
    result = []
    for choice in choices:
        _, _, private = choice["claim"]
        pending = STATIC.decode(rows[:choice["pending"]])
        finished = STATIC.decode(rows[:choice["finished"]])
        assert pending.claims[private].inputs == finished.claims[private].inputs == frozenset(choice["pair"])
        assert pending.claims[private].output is None
        assert finished.claims[private].output == choice["X"]
        assert choice["X"] not in pending.makers
        result.append({"T": choice["T"], "claim_and_finish_separately_decoded": True})
    first = choices[0]
    raw = rows[:first["before"]]
    decoded = STATIC.decode(raw)
    names = sorted({v for row in raw for v in row})
    moved = names[:]
    rng = random.Random(202612110409)
    rng.shuffle(moved)
    rename = dict(zip(names, moved, strict=True))
    scrambled = [tuple(rename[v] for v in reversed(row)) for row in reversed(raw)]
    rng.shuffle(scrambled)
    renamed = STATIC.decode(scrambled)
    assert renamed.finishing == rename[decoded.finishing]
    assert renamed.makers == {rename[v]: frozenset(rename[u] for u in inputs)
                              for v, inputs in decoded.makers.items()}
    roots = {rename[v] for v in first["S"]}
    u, v = (rename[first[k]] for k in ("u", "V"))
    binding(scrambled, (renamed.finishing, *sorted(roots), u), True)
    trial(scrambled, renamed.finishing, roots, v, u, True)
    result[0]["renamed_and_shuffled_before_claim"] = True
    return result


def run(start, schedule, limit):
    trace, choices, stops = build(start, schedule, limit)
    rows = active(trace)
    chosen_v = choices[0]["V"]
    old_v = trace.name(("V", 4, 20))
    observations, comparisons = {}, {}
    for t, stop in stops.items():
        raw = rows[:stop]
        measures = {"ordinary": hidden(trace, t, old_v), "chosen_V4": hidden(trace, t, chosen_v)}
        observations[t] = {"through": stop, **measures}
        comparisons[t] = {}
        for label, names in measures.items():
            needed = label == "chosen_V4" or chosen_v == old_v
            if label == "chosen_V4" and names == measures["ordinary"]:
                comparisons[t][label] = comparisons[t]["ordinary"]
                continue
            table, control_words = hidden_reading(raw, trace.a, names, needed)
            comparisons[t][label] = {"reading": table,
                                     "cut_words": list(map(spell, control_words)),
                                     "individual_omissions": check_omissions(trace, raw, t, names, control_words, needed)}
    result = {"start": start, "schedule": schedule, "old_V4": old_v, "chosen_V4": chosen_v, "targets": comparisons,
              "choice_state_checks": check_pending_and_relabel(rows, choices)}
    if schedule == "early_both":
        result["offguide_control"] = check_offguide(start)
        reverse = choices[0]["reverse_control"]
        old = rows[:reverse["through"]]
        pattern = STATIC.decode(old)
        left, right = reverse["pair"]
        private = max(max(row) for row in old) + 1
        would_write = [(left, right, private), (private, pattern.finishing, private + 1)]
        restored = STATIC.decode([*old, *would_write])
        assert restored.makers[private + 1] == frozenset((left, right)) and reverse["offered_if_reverse_unsuppressed"]
        result["reverse_if_unsuppressed"] = {"through": reverse["through"], "typed_target": reverse["would_target"],
                                            "proposed_knots": would_write, "old_arrival_absent": True}
    return {"start": start, "schedule": schedule, "variable_v": SCHEDULES[schedule][0],
            "rows": rows, "choices": choices, "observations": observations}, result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--prefixes", type=pathlib.Path)
    args = p.parse_args()
    runs = ((5, "early_both", 4),) if args.pilot else [(c, s, 16) for c in (5, 6) for s in SCHEDULES]
    checked = [run(core, schedule, limit) for core, schedule, limit in runs]
    if args.prefixes is not None:
        args.prefixes.write_text(json.dumps({"schema": 1, "cases": [prefix for prefix, _ in checked]},
                                           sort_keys=True, separators=(",", ":")) + "\n")
    print(json.dumps([result for _, result in checked], sort_keys=True, separators=(",", ":")))
