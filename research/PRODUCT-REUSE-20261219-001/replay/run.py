"""Literal replay of the common-payer OR and AND using their actual new issues."""

import argparse
import hashlib
import json
import resource
import sys
import time
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path


HELPERS = Path(__file__).resolve().parents[2] / "NEEDED-CHOICES-20261219-001/replay"
sys.path.insert(0, str(HELPERS))
from replay import (
    State, WORDS_SHA256, check_twelve, compare, count, d_projection, demand, live_menu,
    named_price, parity_counts, read, words,
)


def price_trace(steps):
    return {"steps": steps, "price": named_price(steps)}


def opening(isolated):
    state = State(words.seed(), 9)
    steps = []
    issue = demand(state, (1, 2), steps, "seed")
    check = check_twelve(state.root)
    if isolated:
        for i in range(4):
            demand(state, (3+i, 9+i), steps, "isolation cross")
        issue = demand(state, (7, 8), steps, "release")
        adj = words.menu(state.root)[0]
        issue_mask = sum(1 << name for name in issue)
        assert all(adj[name] == issue_mask ^ (1 << name) for name in issue)
        assert d_projection(state.root, [issue])["joint_signs"] == ["0"]
    return state, issue, {**price_trace(steps), "on_twelve": check, "menu": live_menu(state.root)}


def or_birth(start, issue, within):
    state = start.copy()
    steps = []
    a = demand(state, issue[:2], steps, "OR A")
    b = demand(state, issue[2:4], steps, "OR B")
    x_pair, y_pair = ((a[0], a[1]), (b[0], b[1])) if within else ((a[0], b[0]), (a[1], b[1]))
    x = demand(state, x_pair, steps, "OR X")
    y = demand(state, y_pair, steps, "OR Y")
    d = demand(state, issue[4:], steps, "OR D")
    return state, {"X": x, "Y": y, "D": d}, {
        **price_trace(steps), "within": within, "menu": live_menu(state.root),
        "D_support": d_projection(state.root, [d]),
    }


def and_match(state, issue, copying, steps, swap_c=False):
    a = demand(state, issue[:2], steps, "AND A")
    b = demand(state, issue[2:4], steps, "AND B")
    c = demand(state, issue[4:], steps, "AND C")
    c1, c2 = (c[1], c[0]) if swap_c else (c[0], c[1])
    if copying:
        payers = ((a[0], a[1]), (c1, b[0]), (b[1], c2))
    else:
        payers = ((a[0], b[0]), (c1, c2), (b[1], a[1]))
    x, y, z = [demand(state, pair, steps, f"AND {name}")
               for pair, name in zip(payers, "XYZ")]
    return {"A": a, "B": b, "C": c, "X": x, "Y": y, "Z": z}


def finish_and(state, issues, steps, omit=()):
    a, x = issues["A"], issues["X"]
    if "U" not in omit:
        issues["U"] = demand(state, (x[0], a[2]), steps, "AND U")
    if "V" not in omit:
        issues["V"] = demand(state, (x[1], a[3]), steps, "AND V")
    issues["D"] = demand(state, a[4:], steps, "AND D")


def and_birth(start, issue, copying, omit=(), swap_c=False):
    state = start.copy()
    steps = []
    issues = and_match(state, issue, copying, steps, swap_c)
    finish_and(state, issues, steps, omit)
    details = {
        **price_trace(steps), "copy": copying, "menu": live_menu(state.root),
        "D_support": d_projection(state.root, [issues["D"]]),
    }
    return state, issues, details


def reader(start, issue):
    state = start.copy()
    steps = []
    pays = read(state, issue, steps)
    return {**price_trace(steps), "pays": pays}


def probe(start, pairs, kind):
    state = start.copy()
    steps = []
    for pair in pairs:
        if not state.birth(pair, steps, kind):
            break
    return state, {**price_trace(steps), "pays": len(steps) == len(pairs) and bool(steps[-1]["issued"])}


def raw_probes(start, issues):
    """Independently restart both probes on the full, unmodified cut."""
    x, c, u = (issues[name] for name in ("X", "C", "U"))
    return {
        "X-C": probe(start, [(x[2], c[2])], "one X-C payment")[1],
        "three C-U": probe(start, list(zip(c[2:5], u[:3])), "three C-U payments")[1],
    }


def contains(root, word):
    while root > 1:
        name, zero, one = words.nodes[root]
        root = one if word >> name & 1 else zero
    return bool(root)


def pick_word(root, issue, odd):
    ones = set(issue[:1 if odd else 2])
    fixed = tuple(sorted(((n, n in ones) for n in issue), reverse=True))
    node = words.fixes(root, fixed)
    if not node:
        return None
    while node > 1:
        name, zero, one = words.nodes[node]
        if not zero:
            ones.add(name)
        node = zero or one
    return sum(1 << name for name in ones)


def restore_word(before, after, source, destination, steps, odd):
    """Restore both forgotten payer choices at each issued word of a witness."""
    witness = pick_word(after.root, destination, odd)
    if witness is None:
        return None
    restored = {witness}
    counts = []
    for row in reversed(steps):
        issued = sum(1 << name for name in row["issued"])
        first, second = row["pair"]
        older = set()
        for w in restored:
            new_word = w & issued
            assert new_word not in (0, issued)
            parity = 1 ^ (new_word.bit_count() % 2)
            base = w ^ new_word
            for bit in (0, 1):
                older.add(base | (bit << first) | ((bit ^ parity) << second))
        restored = older
        counts.append(len(restored))
    assert all(contains(before.root, w) for w in restored)
    mask = sum(1 << name for name in source)
    outside = {w & ~mask for w in restored}
    before_exterior = sum(1 << n for n in words.labels(before.root)) ^ mask
    assert outside == {witness & before_exterior}
    return {
        "output_witness_ones": list(words.positions(witness)),
        "distinct_backward_words": counts,
        "source_signs": sorted({(w & mask).bit_count() % 2 for w in restored}),
    }


def main_case(start, source, within, copying):
    or_state, first, or_trace = or_birth(start, source, within)
    and_state, second, and_trace = and_birth(or_state, first["D"], copying)
    reading = reader(and_state, second["D"])
    witness = {
        str(int(sign)): restore_word(or_state, and_state, first["D"], second["D"], and_trace["steps"], sign)
        for sign in (False, True)
    }
    result = {
        "OR": or_trace, "AND": and_trace, "read": reading, "restorations": witness,
        "roles": {"OR": first, "AND": second},
    }
    return or_state, first, and_state, second, result


def companion_case(start, source, within, copying):
    or_state, first, and_state, second, primary = main_case(start, source, within, copying)
    primary["probes"] = raw_probes(and_state, second)
    primary["reader_on_AND_companions"] = {role: reader(and_state, second[role]) for role in "YZUV"}
    substitutes = {}
    for role in "XY":
        cut, issues, route = and_birth(or_state, first[role], copying)
        substitutes[role] = {**route, "read": reader(cut, issues["D"])}
    primary["AND_on_OR_companions"] = substitutes
    primary["omitting_cross"] = {}
    for omitted in (("U",), ("V",), ("U", "V")):
        cut, issues, route = and_birth(or_state, first["D"], copying, omit=omitted)
        primary["omitting_cross"]["+".join(omitted)] = {
            **route, "read": reader(cut, issues["D"]), "post_score_control": len(omitted) > 1,
        }
    swapped, _, route = and_birth(or_state, first["D"], copying, swap_c=True)
    primary["swap_C1_C2"] = {**route, **compare(and_state, swapped)}
    return primary


def section_trace(shadow, fresh, steps):
    paid = []
    for row in steps:
        shadow = words.pay(shadow, *row["pair"], fresh)
        paid.append(bool(shadow))
        if not shadow:
            break
        fresh += 6
    return shadow, paid


def companion_offers(root, issue):
    adjacency = words.menu(root)[0]
    removed = set(issue)
    return {(a, b) for a in adjacency if a not in removed
            for b in words.positions(adjacency[a]) if a < b and b not in removed}


def fixed_sign():
    start, source, preparation = opening(isolated=False)
    result = {"preparation": preparation, "entrance": source, "rows": []}
    offers = {}
    for copying in (False, True):
        cut, issues, and_trace = and_birth(start, source, copying)
        probes = raw_probes(cut, issues)
        tests = {"D reader": reader(cut, issues["D"]), **probes}
        for sign, ones in ((0, {3}), (1, {3, 4})):
            condition = tuple((name, name in ones) for name in range(8, 2, -1))
            conditioned_start = words.fixes(start.root, condition)
            assert count(conditioned_start) == (30, 32)[sign]
            assert parity_counts(conditioned_start)[sign] == count(conditioned_start)
            conditioned_and, payers = section_trace(conditioned_start, start.fresh, and_trace["steps"])
            assert all(payers) and len(payers) == len(and_trace["steps"])
            assert conditioned_and == words.fixes(cut.root, condition)
            conditioned_tests = {
                key: section_trace(conditioned_and, cut.fresh, trace["steps"])[1]
                for key, trace in tests.items()
            }
            result["rows"].append({
                "copy": copying, "sign": sign, "exterior_ones": sorted(ones),
                "and_support": d_projection(conditioned_and, [issues["D"]]),
                "tests": conditioned_tests, "full_and_trace": and_trace, "full_tests": tests,
            })
            offers[copying, sign] = companion_offers(conditioned_and, issues["D"])
    comparisons = []
    for sign in (0, 1):
        copy = offers[True, sign]
        clear = offers[False, sign]
        comparisons.append({
            "sign": sign, "common": len(copy & clear),
            "copy_only": sorted(copy-clear), "clear_only": sorted(clear-copy),
        })
    result["one_companion_birth"] = comparisons
    return result


def bridge_check(start, source, within):
    or_state, first, _ = or_birth(start, source, within)
    cuts, rows = [], []
    for copying in (False, True):
        cut = or_state.copy()
        steps = []
        issues = and_match(cut, first["D"], copying, steps)
        initial = cut.copy()
        cuts_after, bridge = probe(
            cut,
            [(issues["X"][2], issues["Y"][0]), (issues["X"][3], issues["Z"][0])],
            "bridge matching products",
        )
        row = {"copy": copying, "match": price_trace(steps), "bridge": bridge}
        first_step = bridge["steps"][0]
        after_one = initial
        if first_step["issued"]:
            first_root = words.pay(initial.root, *first_step["pair"], initial.fresh)
            after_one = State(first_root, initial.fresh + 6)
        if bridge["pays"]:
            suffix = []
            after = cuts_after.copy()
            finish_and(after, issues, suffix)
            row["suffix"] = {**price_trace(suffix), "read": reader(after, issues["D"])}
        cuts.append((initial, after_one, cuts_after))
        rows.append(row)
    return {"rows": rows, "before": compare(cuts[0][0], cuts[1][0]),
            "after_one": compare(cuts[0][1], cuts[1][1]),
            "after": compare(cuts[0][2], cuts[1][2])}


def repeat_case(start, source, within, copying):
    _, _, cut, issues, first = main_case(start, source, within, copying)
    rows = []
    for last_copy in (False, True):
        final, final_issues, route = and_birth(cut, issues["D"], last_copy)
        rows.append({
            "previous_product": issues["D"], "new_product": final_issues["D"],
            **route, "read": reader(final, final_issues["D"]),
        })
    return {"first_OR": first["OR"], "first_AND": first["AND"], "rows": rows}


def run(mode, choice):
    if mode == "fixed":
        return fixed_sign()
    start, source, preparation = opening(isolated=True)
    if mode == "bridge":
        return {"preparation": preparation, "rows": {
            str(int(within)): bridge_check(start, source, within) for within in (False, True)
        }}
    rows = {}
    settings = [choice] if choice is not None else ["00", "01", "10", "11"]
    for key in settings:
        within, copying = (bit == "1" for bit in key)
        print(f"{mode} OR-within={int(within)} AND-copy={int(copying)}", file=sys.stderr, flush=True)
        if mode in ("primary", "pilot"):
            row = main_case(start, source, within, copying)[-1]
            if mode == "pilot":
                # Pilot the largest continuation as well as the core comparison.
                row["repeat_pilot"] = repeat_case(start, source, within, copying)["rows"][-1]
        elif mode == "companion":
            row = companion_case(start, source, within, copying)
        else:
            assert mode == "repeat"
            row = repeat_case(start, source, within, copying)
        if mode == "repeat":
            for last in row["rows"]:
                paid = prod(Fraction(trace["price"]) for trace in
                            (preparation, row["first_OR"], row["first_AND"], last))
                last["from_seed_through_product"] = str(paid)
                last["from_seed_through_reader"] = str(paid * Fraction(last["read"]["price"]))
        else:
            paid = prod(Fraction(trace["price"]) for trace in (preparation, row["OR"], row["AND"]))
            row["from_seed_through_product"] = str(paid)
            row["from_seed_through_reader"] = str(paid * Fraction(row["read"]["price"]))
        rows[key] = row
    return {"preparation": preparation, "source": source, "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "primary", "companion", "fixed", "bridge", "repeat"))
    parser.add_argument("--case", choices=("00", "01", "10", "11"))
    args = parser.parse_args()
    choice = args.case or ("11" if args.mode == "pilot" else None)
    begin = time.monotonic()
    results = run(args.mode, choice)
    results["resources"] = {
        "wall_seconds": round(time.monotonic() - begin, 4),
        "max_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "word_nodes": len(words.nodes),
        "words_sha256": WORDS_SHA256,
        "replay_helpers_sha256": hashlib.sha256((HELPERS / "replay.py").read_bytes()).hexdigest(),
    }
    print(json.dumps(results, separators=(",", ":")))


if __name__ == "__main__":
    main()
