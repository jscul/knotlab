"""Spend the original inputs on two distinct matched continuations."""

import argparse
from fractions import Fraction
from itertools import product
import gc
import json
from math import prod

from choices import force_odd, physical_parts
from prepare import Decisions, State, apply, degree, exact_factor, offers, opening, ordinary, parity, seed, truth, verify_menu


def seed_roster():
    tape, source = opening()
    s = tape.pay("before_double", *source[:2])
    t = tape.pay("before_cross_1", source[2], s[0])
    d = tape.pay("before_cross_2", s[1], t[0])
    q = tape.pay("before_cross_3", s[2], t[1])
    return tape, {"A": source[3:], "C": s[3:], "B": t[2:], "D": d, "Q": q}


def retire(tape, w, q):
    issued = [tape.pay(f"W_Q_{i + 1}", w[i], q[i]) for i in range(4)]
    for i, group in enumerate(issued[:2]):
        force_odd(tape, group, f"private_{i + 1}")
    tape.pay("redeem_W", *w[4:])
    tape.pay("redeem_Q", *q[4:])
    return issued[2:]


def start_choice(tape, names, z):
    a, c, b, d, q = (names[k] for k in ("A", "C", "B", "D", "Q"))
    w = tape.pay("earlier_choice", c[0] if z else a[0], d[5] if z else b[0])
    return w, retire(tape, w, q)


def same_name(z, *, blocked=False, j_rival=False, omit=None):
    tape, names = seed_roster()
    a, c, b, d = (names[k] for k in ("A", "C", "B", "D"))
    w, replacements = start_choice(tape, names, z)
    tape.pay("A23", *a[1:])
    tape.pay("C23", *c[1:])
    l = tape.pay("common_B_double", *b[1:3])
    tape.pay("common_B3_service", b[3], l[0] if blocked else replacements[0][0])
    p = tape.pay("D_double", *d[:2])
    t = tape.pay("D_cross", d[2], p[0])
    v = tape.pay("V", d[3], d[4])
    before_j = len(tape.rows)
    h = tape.pay("J_double_1", *v[:2])
    k = tape.pay("J_double_2", *v[2:4])
    issue = tape.pay("J", h[0], h[1] if j_rival else k[0])
    for i in range(3):
        tape.pay(f"retire_J_{i + 1}", *issue[2 * i:2 * i + 2])
    r = tape.pay("R", *v[4:])
    g = tape.pay("next_double_1", *r[:2])
    m = tape.pay("next_double_2", *r[2:4])
    tape.pay("next_J", g[0], m[0])
    watch = {"earlier_choice": (c[1], b[1]), "J": (v[4], h[2]), "next_J": (r[4], g[2])}
    common_original = set(n for group in names.values() for n in group).difference((a[0], b[0], c[0], d[5]))
    all_early_used = set(n for row in tape.rows[11:before_j] for n in row.pair)
    assert common_original <= all_early_used and set(w) <= all_early_used
    if omit:
        tape.rows = [row for row in tape.rows if row.tag != omit]
    return tape, watch, {"initial": names, "V": v, "R": r, "common_originals": sorted(common_original),
                         "unspent_noncommon": (a[0], b[0]) if z else (c[0], d[5]),
                         "D_extra_on_X": d[5], "P_tail": p[1:], "T": t}


def renaming_tape(z, *, restrict_t=False):
    tape, names = seed_roster()
    a, c, b, d = (names[k] for k in ("A", "C", "B", "D"))
    w, _ = start_choice(tape, names, z)
    fixed_pair = c[1:] if z else a[1:]
    alone = a if z else c
    x = b[0] if z else d[5]
    tape.pay("redeem_earlier_pair", *fixed_pair)
    t = tape.pay("T", x, d[4])
    tape.pay("I", *alone[:2])
    tape.pay("L", b[1], b[2])
    o = tape.pay("O", alone[2], b[3])
    u = tape.pay("U", d[0], d[1])
    v = tape.pay("V", d[2], d[3])
    if restrict_t:
        pad = force_odd(tape, t, "T_odd")
        tape.pay("spend_last_T", pad[0][0], pad[1][0])
    tape.pay("last_use", u[0], o[0])
    affected_after_earlier = set(n for group in names.values() for n in group).difference(
        (c[0], d[5]) if z else (a[0], b[0]))
    spent = set(n for row in tape.rows[11:] for n in row.pair)
    assert affected_after_earlier.union(w) <= spent
    return tape, {"last_use": (v[1], o[1])}, {"T": t, "U": u, "V": v, "O": o,
                                         "physical_x": x, "matched_triple": alone, "matched_pair": fixed_pair,
                                         "all_initial_survivors_spent": sorted(affected_after_earlier)}


def parity_factor(diagram, stage, state, group):
    missing = diagram.negate(stage.allowed)
    sectors = tuple(s for s in (0, 1) if diagram.conjoin(missing, parity(diagram, group, s)))
    independent = state.part_of(group[0]).names == frozenset(group)
    if independent and sectors == (0,):
        assert exact_factor(diagram, stage, group, ordinary(diagram, (group,), 0)) == 30
    return {"parities": sectors, "independent": independent}


def replay_test(tape, watches, names, diagram):
    state = State.seed()
    local = seed(diagram)
    recorded, factors = {}, {}
    priced = []
    stop = None
    literal_before_last = None
    post_choice_parts = None
    for row in tape.rows:
        pair = row.pair
        if not set(pair) <= set(local.live):
            stop = (row.tag, "missing", sorted(set(pair).difference(local.live)))
            break
        if not offers(diagram, local, pair):
            stop = (row.tag, "refused", pair, tuple(len(state.part_of(n)) for n in pair))
            break
        paying = state.part_of(pair[0])
        assert pair[1] in paying.names
        assert all(degree(diagram, local, n) == len(paying) - 1 for n in pair)
        if row.tag == "last_use":
            literal_before_last = (local.allowed, tuple(sorted(local.live)))
        priced.append((row.tag, list(pair), list(row.issue), len(local.live), len(paying),
                       Fraction(2, len(local.live) * (len(paying) - 1))))
        following = apply(diagram, local, pair, row.issue)
        state.step(*pair, row.issue)
        if row.tag == "before_cross_3":
            _, roster = seed_roster()
            groups = tuple(roster.values())
            part = frozenset(n for g in groups for n in g)
            assert part in physical_parts(state)
            exact_factor(diagram, following, part, ordinary(diagram, groups, 0))
        if row.tag == "earlier_choice":
            post_choice_parts = physical_parts(state)
            verify_menu(diagram, following, post_choice_parts)
        if row.tag in watches:
            fixed = watches[row.tag]
            recorded[row.tag] = [offers(diagram, stage, fixed) if set(fixed) <= set(stage.live) else "missing"
                                 for stage in (local, following)]
        if row.tag in ("common_B_double", "V", "R"):
            factors[row.tag] = parity_factor(diagram, following, state, row.issue)
        if row.tag == "V" and "D_extra_on_X" in names and names["D_extra_on_X"] in following.live:
            odd = diagram.conjoin(diagram.negate(following.allowed), parity(diagram, row.issue, 1))
            if odd:
                x = names["D_extra_on_X"]
                fixed = (x, *names["P_tail"], *names["T"])
                assert not diagram.conjoin(odd, parity(diagram, fixed, 0))
                assert all(diagram.conjoin(odd, truth(diagram, (x,), (p,))) for p in (0, 1))
                factors[row.tag]["odd_sector_forces_x_plus_PT_odd"] = True
        if row.tag == "V" and "U" in names:
            missing = diagram.negate(following.allowed)
            triples = []
            for bits in product((0, 1), repeat=3):
                current = missing
                for tag, bit in zip(("U", "V", "T"), bits, strict=True):
                    current = diagram.conjoin(current, parity(diagram, names[tag], bit))
                if current:
                    triples.append(bits)
            factors["UVT"] = triples
        if row.tag == "last_use":
            factors["V_after_last_use"] = parity_factor(diagram, following, state, names["V"])
        local = following
    record = {"stop": stop, "watch_pairs": watches, "watches": recorded, "factors": factors,
              "actual_parts": sorted(map(len, physical_parts(state))), "tape": priced,
              "price_from_ordinary_22": prod(r[-1] for r in priced[10:]) if stop is None else 0}
    return record, literal_before_last, post_choice_parts


def run_named(pilot):
    diagram = Decisions()
    results = {}
    for title, z, options in (("Z", True, {}), ("X", False, {}), ("Z_J_rival", True, {"j_rival": True}),
                              ("unrepaired_X", False, {"blocked": True}), ("unrepaired_Z", True, {"blocked": True}),
                              ("omit_Z", True, {"omit": "earlier_choice"}), ("omit_J", True, {"omit": "J"})):
        tape, watch, names = same_name(z, **options)
        record, _, _ = replay_test(tape, watch, names, diagram)
        results[title] = {"names": names, **record}
        if pilot and title == "X":
            return results
    assert [r[1:3] for r in results["X"]["tape"][11:]] == [r[1:3] for r in results["Z"]["tape"][11:]]
    assert results["Z"]["factors"]["V"] == {"parities": (0,), "independent": True}
    assert results["X"]["factors"]["V"]["parities"] == (0, 1)
    assert results["Z"]["watches"] == dict.fromkeys(("earlier_choice", "J", "next_J"), [True, False])
    assert results["X"]["watches"] == dict.fromkeys(("earlier_choice", "J", "next_J"), [True, True])
    assert results["Z_J_rival"]["watches"] == {"earlier_choice": [True, False], "J": [True, True], "next_J": [True, True]}
    assert [r[0] for r in results["Z"]["tape"]] == [r[0] for r in results["Z_J_rival"]["tape"]]
    assert [a[0] for a, b in zip(results["Z"]["tape"], results["Z_J_rival"]["tape"], strict=True) if a[1:3] != b[1:3]] == ["J"]
    assert results["unrepaired_X"]["stop"][:2] == ("common_B3_service", "refused")
    assert results["unrepaired_Z"]["stop"] is None
    assert results["omit_Z"]["stop"] == ("W_Q_1", "missing", [69])
    assert results["omit_J"]["stop"] == ("retire_J_1", "missing", [213, 214])
    return results


def run_renamed(pilot):
    diagram = Decisions()
    results = {}
    for fixed in (False, True):
        modes = {}
        final_relations = {}
        post_choice_parts = {}
        for title, z in (("X", False), ("Z", True)):
            tape, watch, names = renaming_tape(z, restrict_t=fixed)
            record, final_relations[title], post_choice_parts[title] = replay_test(tape, watch, names, diagram)
            modes[title] = {"names": names, **record}
            assert modes[title]["stop"] is None
        assert modes["X"]["factors"]["UVT"] == [bits for bits in product((0, 1), repeat=3) if bits != (1, 1, 1)]
        assert modes["Z"]["factors"]["UVT"] == [bits for bits in product((0, 1), repeat=3) if bits[:2] != (1, 1)]
        assert modes["Z"]["watches"]["last_use"] == [True, False]
        assert modes["X"]["watches"]["last_use"] == [True, not fixed]
        isolated_even = {"parities": (0,), "independent": True}
        assert modes["Z"]["factors"]["V_after_last_use"] == isolated_even
        assert modes["X"]["factors"]["V_after_last_use"] == (
            isolated_even if fixed else {"parities": (0, 1), "independent": False})
        assert [step[-1] for step in modes["X"]["tape"]] == [step[-1] for step in modes["Z"]["tape"]]
        equal_final_relations = final_relations["X"] == final_relations["Z"]
        assert equal_final_relations == fixed
        tx, tz = (modes[k]["names"] for k in ("X", "Z"))
        moved = dict(zip((*tx["matched_triple"], *tx["matched_pair"], tx["physical_x"]),
                         (*tz["matched_triple"], *tz["matched_pair"], tz["physical_x"]), strict=True))
        assert frozenset(frozenset(moved.get(n, n) for n in part) for part in post_choice_parts["X"]) == post_choice_parts["Z"]
        assert [tuple(moved.get(n, n) for n in step[1]) for step in modes["X"]["tape"][11:]] == [
            tuple(step[1]) for step in modes["Z"]["tape"][11:]]
        results["filter_odd_T" if fixed else "unrestricted_T"] = {"nonidentity_matches": sorted(moved.items()),
                "identical_literal_relation_at_final_cut": equal_final_relations, **modes}
        if pilot:
            break
        gc.collect()
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--mode", choices=("named", "renamed", "both"), default="both")
    args = parser.parse_args()
    if args.mode in ("named", "both"):
        print(json.dumps({"literal": run_named(args.pilot)}, default=str, separators=(",", ":")), flush=True)
    if args.mode in ("renamed", "both"):
        print(json.dumps({"post_renaming": run_renamed(args.pilot)}, default=str, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
