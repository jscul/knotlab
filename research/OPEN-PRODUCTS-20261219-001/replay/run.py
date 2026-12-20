"""Literal named replay of the fourth sibling crossing and its aftermath."""

import argparse
import hashlib
import importlib.util
import json
import sys
import time
from fractions import Fraction
from functools import cache
from itertools import product
from math import prod
from pathlib import Path


PREVIOUS = Path(__file__).resolve().parents[2] / "PRODUCT-REUSE-20261219-001"
sys.path.insert(0, str(PREVIOUS / "separate_checks"))
from literal import (
    count, demand, fixed_word, live_menu, named_price, project_counts, read_named,
    resources, seed, words,
)
from replay import read_prefix


GATES_PATH = PREVIOUS / "replay/run.py"
spec = importlib.util.spec_from_file_location("open_products_previous_gates", GATES_PATH)
gates = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gates)


def sections(root, a, b):
    """Check all weight representatives, then compare common exterior tables."""
    for issue in (a, b):
        assert all(words.swap(root, issue[0], name) for name in issue[1:])
    signs = {}
    for first, second in product(range(1, 6), repeat=2):
        fixed = [(name, i < first) for i, name in enumerate(a)]
        fixed.extend((name, i < second) for i, name in enumerate(b))
        exterior = fixed_word(root, fixed)
        key = f"{first%2}{second%2}"
        if key in signs:
            assert exterior == signs[key]
        signs[key] = exterior
    return {
        "exterior_support_counts": {key: count(value) for key, value in sorted(signs.items())},
        "common_even_even_and_odd_odd_exteriors": count(words.intersect(signs["00"], signs["11"])),
    }


def trial(start, pair, stage):
    state = start.copy()
    steps = []
    issued = state.birth(pair, steps, stage)
    details = {"steps": steps, "price": named_price(steps), "pays": bool(issued)}
    if issued:
        details["issue"] = issued
        details["even_odd"] = project_counts(state.root, issued)
    return state, issued, details


def relay(start, issue, sibling_pair="AB", omitted=()):
    cut = start.copy()
    doubles = []
    siblings = {
        role: demand(cut, issue[2*i:2*i+2], doubles, f"double for {role}")
        for i, role in enumerate("ABC")
    }
    first, second = (siblings[role] for role in sibling_pair)
    joint = sections(cut.root, first, second)
    individual = {key: project_counts(cut.root, value) for key, value in siblings.items()}
    crossings = []
    crosses = [
        demand(cut, (first[i], second[i]), crossings, f"sibling cross {i+1}") for i in range(3)
    ]
    intermediate = []
    for i, child in enumerate(crosses, 1):
        if i in omitted:
            continue
        cut, record = read_named(cut, child)
        intermediate.append({"cross": i, "issue": child, **record})
        if not record["pays"]:
            return cut, cut, {
                "sibling_pair": sibling_pair, "omitted": omitted, "siblings": siblings,
                "joint": joint, "individual": individual, "doubles": doubles,
                "crosses": crossings, "intermediate": intermediate, "refused_reader": i,
            }
    fourth = (first[3], second[3])
    after, new, record = trial(cut, fourth, "fourth sibling cross")
    trace = {
        "sibling_pair": sibling_pair, "omitted": omitted, "siblings": siblings,
        "joint": joint, "individual": individual, "doubles": doubles, "crosses": crossings,
        "intermediate": intermediate, "fourth": record,
        "remaining_pairs": [first[4:], second[4:]], "menu_after_fourth": live_menu(after.root),
    }
    if new:
        _, trace["output_reader"] = read_named(after, new)
    return cut, after, trace


def relay_prefix(trace):
    return [*trace["doubles"], *trace["crosses"],
            *(step for reader in trace["intermediate"] for step in reader["steps"]),
            *trace["fourth"]["steps"]]


def full_prices(seed_trace, gate, relay_trace):
    if "fourth" not in relay_trace:
        return
    steps = [*seed_trace["steps"], *gate["steps"], *relay_prefix(relay_trace)]
    pay = prod(Fraction(s["price"]) for s in steps)
    relay_trace["from_seed_through_fourth"] = str(pay)
    if "output_reader" in relay_trace:
        relay_trace["from_seed_through_reader"] = str(pay*Fraction(relay_trace["output_reader"]["price"]))


def fixed_exteriors(start, gate, trace, state):
    earlier = [*gate["steps"], *relay_prefix(trace)]
    rows = []
    for sign, ones in ((0, {3}), (1, {3, 4})):
        fixed = tuple((name, name in ones) for name in range(3, 9))
        initial = fixed_word(start.root, fixed)
        root, allowed = gates.section_trace(initial, start.fresh, earlier)
        assert all(allowed) and len(allowed) == len(earlier)
        assert root == fixed_word(state.root, fixed)
        child_reader = trace["output_reader"]["steps"]
        _, read_steps = gates.section_trace(root, state.fresh, child_reader)
        rows.append({
            "seed_issue_parity": sign, "exterior_ones": sorted(ones),
            "fourth_issue_even_odd": project_counts(root, trace["fourth"]["issue"]),
            "reader_payments": read_steps,
        })
    return rows


def flips_both(root, first, second):
    """Independently find a common exterior for opposite payer assignments."""
    flip = {first, second}
    lowest = min(flip)

    @cache
    def visit(left, right):
        if not left or not right:
            return False
        name, zero, one = words.nodes[left]
        other, z, o = words.nodes[right]
        assert name == other
        if name < lowest:
            return words.common(left, right)
        if name in flip:
            return visit(zero, o) or visit(one, z)
        return visit(zero, z) or visit(one, o)

    answer = visit(root, root)
    visit.cache_clear()
    return answer


def audit_final_pair(state, issue, row):
    check, prefix = state.copy(), []
    pair = read_prefix(check, issue, prefix)
    assert pair == row["pair"]
    adjacency = words.menu(check.root)[0]
    partner_lists = []
    for payer in pair:
        hits = [other for other in sorted(adjacency) if other != payer
                and flips_both(check.root, payer, other)]
        assert hits == list(words.positions(adjacency[payer]))
        partner_lists.append(hits)
    assert [len(hits) for hits in partner_lists] == row["degrees"]
    eligible = sum(bool(mask) for mask in adjacency.values())
    assert eligible == row["eligible"]
    return {"pair": pair, "partner_lists": partner_lists, "eligible": eligible,
            "matched_named_menu": True}


def companion_probes(before, after, trace):
    unused = next(role for role in "ABC" if role not in trace["sibling_pair"])
    issue = trace["siblings"][unused]
    after_companion, before_read = read_named(before, issue)
    _, after_read = read_named(after, issue)
    result = {
        "unused_sibling": unused,
        "odd_before_fourth": before_read,
        "odd_after_fourth": after_read,
        "post_fourth_projection": project_counts(after.root, issue),
        "remainder_tests": {},
    }
    if before_read["pays"]:
        trial_state, new, result["fourth_after_reading_unused"] = trial(
            after_companion, trace["fourth"]["steps"][0]["pair"], "fourth cross after unused sibling read"
        )
        if new:
            _, result["fourth_after_reading_unused"]["reader"] = read_named(trial_state, new)
    first, second = trace["remaining_pairs"]
    candidates = {
        "first pair": first, "second pair": second, "between pairs": (first[0], second[0]),
        "first with unused": (first[0], issue[0]), "second with unused": (second[0], issue[0]),
    }
    for key, pair in candidates.items():
        cut, fresh, record = trial(after, pair, key)
        if fresh:
            _, record["reader"] = read_named(cut, fresh)
        result["remainder_tests"][key] = record
    return result


def run(mode, only):
    start, source, seed_trace = seed(isolated=mode == "even")
    rows = {}
    treatments = ["copy"] if mode in ("pilot", "mini") else ["clear", "copy"]
    if only is not None:
        treatments = [only]
    for treatment in treatments:
        print(f"{mode} {treatment}", file=sys.stderr, flush=True)
        born, old_roles, gate = gates.and_birth(start, source, treatment == "copy")
        if mode == "mini":
            # This clocks the first three crossings and the final price request.
            before, after, trace = relay(born, old_roles["D"], omitted=(2, 3))
        else:
            before, after, trace = relay(born, old_roles["D"])
        full_prices(seed_trace, gate, trace)
        row = {"D": old_roles["D"], "Copy_Clear": gate, "main": trace}
        rows[treatment] = row
        if mode == "main" and "output_reader" in trace:
            row["fixed_exteriors"] = fixed_exteriors(start, gate, trace, after)
            row["final_pair_audit"] = audit_final_pair(
                after, trace["fourth"]["issue"], trace["output_reader"]["steps"][-1]
            )
        if mode == "controls":
            row["alternate_siblings"] = {
                pair: relay(born, old_roles["D"], sibling_pair=pair)[-1] for pair in ("AC", "BC")
            }
            row["omitting_each_reader"] = {
                str(i): relay(born, old_roles["D"], omitted=(i,))[-1] for i in range(1, 4)
            }
            row["companions"] = companion_probes(before, after, trace)
        if mode == "repeat" and "output_reader" in trace:
            row["repeat"] = relay(after, trace["fourth"]["issue"])[-1]
    return {"mode": mode, "seed": seed_trace, "entrance": source,
            "entrance_even_odd": project_counts(start.root, source), "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("mini", "pilot", "main", "even", "controls", "repeat"))
    parser.add_argument("--only", choices=("copy", "clear"))
    args = parser.parse_args()
    began = time.monotonic()
    result = run(args.mode, args.only)
    result["resources"] = resources(began)
    result["resources"]["previous_gate_sha256"] = hashlib.sha256(GATES_PATH.read_bytes()).hexdigest()
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
