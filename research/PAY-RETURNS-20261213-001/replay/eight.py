"""An outside pair closes an earlier comparison with its receipt intact."""

import argparse
import json
from itertools import combinations, product

from replay import BASE, R, READER, Cut, legal, literal_watch, lost_pairs, pair, two_live


def plan():
    add = BASE.birth_factory()
    rows = []

    def emit(role, inputs):
        birth = add(role, inputs)
        rows.append(birth)
        return birth.output

    for j, inputs in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"opening {j}", inputs)
    a = emit("Q12", q[:2])
    b = emit("Q34", q[2:4])
    t = emit("A2 A3", a[1:3])
    u = emit("A4 A5", a[3:5])
    v = emit("T1 U1", (t[0], u[0]))
    h = emit("h", (q[4], a[0]))
    j = emit("pay Q6 A6", (q[5], a[5]))
    x = emit("B12", b[:2])
    y = emit("B34", b[2:4])
    g = emit("g", (x[0], y[0]))
    return tuple(rows), {"Q": q, "A": a, "B": b, "T": t, "U": u, "V": v, "H": h, "J": j,
                         "B descendants": b[4:] + x[1:] + y[1:] + g,
                         "g_watch": pair(b[4], x[1]), "h_watch": pair(q[5], b[0]),
                         "fresh_active": pair(g[0], x[1]), "fresh_split": pair(g[0], b[4])}


def parities(state, groups):
    d, h = R.missing_diagram(state)
    assert set().union(*map(set, groups)) <= state.live
    return ["".join(map(str, bits)) for bits in product((0, 1), repeat=len(groups))
            if d.all((h, *(d.parity(g, bit) for g, bit in zip(groups, bits, strict=True))))]


def menu_report(cut):
    components = READER.components(cut.state.live, cut.offers)
    assert cut.offers == {p for names in components for p in combinations(names, 2)}
    return {"parts_by_names": components, "part_sizes": sorted(map(len, components)), "offers": len(cut.offers)}


def read_h(actual, omitted, names):
    q, a, b, t, u, v, h = (names[n] for n in ("Q", "A", "B", "T", "U", "V", "H"))
    tails = t[1:] + u[1:] + v
    measured = {"T_U_parities_before_cross": parities(actual[9], (t, u)),
                "T_plus_U_after_cross_before_h": sorted(1-int(p) for p in parities(actual[10], (tails,))),
                "T_plus_U_and_B_after_cross_before_h": sorted(f"{1-int(p[0])}{p[1]}"
                                                              for p in parities(actual[10], (tails, b))),
                "T_plus_U_after_h": sorted(1-int(p) for p in parities(actual[11], (tails,))),
                "T_plus_U_with_h_omitted": sorted(1-int(p) for p in parities(omitted[11], (tails,))),
                "B_after_h": parities(actual[11], (b,)), "B_with_h_omitted": parities(omitted[11], (b,))}
    assert measured == {"T_U_parities_before_cross": ["00", "01", "10", "11"],
                        "T_plus_U_after_cross_before_h": [0, 1],
                        "T_plus_U_and_B_after_cross_before_h": ["00", "10", "11"], "T_plus_U_after_h": [1],
                        "T_plus_U_with_h_omitted": [0, 1], "B_after_h": ["0"], "B_with_h_omitted": ["0", "1"]}
    eight = pair(q[5], a[5]) + h
    d, words = BASE.FAN.local_factor(actual[11], eight)
    assert words == d.both(d.parity(eight, 0), d.weight(h, (1, 2, 3, 4, 5)))
    assert len(eight) == 8 and d.count(words, eight) == 124
    lost = lost_pairs(Cut.of(actual[10]), Cut.of(actual[11]))
    assert names["h_watch"] in lost
    return {"readings": measured, "eight_names": eight, "eight_missing_words": 124,
            "h_loses": two_live.watch(actual, 11, names["h_watch"], "refused"), "actual_count_lost_at_h": len(lost)}


def fixed_odd_B(state, names):
    q, a, b = (names[n] for n in ("Q", "A", "B"))
    d, root = R.missing_diagram(state)
    odd = d.both(root, d.parity(b, 1))
    exterior = {q[4]: 0, q[5]: 1, a[0]: 0, a[5]: 1}
    for n, value in exterior.items():
        odd = d.fix(odd, n, value)
    assert odd
    for n in sorted(state.live - set(b) - exterior.keys()):
        zero = d.fix(odd, n, 0)
        exterior[n] = int(not zero)
        odd = zero or d.fix(odd, n, 1)
    conditioned = root
    for n, value in exterior.items():
        conditioned = d.fix(conditioned, n, value)
    assert conditioned == d.weight(b, (1, 3, 5))
    return dict(sorted(exterior.items()))


def watch_at_exterior(state, watch, exterior):
    d, missing = R.missing_diagram(state)
    for n, value in exterior.items():
        missing = d.fix(missing, n, value)
    cofactors = {(x, y): d.fix(d.fix(missing, watch[0], x), watch[1], y) for x, y in product((0, 1), repeat=2)}
    return [tag for tag, x, y in (("00/11", (0, 0), (1, 1)), ("01/10", (0, 1), (1, 0)))
            if d.both(cofactors[x], cofactors[y])]


def matched_alternative(paid, cleared_without_h, names):
    q, a, h, j = (names[n] for n in ("Q", "A", "H", "J"))
    transposition = {q[4]: q[5], q[5]: q[4], a[0]: a[5], a[5]: a[0], **dict(zip(h, j, strict=True))}
    renaming = {n: transposition.get(n, n) for n in paid.live}
    assert set(renaming.values()) == cleared_without_h.live
    assert {frozenset(transposition.get(n, n) for n in row) for row in paid.roster} == {
        frozenset(row) for row in cleared_without_h.roster}
    dd = READER.DIAGRAM()
    translated = READER.REPLAY.PHYSICAL.translated(paid.dd, paid.allowed, renaming, dd)
    assert translated == cleared_without_h.dd.copy_to(cleared_without_h.allowed, dd)
    return transposition


def run(pilot):
    seed = R.POLICY.seed()
    rows, names = plan()
    prefix = rows[:11] if pilot else rows
    actual, all_receipts = legal(seed, prefix)
    omitted = two_live.legal_tape(seed, prefix, ("h",))
    assert BASE.FAN.mixed_factor(actual[5], (names["Q"],), 0) == 30
    result = {"seed": two_live.seed_check(), "rows": {r.role: r.row for r in prefix},
              "physical_receipts": all_receipts, "first_loss": read_h(actual, omitted, names),
              "odd_B_fixed_exterior": fixed_odd_B(omitted[11], names)}
    if pilot:
        return result

    b, h, j = (names[n] for n in ("B", "H", "J"))
    t, u, v = (names[n] for n in ("T", "U", "V"))
    tails = t[1:] + u[1:] + v
    actual_cuts = [Cut.of(s) for s in actual]
    omitted_cuts = [Cut.of(s) for s in omitted]
    result["menus_at_every_cut"] = {"paid_h": [menu_report(c) for c in actual_cuts],
                                    "omitted_h": [menu_report(c) for c in omitted_cuts]}
    assert all(BASE.FAN.mixed_factor(c, (b,), 0) == 30 for c in (actual[11], actual[12], omitted[12]))
    assert BASE.FAN.mixed_factor(actual[12], (h, j), 1) == 1920
    result["after_Q6_A6"] = {"B_parities_paid_h": parities(actual[12], (b,)),
                             "B_parities_omitted_h": parities(omitted[12], (b,)),
                             "T_plus_U_paid_h": sorted(1-int(p) for p in parities(actual[12], (tails,))),
                             "T_plus_U_omitted_h": sorted(1-int(p) for p in parities(omitted[12], (tails,))),
                             "lost_in_paid_exterior_service": sorted(lost_pairs(actual_cuts[11], actual_cuts[12])),
                             "lost_in_alternate_exterior_service": len(lost_pairs(omitted_cuts[11], omitted_cuts[12])),
                             "alternative_release_renaming": matched_alternative(actual[11], omitted[12], names)}
    assert set(h) <= actual[-1].live
    no_payment = rows[:11] + rows[12:]
    unpaid = two_live.legal_tape(seed, no_payment)
    unpaid_omitted = two_live.legal_tape(seed, no_payment, ("h",))
    watch = names["g_watch"]
    branches = {}
    for label, actual_case, omitted_case in (("paid_Q6_A6", actual, omitted),
                                              ("avoided_Q6_A6", unpaid, unpaid_omitted)):
        real_before, real_after = (Cut.of(s) for s in actual_case[-2:])
        other_before, other_after = (Cut.of(s) for s in omitted_case[-2:])
        actual_lost = lost_pairs(real_before, real_after)
        assert watch in actual_lost
        restored = actual_lost & other_before.offers & other_after.offers
        assert (watch in restored) == (label == "avoided_Q6_A6")
        assert not restored or restored == actual_lost
        fresh = {"offered": names["fresh_active"], "refused": names["fresh_split"]}
        assert [literal_watch(real_after.state, p) for p in fresh.values()] == ["written", "refused"]
        BASE.row_correspondence(real_after.state, other_after.state, (rows[10],))
        branches[label] = {"g": two_live.watch(actual_case, len(actual_case)-1, watch, "refused"),
                           "omitted_h_before_after": [literal_watch(s.state, watch) for s in (other_before, other_after)],
                           "losses_at_g": sorted(actual_lost), "restored_at_g": sorted(restored), "fresh": fresh}
    local_a, word_a = BASE.FAN.local_factor(actual[-1], names["B descendants"])
    local_b, word_b = BASE.FAN.local_factor(omitted[-1], names["B descendants"])
    assert word_a == local_b.copy_to(word_b, local_a)
    pinned = [watch_at_exterior(s, watch, result["odd_B_fixed_exterior"]) for s in unpaid_omitted[-2:]]
    assert all(pinned)
    result["actual_later_loss"] = branches
    result["odd_B_at_fixed_exterior_through_g"] = pinned
    result["after_exterior_service_B_descendants_equal_at_g"] = True
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
