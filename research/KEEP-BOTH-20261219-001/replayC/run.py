"""Replay two successive products on the four earlier matched histories."""

import argparse
import hashlib
import importlib.util
import json
import sys
import time
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path


SCOPE = Path(__file__).resolve().parents[1]
SIBLING_STUDY = SCOPE.parent / "PRODUCT-REUSE-20261219-001"
ARCHIVE = SCOPE / "replayA/m2.json"
GATES = SIBLING_STUDY / "replay/run.py"
sys.path.insert(0, str(SCOPE / "replayA"))
from literal_parts import (
    fixed_word, ledger, named_price, project, require, resources, seed_check_and_state,
)
from literal import mixed_reference
from replay import read


spec = importlib.util.spec_from_file_location("keep_both_previous_gates", GATES)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)


def previous_cut(data, choices):
    """Reconstruct the original cut rather than using an assigned open six."""
    state, first_check = seed_check_and_state()
    row = data["rows"][choices]
    steps = []
    for old in data["preparation"]["steps"] + row["through_F"]["steps"]:
        require(state, tuple(old["pair"]), steps, old["stage"])
    assert json.loads(json.dumps(steps)) == data["preparation"]["steps"] + row["through_F"]["steps"]
    assert json.loads(json.dumps(ledger(state))) == row["after_F"]
    p, q, r, s, f = [tuple(g) for g in row["words"]["groups"]]
    assert f == tuple(row["F"])
    return state, f, ((p, q), (r, s)), {
        "twelve": first_check, "steps": steps, "price": named_price(steps),
        "F": f, "old_marks": ((p, q), (r, s)), "menu": ledger(state),
    }


def trial(start, pair, kind):
    cut = start.copy()
    steps = []
    new = cut.birth(pair, steps, kind)
    return {"pays": bool(new), **steps[0]}


def read_odd_in_place(state, issue):
    steps = []
    pays = read(state, issue, steps)
    return {"issue": issue, "steps": steps, "price": named_price(steps), "pays": pays}


def odd_reader(start, issue):
    return read_odd_in_place(start.copy(), issue)


def projection(state, groups, expected):
    bits, actual = project(state, groups)
    rows = {tuple(mask >> i & 1 for i in range(len(groups))) for mask in bits}
    expected = set(expected)
    factors = [mixed_reference([g]) for g in groups]
    expected_words = sum(prod(opts[value] for opts, value in zip(factors, row)) for row in expected)
    constants = []
    for i, group in enumerate(groups):
        factor = state.at(group[0])
        assert set(group) <= factor.names
        if any(fixed_word(factor.root, tuple((n, v) for n in group)) for v in (0, 1)):
            constants.append(i)
    return {
        "groups": groups, "rows": sorted(rows), "missing_words": actual,
        "expected_missing_words": expected_words, "predicted_signs": rows == expected,
        "groups_admitting_constants": constants,
    }


def local_marks(bits):
    return [((0, 1), (1, 0), (0, 0)) if bit=="1" else ((0, 1), (1, 0)) for bit in bits]


def previous_signs(choices):
    for marks in product(*local_marks(choices)):
        flat = tuple(p for pair in marks for p in pair)
        h = sum(pair == (0, 0) for pair in marks) % 2
        yield flat, h


def reading_through(state, heading, issue, marks):
    return {
        "odd": odd_reader(state, issue),
        "with_each_mark": [
            [trial(state, (issue[0], group[0]), f"{heading} with mark {i+1}")
             for group in unit]
            for i, unit in enumerate(marks)
        ],
    }


def copy_clear(state, f, marks, choices, copying):
    product_state = state.copy()
    steps = []
    products = prior.and_match(product_state, f, copying, steps)
    prior.finish_and(product_state, products, steps)
    g = products["D"]
    expected = [flat+(d,) for flat, h in previous_signs(choices) for d in range((h if copying else 0)+1)]
    old_fours = [group for unit in marks for group in unit]
    joint = projection(product_state, [*old_fours, g], expected)
    return {
        "copy": copying, "G": g, "G_payers": steps[-1]["pair"], "steps": steps,
        "price": named_price(steps), "menu": ledger(product_state), "G_odd_and_marks": joint,
        "G_readings": reading_through(product_state, "G", g, marks),
        "B3_without_G": [
            trial(product_state, (products["B"][2], unit[0][0]), "B3 companion reading")
            for unit in marks
        ],
        "X3_without_G": [
            trial(product_state, (products["X"][2], unit[0][0]), "X3 companion reading")
            for unit in marks
        ],
    }


def choose_new(state, issue, within):
    steps = []
    a = require(state, issue[:2], steps, "new selector L")
    b = require(state, issue[2:4], steps, "new selector M")
    pairs = ((a[0], a[1]), (b[1], b[0])) if within else ((a[0], b[0]), (b[1], a[1]))
    x, y = [require(state, pair, steps, label) for pair, label in zip(pairs, ("new selector X", "new selector Y"))]
    d = require(state, issue[4:], steps, "new selector D")
    readings = [read_odd_in_place(state, child) for child in (d, x, y)]
    assert all(row["pays"] for row in readings)
    steps.extend(step for row in readings for step in row["steps"])
    return (a[2:], b[2:]), steps, readings


def serial_return(state, f, old, choices):
    new = state.copy()
    steps = []
    p, q, c = [require(new, f[i:i+2], steps, "double the original F") for i in (0, 2, 4)]
    crossings = [require(new, (p[i], q[i]), steps, "early sibling cross") for i in range(3)]
    latest, selector_steps, selector_readers = choose_new(new, crossings[0], choices[2]=="1")
    steps.extend(selector_steps)
    unused = [read_odd_in_place(new, issue) for issue in crossings[1:]]
    assert all(row["pays"] for row in unused)
    steps.extend(step for row in unused for step in row["steps"])
    h = require(new, (p[3], q[3]), steps, "fourth sibling cross")
    marks = (*old, latest)
    expected = []
    for flat, entrance in previous_signs(choices[:2]):
        for tail in local_marks(choices[2])[0]:
            for c_sign in range(entrance+1):
                h_sign = entrance ^ c_sign ^ (tail == (0, 0))
                expected.append((*flat, *tail, c_sign, int(h_sign)))
    joint = projection(new, [*[group for unit in marks for group in unit], c, h], expected)
    return {
        "H": h, "C": c, "H_payers": steps[-1]["pair"], "steps": steps,
        "price": named_price(steps), "early_crossing_issues": crossings,
        "new_selector_readers": selector_readers, "unused_crossing_readers": unused,
        "menu": ledger(new), "words": joint, "old_and_new_marks": marks,
        "H_readings": reading_through(new, "H", h, marks),
        "C_readings": reading_through(new, "C", c, marks),
        "H_with_C": trial(new, (h[0], c[0]), "new product with third sibling"),
    }


def execute(mode, choice):
    data = json.loads(ARCHIVE.read_text())
    print(f"{mode} {choice}", file=sys.stderr, flush=True)
    state, f, marks, receipt = previous_cut(data, choice[:2])
    result = {"mode": mode, "choice": choice, "A_cut": receipt}
    if mode=="gates":
        result["branches"] = [copy_clear(state, f, marks, choice, copying) for copying in (False, True)]
        for row in result["branches"]:
            prefix = Fraction(receipt["price"])*Fraction(row["price"])
            row["price_from_seed_through_G"] = str(prefix)
            row["price_from_seed_through_reader"] = str(prefix*Fraction(row["G_readings"]["odd"]["price"]))
    else:
        result["return"] = serial_return(state, f, marks, choice)
        row = result["return"]
        prefix = Fraction(receipt["price"])*Fraction(row["price"])
        row["price_from_seed_through_H"] = str(prefix)
        row["price_from_seed_through_reader"] = str(prefix*Fraction(row["H_readings"]["odd"]["price"]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("gates", "return"))
    parser.add_argument("--case", required=True)
    args = parser.parse_args()
    if len(args.case) != (2 if args.mode=="gates" else 3) or set(args.case)-{"0", "1"}:
        parser.error("supply one bit per selector")
    began = time.monotonic()
    result = execute(args.mode, args.case)
    result["resources"] = resources(began)
    result["resources"]["archived_A_sha256"] = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    result["resources"]["prior_copy_clear_sha256"] = hashlib.sha256(GATES.read_bytes()).hexdigest()
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
