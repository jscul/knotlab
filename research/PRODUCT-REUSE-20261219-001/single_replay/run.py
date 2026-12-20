"""Literal replay of the two matched selectors on the one-payer route."""

import argparse
import hashlib
import importlib.util
import json
import sys
import time
from fractions import Fraction
from math import prod
from pathlib import Path


SCOPE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCOPE / "separate_checks"))
from literal import (
    factors, fixed_word, live_menu, named_price, project_counts, read_named, resources,
    seed, words,
)


def load(relative, name):
    path = SCOPE / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


previous_gates = load("replay/run.py", "product_reuse_gate_record")
previous_transfer = load("direct_checks/run.py", "single_payer_transfer_record")


def selector(start, source, within):
    state, issues, preparation = previous_gates.or_birth(start, source, within)
    read_state, reading = read_named(state, issues["D"])
    return read_state, {"issues": issues, "preparation": preparation, "reader": reading}


def event(start, pair, stage):
    state = start.copy()
    steps = []
    issued = state.birth(pair, steps, stage)
    return state, issued, {"steps": steps, "price": named_price(steps), "pays": bool(issued)}


def cases_from(start, groups, settings):
    state = start.copy()
    choices = {}
    for role, within in zip(("U", "T"), settings):
        state, choices[role] = selector(state, groups[role], within)
        if not choices[role]["reader"]["pays"]:
            return state, (), {"selectors": choices, "failed_stage": role}
    pre_cross = previous_transfer.triple_relation(state, groups["R"], groups["X"])
    state, new, target = event(state, (groups["R"][0], groups["X"][0]), "R-X transfer")
    row = {"selectors": choices, "residual_relation": pre_cross, "target": target,
           "issue": new, "menu": live_menu(state.root), "factors": factors(state.root)}
    if new:
        row["missing_even_odd"] = project_counts(state.root, new)
        _, row["reader"] = read_named(state, new)
    return state, new, row


def prior_steps(preparation, row):
    return [r["step"] for r in preparation.values()] + selector_steps(row)


def selector_steps(row):
    return [step for selector in row["selectors"].values()
            for stage in ("preparation", "reader") for step in selector[stage]["steps"]]


def fixed_sections(start, state, row, preparation):
    past = prior_steps(preparation, row) + row["target"]["steps"]
    records = []
    for sign, exterior in ((0, {3}), (1, {3, 4})):
        fixed = tuple((n, n in exterior) for n in range(3, 9))
        original = fixed_word(start.root, fixed)
        cut, pays = previous_gates.section_trace(original, start.fresh, past)
        assert all(pays) and len(pays) == len(past)
        assert cut == fixed_word(state.root, fixed)
        _, later = previous_gates.section_trace(
            cut, start.fresh+6*len(past), row["reader"]["steps"]
        )
        records.append({
            "entrance_sign": sign, "exterior_ones": sorted(exterior),
            "target_support": project_counts(cut, row["issue"]), "reader_payments": later,
        })
    return records


def intact_companions(state, exclude):
    by_origin = {}
    for name in words.labels(state.root):
        by_origin.setdefault(words.issue(name), []).append(name)
    issues = (tuple(sorted(names)) for _, names in sorted(by_origin.items()) if len(names) == 6)
    return [names for names in issues if names != exclude]


def companion_tests(state, new, groups):
    intact = []
    for issue in intact_companions(state, new):
        _, readout = read_named(state, issue)
        intact.append({"issue": issue, "support": project_counts(state.root, issue), "reader": readout})
    new_births = []
    for role in ("R", "X"):
        work, child, trace = event(state, groups[role][1:], f"remaining {role} pair")
        record = {"role": role, "payment": trace}
        if child:
            _, readout = read_named(work, child)
            record.update(issue=child, support=project_counts(work.root, child), reader=readout)
        new_births.append(record)
    return {"intact": intact, "remaining_pairs": new_births}


def reuse_test(state, new, copying):
    cut, issues, preparation = previous_gates.and_birth(state, new, copying)
    _, reading = read_named(cut, issues["D"])
    return {
        "copy": copying, "original": new, "actual_product": issues["D"],
        "preparation": preparation, "reader": reading,
    }


def execute(mode):
    start, original, opening = seed(isolated=mode != "open")
    before, groups, preparation = previous_transfer.setup(start, original)
    rows = {}
    roster = ["11"] if mode == "pilot" else [f"{n:02b}" for n in range(4)]
    for key in roster:
        print(f"{mode} U-within={key[0]} T-within={key[1]}", file=sys.stderr, flush=True)
        state, new, row = cases_from(before, groups, (bit == "1" for bit in key))
        if new:
            path = [*opening["steps"], *prior_steps(preparation, row), *row["target"]["steps"]]
            prefix = prod(Fraction(step["price"]) for step in path)
            row["from_seed_through_target"] = str(prefix)
            row["from_seed_through_reader"] = str(prefix*Fraction(row["reader"]["price"]))
            if mode == "open":
                row["fixed_exteriors"] = fixed_sections(start, state, row, preparation)
            if mode == "companions":
                row["companions"] = companion_tests(state, new, groups)
            if mode in ("pilot", "reuse"):
                row["reuse"] = [reuse_test(state, new, copying)
                                for copying in ((True,) if mode == "pilot" else (False, True))]
        rows[key] = row
    return {"mode": mode, "source": original, "groups": groups,
            "opening": opening, "preparation": preparation, "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "even", "open", "companions", "reuse"))
    args = parser.parse_args()
    began = time.monotonic()
    results = execute(args.mode)
    results["resources"] = resources(began)
    results["resources"]["closed_source_hashes"] = {
        relative: hashlib.sha256((SCOPE / relative).read_bytes()).hexdigest()
        for relative in ("replay/run.py", "direct_checks/run.py", "separate_checks/literal.py")
    }
    print(json.dumps(results, separators=(",", ":")))


if __name__ == "__main__":
    main()
