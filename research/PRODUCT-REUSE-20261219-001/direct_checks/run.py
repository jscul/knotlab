"""Literal one-original-payer route and the two final pair controls."""

import argparse
import json
import sys
import time
from itertools import product
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "separate_checks"))
from literal import (
    State, factors, fixed_word, live_menu, named_price, project_counts,
    read_named, resources, seed, words,
)


def event(state, pair, stage):
    steps = []
    issued = state.birth(pair, steps, stage)
    return issued, {
        "step": steps[0], "even_odd": project_counts(state.root, issued) if issued else None,
        "menu": live_menu(state.root),
    }


def setup(start, original):
    state = start.copy()
    x, x_trace = event(state, original[:2], "first double X")
    u, u_trace = event(state, (original[2], x[0]), "one original with X for U")
    t, t_trace = event(state, x[1:3], "double X2 and X3 for T")
    assert x and u and t
    return state, {
        "R": original[3:], "X": x[3:], "U": u, "T": t,
        "original_E": original, "original_X": x,
    }, {"X": x_trace, "U": u_trace, "T": t_trace}


def triple_relation(state, r, x):
    support = []
    exterior_roots = set()
    for bits in product((0, 1), repeat=6):
        exterior = fixed_word(state.root, tuple(zip(r + x, bits)))
        if exterior:
            exterior_roots.add(exterior)
            support.append("".join(map(str, bits)))
    return {
        "missing_words": support,
        "distinct_supporting_exterior_tables": len(exterior_roots),
        "even_odd": project_counts(state.root, r + x),
    }


def continuation(start, groups, order, slot=0):
    state = start.copy()
    readings, outputs = {}, {}
    steps = []
    for name in order:
        state, record = read_named(state, groups[name])
        readings[name] = record
        steps.extend(record["steps"])
        if not record["pays"]:
            return {"readers": readings, "named_price": named_price(steps)}
    r, x = groups["R"], groups["X"]
    before = triple_relation(state, r, x)
    current = (r[slot], x[slot])
    issued, outputs["one_payer"] = event(state, current, "R-X cross")
    steps.append(outputs["one_payer"]["step"])
    if issued:
        outputs["one_payer"]["factors"] = factors(state.root)
        for role, names in (("R_pair", r), ("X_pair", x)):
            payers = tuple(n for n in names if n not in current)
            _, outputs[role] = event(state, payers, role)
            steps.append(outputs[role]["step"])
            if not outputs[role]["step"]["issued"]:
                break
        outputs["final_factors"] = factors(state.root)
    return {
        "readers": readings, "before_cross": before, "outputs": outputs,
        "named_price": named_price(steps), "steps": steps,
    }


def conditioned(start, issue, sign):
    ones = {3} if sign == 0 else {3, 4}
    exterior = tuple((n, n in ones) for n in range(3, 9))
    section = State(fixed_word(start.root, exterior), start.fresh, price_draws=False)
    assert project_counts(section.root, issue) == ((30, 0) if sign == 0 else (0, 32))
    cut, groups, preparation = setup(section, issue)
    return {
        "entrance_parity": sign, "exterior_ones": sorted(ones), "preparation": preparation,
        "continuation": continuation(cut, groups, ("U", "T")),
    }


def run(pilot):
    start, original, opening = seed(isolated=True)
    cut, groups, preparation = setup(start, original)
    main = continuation(cut, groups, ("U", "T"))
    result = {"opening": opening, "groups": groups, "preparation": preparation, "main": main}
    if pilot:
        return result
    result["controls"] = {
        "no_readers": continuation(cut, groups, ()),
        "U_only": continuation(cut, groups, ("U",)),
        "T_only": continuation(cut, groups, ("T",)),
        "reverse_read_order": continuation(cut, groups, ("T", "U")),
        "other_cross_slot": continuation(cut, groups, ("U", "T"), slot=2),
    }
    open_start, open_issue, open_seed = seed()
    open_cut, open_groups, open_preparation = setup(open_start, open_issue)
    result["open_entrance"] = {
        "opening": open_seed, "groups": open_groups, "preparation": open_preparation,
        "continuation": continuation(open_cut, open_groups, ("U", "T")),
    }
    result["fixed_exteriors"] = [conditioned(open_start, open_issue, sign) for sign in (0, 1)]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    began = time.monotonic()
    output = run(args.pilot)
    output["resources"] = resources(began)
    print(json.dumps(output, separators=(",", ":")))


if __name__ == "__main__":
    main()
