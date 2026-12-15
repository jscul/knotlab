"""Seed replay of two unequal-ready stocks, allowing every fourth partner."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import comb, prod

from partners import conjunction, literal_parts, parity, raw, receipt_odds, trace
from prepare import Tape, opening, ordinary_stock


def prepare_stock(tape, six, side):
    stock, old_pairs = ordinary_stock(tape, six, 4)
    b, t, h, k = stock
    if side == "U":
        helpers = [tape.pay("U_prepare", b[0], t[0]), tape.pay("U_prepare", b[1], t[1]),
                   tape.pay("U_prepare", t[2], h[0]), tape.pay("U_prepare", h[1], k[0])]
        b, t, h, k = b[2:], t[3:], h[2:], k[1:]
    else:
        helpers = [tape.pay("V_prepare", t[0], b[0]), tape.pay("V_prepare", t[1], h[0]),
                   tape.pay("V_prepare", t[2], k[0])]
        b, t, h, k = b[1:], t[3:], h[1:], k[1:]
    return dict(b=b, t=t, sides=[h, k], helpers=helpers, pairs=old_pairs)


def build(order="UV"):
    tape, first = opening()
    second = tape.pay("release_second_six", 13, 14)
    seeds = {"U": first, "V": second}
    parts = {side: prepare_stock(tape, seeds[side], side) for side in order}
    return tape, parts


def add_side(tape, stock, side, j, rival=False):
    if side == "V" and j == 0:
        helper, *remaining = stock["helpers"]
        fresh = tape.pay("V_safe_prerequisite", stock["b"][0], helper[0])
        stock["b"] = stock["b"][1:]
        stock["helpers"] = [*remaining, fresh]
        stock["sides"].append(helper[1:])
        return

    primary = int(side == "V")
    i = j - primary
    if i == 0:
        a, b = stock["b"][0], stock["t"][0]
        if rival:
            a, b = (g[1] for g in stock["helpers"][:2])
        stock["issue"] = tape.pay(f"{side}_primary", a, b)
        stock["rolling"] = stock["helpers"].pop(0)
        return

    w = stock["issue"]
    if i < 5:
        partner = stock["rolling"]
        stock["rolling"] = tape.pay(f"{side}_retire_{i}", w[i - 1], partner[0])
        stock["sides"].append(partner[1:])
    else:
        stock["separate_six"] = tape.pay(f"{side}_redeem", *w[4:])


def terminal_groups(stock):
    w = stock["issue"] if "separate_six" not in stock else stock["rolling"]
    waiting = [stock["rolling"]] if "separate_six" not in stock else []
    return [stock["b"][1:], *stock["sides"], *stock["helpers"], w, *waiting]


def finish(word, order="UV", f_side=None, rival=None, v_already_ready=False):
    tape, stocks = build(order)
    counts = Counter()
    if v_already_ready:
        add_side(tape, stocks["V"], "V", 0)
        counts["V"] = 1
    start = len(tape.rows)
    for side in word:
        add_side(tape, stocks[side], side, counts[side], rival=side == rival)
        counts[side] += 1
    close = len(tape.rows)
    final = None
    if f_side is not None:
        stock = stocks[f_side]
        b, h, k = stock["b"], *stock["sides"][:2]
        final = ((b[1], h[0]), (b[2], k[1]))
        tape.pay("B_fourth", *final[0])
    ranks = {6, start, close, len(tape.rows)}
    primary = {row.tag: i for i, row in enumerate(tape.rows, 1) if row.tag.endswith("_primary")}
    ranks.update(primary.values())
    ranks.update(p - 1 for p in primary.values())
    d, saved, prices, failure = trace(tape.rows, ranks)
    assert failure is None, failure
    return dict(tape=tape, stocks=stocks, start=start, close=close, f=final, primary=primary,
                diagram=d, saved=saved, prices=prices)


def check_factors(result, f_side=None):
    d, saved = result["diagram"], result["saved"]
    rank = result["close"] + int(f_side is not None)
    allowed, live = saved[rank]
    missing = d.negate(allowed)
    seed_part = next(group for group in literal_parts(d, saved[6]) if len(group) == 24)
    factors = [d.exists(d.negate(saved[6][0]), saved[6][1] - seed_part)]
    result_profiles = {}
    for side, stock in result["stocks"].items():
        groups = terminal_groups(stock)
        pairs = [*stock["pairs"], stock["t"][1:]]
        evens = [stock["separate_six"]] if "separate_six" in stock else []
        if f_side == side:
            b, h = groups[:2]
            payers = result["f"][0]
            pairs.append(tuple(n for n in b if n != payers[0]))
            shortened = tuple(n for n in h if n != payers[1])
            groups = [shortened, *groups[2:], result["tape"].rows[-1].issue]
        core = frozenset(n for g in groups for n in g)
        projected = d.exists(missing, live - core)
        totals = [p for p in (0, 1) if raw(d, core, groups, p) == projected]
        assert len(totals) == 1, (rank, side, groups)
        factors.extend([projected, *(parity(d, g, 1) for g in pairs), *(raw(d, g, [g], 0) for g in evens)])
        result_profiles[side] = {"main_size": len(core), "parity": totals[0], "groups": sorted(map(len, groups))}
    assert conjunction(d, factors) == missing
    return result_profiles, sorted(map(len, literal_parts(d, saved[rank])))


def odds_after_all_f(result, profiles, sizes):
    before = sum(sizes)
    n = before + 4
    host = profiles["U"]["main_size"]
    assert host == profiles["V"]["main_size"]
    assert all(p["groups"].count(3) == 1 for p in profiles.values())

    def total(sizes):
        return receipt_odds(n, [range(g) for g in sizes])

    ext = Fraction((sizes.count(2) + 1) * 2 * 30, n * (n + 4) * 5)
    ext += Fraction(sizes.count(6) * 6 * 30, n * (n + 4) * 9)
    ext += Fraction(24 * 30, n * (n + 4) * 27)
    answer = {}
    for side, stock in profiles.items():
        other = profiles["V" if side == "U" else "U"]["groups"]
        groups = stock["groups"].copy()
        groups.remove(3)
        weighted = Fraction()
        for g in groups:
            adjusted = groups.copy()
            adjusted.remove(g)
            adjusted += [g - 1, 6]
            weighted += Fraction(g, host - 3) * (total(adjusted) + total(other) + ext)
        answer[side] = weighted
    assert answer["U"] > answer["V"]
    price = Fraction(2, before * (host - 1))
    return {"D_by_stock": answer, "D_U_minus_V": answer["U"] - answer["V"],
            "all_competing_f_pairs": sum(comb(s, 2) for s in sizes), "price_named_f": price,
            "legal_fourth_count_per_stock": 3 * (host - 3), "P_any_fourth": 6 * (host - 3) * price,
            "P_within_marked_B_doubles": 6 * price,
            "P_unqualified_f": 1 - 6 * (host - 3) * price}


def summarize(result):
    profiles, sizes = check_factors(result)
    start = result["start"]
    p = prod(row["price"] for row in result["prices"][start:result["close"]])
    entire = prod(row["price"] for row in result["prices"][:result["close"]])
    return {"rank_before_remaining_rows": start, "rank_before_f": result["close"],
            "all_part_sizes": sizes, "profiles": profiles, "primary_ranks": result["primary"],
            "remaining_rows_full_price": p, "seed_through_readiness_full_price": entire,
            "prices": result["prices"], **odds_after_all_f(result, profiles, sizes)}


def check_rival(word, side):
    actual = finish(word, f_side=side)
    compared = finish(word, f_side=side, rival=side)
    f = actual["close"] + 1
    source = actual["primary"][f"{side}_primary"]
    changed = [i for i, (a, b) in enumerate(zip(actual["tape"].rows, compared["tape"].rows), 1) if a != b]
    assert changed == [source] and actual["f"] == compared["f"]
    source_watch = (actual["stocks"][side]["t"][1], actual["stocks"][side]["b"][2])
    watch = actual["f"][1]

    def watched(result, watch, rank):
        root, live = result["saved"][rank]
        assert set(watch) <= live
        return result["diagram"].meet(root, watch)

    assert all(watched(result, watch, f - 1) and watched(result, source_watch, source - 1)
               for result in (actual, compared))
    assert not watched(actual, watch, f) and not watched(actual, source_watch, source)
    assert watched(compared, watch, f) and watched(compared, source_watch, source)
    check_factors(actual, f_side=side)
    return {"source_rank": source, "source_watch": source_watch, "fourth_watch": watch, "fourth_pair": actual["f"][0],
            "source_actual_row": actual["prices"][source - 1], "source_rival_row": compared["prices"][source - 1],
            "actual_fourth_row": actual["prices"][-1], "rival_fourth_row": compared["prices"][-1]}


def panel(retired, pilot=False):
    words = ["UVV", "VUV", "VVU"] if not retired else ["U" * 6 + "V" * 7, "V" * 7 + "U" * 6, "UV" * 6 + "V"]
    schedules = {word: summarize(finish(word)) for word in words[:1 if pilot else None]}
    first = schedules[words[0]]
    assert all(v["all_part_sizes"] == first["all_part_sizes"] and v["profiles"] == first["profiles"] for v in schedules.values())
    assert all(v["remaining_rows_full_price"] == first["remaining_rows_full_price"] for v in schedules.values())
    readiness = Fraction(19, 26) if retired else Fraction(2, 3)
    chronology_count = comb(13, 6) if retired else 3
    result = {"rank_orders": schedules, "equal_weight_rank_order_count": chronology_count,
              "P_U_primary_earlier_given_readiness": readiness,
              "P_readiness_prefix_after_preparation": chronology_count * first["remaining_rows_full_price"],
              "D_early_minus_late_after_pooled_f": (2 * readiness - 1) * first["D_U_minus_V"]}
    if pilot:
        return result

    reversed_prep = summarize(finish(words[0], order="VU"))
    assert reversed_prep["seed_through_readiness_full_price"] == first["seed_through_readiness_full_price"]
    assert reversed_prep["D_U_minus_V"] == first["D_U_minus_V"]
    result["reversed_preparation_order"] = reversed_prep
    equal_words = ["UV", "VU"] if not retired else ["U" * 6 + "V" * 6, "V" * 6 + "U" * 6]
    equal = {word: summarize(finish(word, v_already_ready=True)) for word in equal_words}
    first_equal, other_equal = equal.values()
    assert first_equal["remaining_rows_full_price"] == other_equal["remaining_rows_full_price"]
    assert first_equal["profiles"] == other_equal["profiles"] == first["profiles"]
    assert first_equal["D_U_minus_V"] == first["D_U_minus_V"]
    result["both_prepared_before_timing_window"] = {"rank_orders": equal, "equal_weight_count": comb(12, 6) if retired else 2,
                                                   "P_U_primary_earlier": Fraction(1, 2), "D_early_minus_late": 0}
    result["independent_rival_replays"] = {side: check_rival(words[0], side) for side in "UV"}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    output = {"three_rows": panel(False, args.pilot)}
    if not args.pilot:
        output["both_primary_issues_spent"] = panel(True)
    print(json.dumps(output, default=str, separators=(",", ":")))
