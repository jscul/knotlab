"""Fresh or already available later primary group, with matched real replays."""

import argparse
from collections import Counter
from fractions import Fraction
from math import prod
import json

from partners import conjunction, literal_parts, parity, raw, trace
from paired import issue_groups
from prepare import Payment, opening, ordinary_stock


def retire(tape, issue, helper, tag):
    for i, name in enumerate(issue[:4], 1):
        helper = tape.pay(f"{tag}_single_{i}", name, helper[0])
    tape.pay(f"{tag}_redeem", *issue[4:])


def prepare():
    tape, even = opening()
    stock, _ = ordinary_stock(tape, even, 12)
    c, d, l, r, a, b, f, helper, *pool = stock
    for i in range(3):
        pool.append(tape.pay("prepare_e_and_g_triples", a[i], b[i]))
    for i in range(3):
        helper = tape.pay("prepare_f_triple", f[i], helper[0])
    pool.append(helper)
    return tape, dict(C=c, D=d, L=l, R=r), (a[3:], b[3:], f[3:]), pool


def make(fresh_d, order, y_role, y_use):
    tape, block, (a, b, f), helpers = prepare()
    u_role, v_role = order
    roles = {}

    def payer(role, partner, tag):
        group = block[role]
        roles[tag] = len(group)
        block[role] = group[1:]
        return tape.pay(tag, group[0], partner)

    w_e = payer("C", a[0], "early_primary")
    e = len(tape.rows)
    u_issue = payer(u_role, helpers[0][0], "first_safe_use")
    if fresh_d:
        block["D"] = u_issue
    w_g = payer("D", b[0], "late_primary")
    g = len(tape.rows)
    payer(v_role, helpers[1][0], "second_safe_use")
    assert sorted(map(len, block.values())) == [4, 5, 5, 6]
    retire(tape, w_e, helpers[4], "early_issue")
    retire(tape, w_g, helpers[5], "late_issue")
    before_f = dict(block)
    assert y_role in ("C", "D")
    w_f = payer(y_role, f[0], "later_loss_f")
    fr = len(tape.rows)
    payer(y_use, helpers[2][0], "intervening_y")
    yr = len(tape.rows)
    retire(tape, w_f, helpers[6], "f_issue")
    assert len(block[y_role]) == 3
    payer(y_role, helpers[3][0], "release_t")
    tr = len(tape.rows)
    assert len(block[y_role]) == 2

    watch = block[y_role][0], helpers[0][2]
    tests = {e: (a[1], watch[0] if y_role == "C" else helpers[0][2]),
             g: (b[1], watch[0] if y_role == "D" else helpers[0][2]),
             fr: (f[1], watch[0]), tr: watch}
    return dict(rows=tape.rows, roles=roles, block_before_f=before_f, block_after_t=block, tested=tests,
                ranks=(e, g, fr, yr, tr), safe_pair=(helpers[2][2], helpers[3][2]), selected_primary=e if y_role == "C" else g)


def ordinary_check(d, saved, rank):
    allowed, live = saved[rank]
    missing = d.negate(allowed)
    parts = literal_parts(d, saved[rank])
    main = max(parts, key=len)
    ext = next(p for p in literal_parts(d, saved[6]) if len(p) == 24)
    groups = [tuple(n for n in g if n in main) for g in issue_groups(live) if set(g) & main]
    assert min(map(len, groups)) >= 3
    exterior = d.exists(d.negate(saved[6][0]), saved[6][1] - ext)
    facts = [exterior]
    for part in parts:
        if part == main or part == ext:
            continue
        assert len(part) in (2, 6)
        facts.append(parity(d, part, 1) if len(part) == 2 else raw(d, part, [part], 0))
    subtotal = conjunction(d, facts)
    totals = [p for p in (0, 1) if conjunction(d, (subtotal, raw(d, main, groups, p))) == missing]
    assert len(totals) == 1
    return {"part_sizes": sorted(map(len, parts)), "ordinary_groups": sorted(map(len, groups)), "parity": totals[0]}


def literal(panel, changed=None):
    e, g, f, y, t = panel["ranks"]
    ranks = {6, e - 1, e, g - 1, g, f - 1, f, y, t - 1, t}
    rows = [Payment(row.tag, panel["safe_pair"], row.issue) if rank == changed else row
            for rank, row in enumerate(panel["rows"], 1)]
    d, saved, prices, failed = trace(rows, ranks)
    assert failed is None, failed

    def watch(pair, rank):
        root, live = saved[rank]
        assert set(pair) <= live
        return d.meet(root, pair)

    outcomes = {r: [watch(pair, r - 1), watch(pair, r)] for r, pair in panel["tested"].items()}
    if changed is None:
        assert all(bits == [True, False] for bits in outcomes.values())
    else:
        assert outcomes[changed] == [True, True]
        assert outcomes[t] == [True, changed in {panel["selected_primary"], f}]
        if changed != f:
            assert outcomes[f] == [True, False]
    profiles = {r: ordinary_check(d, saved, r) for r in (f - 1, f, y, t - 1, t)}
    return {"changed": changed, "watches": outcomes, "main_checks": profiles, "prices": prices}


def group_panel(fresh_d, pilot=False):
    shuffles = [("C", "L"), ("L", "C"), ("L", "D")]
    if not fresh_d:
        shuffles.append(("D", "L"))
    counts = Counter()
    samples = []
    last_prices = None
    for order in shuffles:
        smaller = "C" if "C" in order else "D"
        for y in ("C", "D"):
            uses = [role for role in ("C", "D", "L", "R") if role != y] if y == smaller else [y]
            for use in uses:
                panel = make(fresh_d, order, y, use)
                actual = literal(panel)
                row_prices = [q["price"] for q in actual["prices"]]
                assert last_prices is None or row_prices == last_prices
                last_prices = row_prices
                roles = panel["roles"]
                assert prod(roles[name] for name in ("early_primary", "first_safe_use", "late_primary", "second_safe_use")) == 1080
                x = sorted(len(group) for role, group in panel["block_after_t"].items() if role != y) == [5, 5, 5]
                key = ("earlier" if y == "C" else "later") + (":all_fives" if x else ":four_five_six")
                counts[key] += roles["later_loss_f"] * roles["intervening_y"]
                sample = {"order": order, "Y": y, "y_used": use, "X": x, "roles": roles, "ranks": panel["ranks"],
                          "terminal_watch": panel["tested"][panel["ranks"][-1]], "actual": actual}
                if x and use == "R" and (order in (("C", "L"), ("L", "D"), ("D", "L"))):
                    e, g, f, _, _ = panel["ranks"]
                    sample["legal_rivals"] = [literal(panel, changed) for changed in (e, g, f)]
                    rows = panel["rows"]
                    sample["literal_omissions"] = [trace(rows, set(), omit=rank)[-1] for rank in (e, g, f)]
                    assert all(v["status"] == "missing" for v in sample["literal_omissions"])
                samples.append(sample)
                if pilot:
                    return {"counts_partial": dict(counts), "replays": samples}
    return {"slot_counts": dict(counts), "replays": samples,
            "P_X_given_earlier": Fraction(counts["earlier:all_fives"], sum(v for k, v in counts.items() if k.startswith("earlier:"))),
            "P_X_given_later": Fraction(counts["later:all_fives"], sum(v for k, v in counts.items() if k.startswith("later:")))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    results = {"fresh_D": group_panel(True, args.pilot)}
    if not args.pilot:
        results["older_D"] = group_panel(False)
    print(json.dumps(results, default=str, separators=(",", ":")))
