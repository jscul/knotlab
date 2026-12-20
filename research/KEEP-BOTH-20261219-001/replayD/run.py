"""Paid pair returns and independently matched treatments of two selectors."""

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


SCOPE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCOPE / "replayA"))
from literal_parts import (
    fixed_word, ledger, named_price, require, resources, seed_check_and_state, words,
)
from literal import mixed_reference, project_counts
from replay import read


PREVIOUS = SCOPE / "replayC/run.py"
spec = importlib.util.spec_from_file_location("keep_both_previous_return", PREVIOUS)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
ARCHIVE = SCOPE / "replayA/m2.json"


def choice(state, source, within, steps):
    l = require(state, source[:2], steps, "selector L")
    m = require(state, source[2:4], steps, "selector M")
    pairs = ((l[0], l[1]), (m[1], m[0])) if within else ((l[0], m[0]), (m[1], l[1]))
    x, y = [require(state, pair, steps, label) for pair, label in zip(pairs, ("selector X", "selector Y"))]
    d = require(state, source[4:], steps, "selector D")
    observations = [earlier.read_odd_in_place(state, issue) for issue in (d, x, y)]
    assert all(row["pays"] for row in observations)
    steps.extend(step for obs in observations for step in obs["steps"])
    return (l[2:], m[2:]), observations


def need_odd(state, issue, steps):
    row = earlier.read_odd_in_place(state, issue)
    assert row["pays"]
    steps.extend(row["steps"])
    return row


def pair_return(start, a, b, settings, read_v=False):
    state = start.copy()
    steps = []
    u, t, v = [require(state, (a[i], b[i]), steps, "early pair cross") for i in range(3)]
    marks, readers = [], []
    for i, issue in enumerate((u, t)):
        if i < len(settings):
            group, readouts = choice(state, issue, settings[i]=="1", steps)
            marks.append(group)
            readers.extend(readouts)
        else:
            readers.append(need_odd(state, issue, steps))
    if read_v:
        readers.append(need_odd(state, v, steps))
    releases = [require(state, pair[4:], steps, "spend old positions five and six") for pair in (a, b)]
    w = require(state, (a[3], b[3]), steps, "fourth cross W")
    return state, (v, w), marks, {
        "settings": settings, "retained": (w,) if read_v else (v, w), "steps": steps,
        "price": named_price(steps), "read_v": read_v, "readers": readers, "releases": releases,
        "menu": ledger(state),
    }


def one_probe(state, a, b, stage):
    cut = state.copy()
    steps = []
    product_six = cut.birth((a, b), steps, stage)
    return {"pays": bool(product_six), **steps[0]}


def companion_menu(state, withheld):
    removed = set(withheld)
    return sorted(sorted(f.names-removed) for f in state.factors if f.names-removed)


def pair_probes(state, retained, marks):
    tests = {
        "individual_mark_contacts": [
            earlier.reading_through(state, f"retained issue {i+1}", issue, marks)
            for i, issue in enumerate(retained)
        ],
        "between_marks": [one_probe(state, marks[0][0][0], marks[1][0][0], "between marks")],
    }
    if len(retained)==2:
        a, b = retained
        tests["products_meet"] = one_probe(state, a[0], b[0], "V with W")
        tests["both_odd"] = []
        for order in ((a, b), (b, a)):
            cut = state.copy()
            receipts = []
            for issue in order:
                row = earlier.read_odd_in_place(cut, issue)
                receipts.append(row)
                if not row["pays"]:
                    break
            tests["both_odd"].append({"readings": receipts,
                                      "pays": len(receipts)==2 and all(r["pays"] for r in receipts)})
        tests["menu_without_V"] = companion_menu(state, a)
        tests["menu_without_W"] = companion_menu(state, b)
        tests["menu_without_both"] = companion_menu(state, a+b)
    return tests


def pair_signs(bits, kept):
    for flat, parity in earlier.previous_signs(bits):
        products = [(parity,)] if kept==1 else [(v, 1 ^ parity ^ v) for v in (0, 1)]
        for row in products:
            yield (*flat, *row)


def audit_pair(state, retained, marks, bits):
    flat = [g for unit in marks for g in unit]
    relation = earlier.projection(state, [*flat, *retained], pair_signs(bits, len(retained)))
    return {"words": relation, "probes": pair_probes(state, retained, marks)}


def two_product_cases(bits):
    first, check = seed_check_and_state()
    steps = []
    b = require(first, (1, 2), steps, "seed")
    a = tuple(range(3, 9))
    both, vw, old_marks, one = pair_return(first, a, b, bits)
    one.update(audit_pair(both, vw, old_marks, bits))
    twice, new_pair, _, neutral_round = pair_return(both, *vw, "")
    neutral_round.update(audit_pair(twice, new_pair, old_marks, bits))
    swapped, swapped_pair, _, swapped_round = pair_return(both, *reversed(vw), "")
    swapped_round.update(audit_pair(swapped, swapped_pair, old_marks, bits))
    split, middle, first_mark, first_half = pair_return(first, a, b, bits[0])
    end, new_pair, new_mark, second_half = pair_return(split, *middle, bits[1])
    second_half.update(audit_pair(end, new_pair, first_mark+new_mark, bits))
    with_one, one_pair, same_marks, one_endpoint = pair_return(first, a, b, bits, read_v=True)
    one_endpoint.update(audit_pair(with_one, one_pair[1:], same_marks, bits))
    return {"seed": {"steps": steps, "twelve": check}, "one_round": one,
            "repeating_both_old_choices": neutral_round, "swapped_product_roles": swapped_round,
            "one_choice_per_round": [first_half, second_half],
            "read_v_before_w": one_endpoint}


def mixed_reader_children(row):
    d, e, g, h = [s["issued"] for s in row["steps"]]
    return d[1:], e[1:], g, h


def replace_reader(state, row, steps):
    a, b, c, d = mixed_reader_children(row)
    for group in (a, b, c, d):
        for i in range(0, len(group)-1, 2):
            require(state, group[i:i+2], steps, "renew neutral reader group")
    require(state, (a[-1], b[-1]), steps, "renew neutral singletons")


def integer_return(state, issue, steps):
    l, r, c = [require(state, issue[i:i+2], steps, "storage double") for i in (0, 2, 4)]
    crosses = [require(state, (l[i], r[i]), steps, "storage cross") for i in range(3)]
    for group in crosses:
        need_odd(state, group, steps)
    f = require(state, (l[3], r[3]), steps, "storage fourth cross")
    return c, f


def sparse_projection(state, groups):
    slots = {name: i for i, group in enumerate(groups) for name in group}
    assert len(slots) == sum(map(len, groups)) and set(slots) <= state.live()
    support = {0}
    actual = 1
    nonmixed = []
    for factor in state.factors:
        matched = factor.names.intersection(slots)
        if not matched:
            continue

        @cache
        def options(root):
            if root < 2:
                return frozenset({0}) if root else frozenset()
            name, zero, one = words.nodes[root]
            move = 1<<slots[name] if name in slots else 0
            return options(zero).union(bit ^ move for bit in options(one))

        support = {a ^ b for a in support for b in options(factor.root)}
        options.cache_clear()
        actual *= sum(project_counts(factor.root, matched))
    for i, group in enumerate(groups):
        piece = state.at(group[0])
        assert set(group) <= piece.names
        if any(fixed_word(piece.root, tuple((n, value) for n in group)) for value in (0, 1)):
            nonmixed.append(i)
    return {tuple(row>>i & 1 for i in range(len(groups))) for row in support}, actual, nonmixed


def replacement(counts, bits):
    options = []
    for size, bit in zip(counts, bits):
        flags = [1<<i for i in range(size)]
        if bit=="1":
            flags.append(0)
        options.append([tuple(flag>>i & 1 for i in range(size)) for flag in flags])
    for groups in product(*options):
        e = [1-sum(g) for g in groups]
        for v in (0, 1):
            yield (*groups[0], *groups[1], v, 1 ^ e[0] ^ e[1] ^ v)


def replacement_example(bits, storage):
    source, check = seed_check_and_state()
    first = []
    b = require(source, (1, 2), first, "seed")
    a = tuple(range(3, 9))
    start, pair, marks, old = pair_return(source, a, b, bits)
    marked = start.live()
    state, new_pair, _, advanced = pair_return(start, *pair, "")
    steps = []
    expanded = []
    for unit in marks:
        children = [require(state, group[i:i+2], steps, "double marked four")
                    for group in unit for i in (0, 2)]
        expanded.append(children)
    for readout in old["readers"]:
        replace_reader(state, readout, steps)
    for release in old["releases"]:
        for i in (0, 2, 4):
            require(state, release[i:i+2], steps, "renew old separate six")
    storage_steps = []
    storage_groups = [[], []]
    count = 0
    for i, unit in enumerate(expanded):
        for six in unit:
            if count < storage:
                storage_groups[i].extend(integer_return(state, six, storage_steps))
                count += 1
            else:
                storage_groups[i].append(six)
    sign_groups = [*storage_groups[0], *storage_groups[1], *new_pair]
    actual, actual_count, constants = sparse_projection(state, sign_groups)
    expected = set(replacement([len(unit) for unit in storage_groups], bits))
    expected_count = sum(prod(32 if v else 30 for v in row) for row in expected)
    return {
        "seed": {"steps": first, "twelve": check}, "initial_return": old,
        "marked": sorted(marked), "next_pair_return": advanced,
        "turnover_steps": steps, "storage_return_steps": storage_steps, "storage_returns": count,
        "remaining_marked": sorted(marked.intersection(state.live())), "new_pair": new_pair,
        "storage_groups": storage_groups, "menu": ledger(state), "probes": pair_probes(state, new_pair, storage_groups),
        "storage_sign_rows": sorted(actual), "expected_sign_rows": len(expected), "signs_agree": actual==expected,
        "words": actual_count, "expected_words": expected_count, "constant_groups": constants,
    }


def treatment(state, marks, keeps):
    steps, products = [], []
    for (l, m), keep in zip(marks, keeps):
        pairs = ((l[0],l[1]),(m[1],m[0])) if keep=="1" else ((l[0],m[0]),(m[1],l[1]))
        products.append([require(state, pair, steps, f"treatment {role}") for pair,role in zip(pairs,"XY")])
    return products, steps


def treatment_cases(bits, kept):
    data = json.loads(ARCHIVE.read_text())
    start, f, marks, a_cut = earlier.previous_cut(data, bits)
    products, steps = treatment(start, marks, kept)
    before = [one_probe(start, f[0], x[0], "F with treatment X") for x, y in products]
    rows = []
    for copying in (False, True):
        state = start.copy()
        moves = []
        role = earlier.prior.and_match(state, f, copying, moves)
        earlier.prior.finish_and(state, role, moves)
        g = role["D"]
        rows.append({
            "copy": copying, "G": g, "steps": moves, "price": named_price(moves),
            "menu": ledger(state), "treated_product_X": [x for x, y in products],
            "G_with_X": [one_probe(state, g[0], x[0], "G with treatment X") for x, y in products],
            "G_with_Y": [one_probe(state, g[0], y[0], "G with treatment Y") for x, y in products],
            "B3_with_X": [one_probe(state, role["B"][2], x[0], "B3 with treatment X") for x, y in products],
            "G_odd": earlier.odd_reader(state, g),
            "menu_without_G": companion_menu(state, g),
        })
    return {"A_cut": a_cut, "old_choices": bits, "keeps": kept,
            "treatment_steps": steps, "treatment_products": products, "F_with_X": before,
            "menu_without_F": companion_menu(start, f), "rows": rows}


def rename_word_table(root, mapping, names):
    order = tuple(sorted(((mapping.get(old, old), old) for old in names), reverse=True))

    @cache
    def expand(node, index):
        if not node or index==len(order):
            return node
        name, old = order[index]
        earlier, later = (words.fixes(node, ((old, bit),)) for bit in (0, 1))
        return words.node(name, expand(earlier, index+1), expand(later, index+1))

    result = expand(root, 0)
    expand.cache_clear()
    return result


def commuting_check():
    bits, keeps = "11", "10"
    data = json.loads(ARCHIVE.read_text())
    state, f, marks, a_cut = earlier.previous_cut(data, bits)
    results, after = treatment(state, marks, keeps)
    prior_state, _ = seed_check_and_state()
    original_prefix = a_cut["steps"][:-1]
    for old in original_prefix:
        require(prior_state, tuple(old["pair"]), [], old["stage"])
    earlier_results, before = treatment(prior_state, marks, keeps)
    alternate_f = require(prior_state, tuple(a_cut["steps"][-1]["pair"]), before, "F after treatments")
    mapping = dict(zip(alternate_f, f))
    for new, old in zip(earlier_results, results):
        for g, h in zip(new, old):
            mapping.update(zip(g, h))
    mapped = {rename_word_table(factor.root, mapping, factor.names) for factor in prior_state.factors}
    assert mapped == {factor.root for factor in state.factors}
    return {
        "old_choices": bits, "keeps": keeps, "F_before": [a_cut["steps"][-1],*after],
        "F_after": before, "rename_to_F_first": sorted(mapping.items()), "whole_missing_tables_agree": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pair", "treatment", "turnover", "commute"))
    parser.add_argument("--case", choices=("00","01","10","11"), default="11")
    parser.add_argument("--keep", choices=("00","01","10","11"))
    parser.add_argument("--storage", type=int, choices=(0,1,8), default=8)
    args = parser.parse_args()
    began = time.monotonic()
    print(f"{args.mode} {args.case}", file=sys.stderr, flush=True)
    if args.mode=="pair":
        result = two_product_cases(args.case)
    elif args.mode=="treatment":
        keeps = (args.keep,) if args.keep is not None else ("00","01","10","11")
        result = {"treatments": [treatment_cases(args.case, bits) for bits in keeps]}
    elif args.mode=="turnover":
        result = replacement_example(args.case, args.storage)
    else:
        result = commuting_check()
    result["resources"] = resources(began)
    result["resources"]["archived_A_sha256"] = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    result["resources"]["prior_C_sha256"] = hashlib.sha256(PREVIOUS.read_bytes()).hexdigest()
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
