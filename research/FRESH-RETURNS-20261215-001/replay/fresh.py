"""Check a guarded release, a fresh J, and all direct shortcuts from the source."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "OLDER-CAUSES-20261215-001/menus"))
from replay import Diagram, Replay, Row, SEED, data, factor, literal_play, names_mask
from replay import pair_weight, reverse_payment, word_filter
from retired_guard import fixture, issue, native_lost, parity_tests


def row(a, b, first):
    fresh = tuple(range(first, first + 6))
    return Row(a, b, fresh, names_mask(fresh))


def change(old, payers):
    return Row(*payers, old.fresh, old.fresh_mask)


def make_case(retire_w, retire_f):
    base = fixture(False)
    steps = list(base["suffix"][:-1] if retire_w else base["suffix"][:2])
    first = steps[-1][1].fresh[-1] + 1

    def add(role, a, b):
        nonlocal first
        made = row(a, b, first)
        first += 6
        steps.append((role, made))
        return made

    f = add("f", 61, 69)
    retirement_partners = (87, 93, 88, 94)
    if retire_f:
        for a, b in zip(f.fresh[:4], retirement_partners, strict=True):
            add("retire_f_single", a, b)
        add("redeem_f_pair", *f.fresh[4:])
    u = base["U"]
    a = add("U_first_double", *u[:2]).fresh
    b = add("U_second_double", *u[2:4]).fresh
    j = add("J", a[0], b[0])
    return {
        "prefix": base["prefix"], "e": base["source"], "e_rival": base["fixed_rival"], "steps": steps,
        "R": base["R"], "U": u, "W": base["W"], "f": f, "J": j, "A": a, "B": b,
        "e_watch": base["source_watch"], "f_watch": (u[2], base["W_children"][0][0] if retire_w else base["W"][0]),
        "J_watch": (u[4], a[2]), "f_rival": (81, 69), "f_control": (61, 81),
        "retired_W": retire_w, "retired_f_issue": retire_f,
        "retirement_partners": retirement_partners if retire_f else (),
    }


def meets(state, pair):
    part = state.part_of(pair[0])
    return part is not None and part is state.part_of(pair[1])


def odds_at_fixed_exterior(diagram, truth, names):
    missing = diagram.negate(truth[0])
    odd = word_filter(diagram, tuple(names), {1, 3, 5})
    exterior = diagram.exists(diagram.and_(missing, odd), set(names))
    return bool(exterior) and diagram.and_(missing, diagram.and_(exterior, odd)) == diagram.and_(exterior, odd)


def verify_factor(diagram, truth, names, predicate):
    missing = diagram.negate(truth[0])
    names = frozenset(names)
    assert diagram.and_(predicate, diagram.exists(missing, names)) == missing
    assert diagram.exists(missing, truth[1].difference(names)) == predicate


def exact_j_type(diagram, truth, case):
    a, b, t = case["A"], case["B"], case["U"][4:]
    names = (*t, *a, *b)
    even, _ = parity_tests(diagram, names)
    _, a_odd = parity_tests(diagram, a)
    _, b_odd = parity_tests(diagram, b)
    expected = diagram.and_(even, diagram.negate(diagram.and_(a_odd, b_odd)))
    for group in (a, b):
        expected = diagram.and_(expected, word_filter(diagram, group, {1, 2, 3, 4, 5}))
    verify_factor(diagram, truth, names, expected)
    canonical = tuple(zip(names, range(43, 57), strict=True))
    paid = (case["J"].x, case["J"].y)
    assert tuple(dict(canonical)[n] for n in paid) == (45, 51)
    missing_words = sum(
        diagram.allows(expected, sum(1 << (name - 1) for i, name in enumerate(names) if bits >> i & 1))
        for bits in range(1 << len(names))
    )
    assert missing_words == 5640
    return {"canonical_map": canonical, "canonical_paid_pair": (45, 51), "pre_J_missing_words": missing_words}


def exact_fresh_daughters(diagram, truth, case):
    a, b, t = case["A"], case["B"], case["U"][4:]
    j = case["J"]
    groups = (a[1:], b[1:], j.fresh)
    extended = tuple(n for group in groups for n in group)
    mixed_sizes = ({1, 2, 3, 4}, {1, 2, 3, 4}, {1, 2, 3, 4, 5})
    even, _ = parity_tests(diagram, extended)
    expected = even
    for group, weights in zip(groups, mixed_sizes, strict=True):
        expected = diagram.and_(expected, word_filter(diagram, group, weights))
    factor(diagram, truth, t, {1})
    verify_factor(diagram, truth, extended, expected)
    return (t, extended)


def begin(case):
    d = Diagram()
    pre = literal_play(d, d.primitive(SEED), frozenset(SEED), case["prefix"])
    native, price = Replay.start().play(case["prefix"])
    return d, pre, native, price


def check_watch(diagram, truth, worlds, watch):
    found = {label: diagram.meet(t[0], watch) for label, t in truth.items()}
    assert found == {label: meets(w.state, watch) for label, w in worlds.items()}
    return found


def checked_links(case):
    d, pre, before_e, preparation_price = begin(case)
    e = case["e"]
    alternative = change(e, case["e_rival"])
    choice = {"actual": e, "e_rival": alternative}
    truth = {label: literal_play(d, *pre, (payment,)) for label, payment in choice.items()}
    worlds = {label: before_e.pay(payment) for label, payment in choice.items()}
    for label, payment in choice.items():
        reverse_payment(d, pre, truth[label], payment)
    assert d.meet(pre[0], case["e_watch"])
    e_watch = check_watch(d, truth, worlds, case["e_watch"])
    assert e_watch == {"actual": False, "e_rival": True}

    failure = None
    f_watches, j_watches, j_type = {}, {}, {}
    prices = []
    for birth, (role, payment) in enumerate(case["steps"], len(case["prefix"]) + 2):
        old = truth.copy()
        old_worlds = worlds.copy()
        choices = {label: payment for label in old}
        if role == "f":
            for label, payers in (("f_rival", case["f_rival"]), ("f_control", case["f_control"])):
                old[label], old_worlds[label] = old["actual"], old_worlds["actual"]
                choices[label] = change(payment, payers)
            f_watches["before"] = check_watch(d, old, old_worlds, case["f_watch"])
            assert all(f_watches["before"].values())
        if role == "U_first_double":
            assert odds_at_fixed_exterior(d, old["f_rival"], case["U"])
            factor(d, old["f_control"], case["U"], {2, 4})
            remainder = set(case["f"].fresh).intersection(old["actual"][1])
            assert remainder == (set() if case["retired_f_issue"] else set(case["f"].fresh))
        if role == "retire_f_single" and payment.x == case["f"].fresh[0]:
            assert all(set(range(87, 99)).issubset(t[1]) for t in old.values())
        if role == "J":
            j_type = exact_j_type(d, old["actual"], case)
            j_watches["before"] = check_watch(d, old, old_worlds, case["J_watch"])
            assert all(j_watches["before"].values())
        for label, original in old.items():
            move = choices[label]
            payers = (move.x, move.y)
            missing = sorted(set(payers).difference(original[1]))
            if missing or not d.meet(original[0], payers):
                assert label == "e_rival" and role == "U_first_double" and missing == [99, 100]
                assert not meets(old_worlds[label].state, payers)
                failure = {"birth": birth, "role": role, "missing_inputs": missing}
                del truth[label], worlds[label]
                continue
            truth[label] = literal_play(d, *original, (move,))
            worlds[label] = old_worlds[label].pay(move)
            reverse_payment(d, original, truth[label], move)
        if role == "f":
            f_watches["after"] = check_watch(d, truth, worlds, case["f_watch"])
            assert f_watches["after"] == {"actual": False, "e_rival": True, "f_rival": True, "f_control": False}
            factor(d, truth["actual"], case["U"], {2, 4})
            assert odds_at_fixed_exterior(d, truth["f_rival"], case["U"])
        if role == "redeem_f_pair":
            for t in truth.values():
                factor(d, t, payment.fresh, {2, 4})
        if role == "J":
            j_watches["after"] = check_watch(d, truth, worlds, case["J_watch"])
            assert j_watches["after"] == {"actual": False, "f_rival": True, "f_control": False}
            j_type["actual_fresh_children"] = exact_fresh_daughters(d, truth["actual"], case)
            j_type["actual_old_watches_lost"] = native_lost(old_worlds["actual"], worlds["actual"], payment)
            assert len(j_type["actual_old_watches_lost"]) == 20
        state = old_worlds["actual"].state
        size = len(state.part_of(payment.x))
        n = len(old["actual"][1])
        price = pair_weight(state, (payment.x, payment.y))
        assert price == Fraction(2, n * (size - 1))
        prices.append({"birth": birth, "role": role, "payment": data(payment), "part_size": size,
                       "family_size": n, "price": price})

    price = prod(v["price"] for v in prices)
    return {
        "prefix": tuple(map(data, case["prefix"])), "source": data(e), "e_rival": case["e_rival"],
        "f_rival": case["f_rival"], "f_control": case["f_control"], "e_watch": case["e_watch"],
        "f_retirement_partners": case["retirement_partners"],
        "f_watch": case["f_watch"], "J_watch": case["J_watch"], "source_watch_after": e_watch,
        "f_watch_states": f_watches, "J_watch_states": j_watches, "J_type": j_type,
        "first_failure_of_named_e_rival": failure, "payment_prices": prices,
        "named_probability_from_seed": preparation_price * pair_weight(before_e.state, (e.x, e.y)) * price,
        "named_probability_after_e": price, "J_family_rank_after_e": len(case["steps"]),
        "family_size_just_after_J": len(truth["actual"][1]),
    }


def probe_native(state_at_e, case, payers, target_watches):
    state = state_at_e.copy()
    e = change(case["e"], payers)
    assert meets(state, (e.x, e.y))
    e.pay(state)
    evidence = {"source_watch_saved": meets(state, case["e_watch"]), "f_watch_saved": False}
    for birth, (role, payment) in enumerate(case["steps"], len(case["prefix"]) + 2):
        pay = (payment.x, payment.y)
        if not meets(state, pay):
            missing = tuple(n for n in pay if state.part_of(n) is None)
            return {**evidence, "status": "missing_input" if missing else "refused",
                    "birth": birth, "role": role, "missing_inputs": missing}
        if role == "f":
            f_before = meets(state, case["f_watch"])
        if role == "J":
            available = tuple(pair for pair in target_watches if meets(state, pair))
        payment.pay(state)
        if role == "f":
            evidence["f_watch_saved"] = f_before and meets(state, case["f_watch"])
        if role == "J":
            saved = tuple(pair for pair in available if meets(state, pair))
            if any(state.part_of(n) is None for n in case["J_watch"]):
                watched = "missing_watch"
            elif case["J_watch"] not in available:
                watched = "already_refused"
            elif case["J_watch"] in saved:
                watched = "saved"
            else:
                watched = "lost_at_J"
            return {**evidence, "status": "legal_through_J", "J_watch": watched,
                    "J_watches_saved": len(saved), "J_watches_offered_before": len(available)}
    raise AssertionError("J absent from the tape")


def probe_literal(case, payers, target_watches):
    d = Diagram()
    prefix = literal_play(d, d.primitive(SEED), frozenset(SEED), case["prefix"])
    truth = literal_play(d, *prefix, (change(case["e"], payers),))
    evidence = {"source_watch_saved": d.meet(truth[0], case["e_watch"]), "f_watch_saved": False}
    for birth, (role, payment) in enumerate(case["steps"], len(case["prefix"]) + 2):
        pay = (payment.x, payment.y)
        missing = tuple(n for n in pay if n not in truth[1])
        if missing or not d.meet(truth[0], pay):
            return {**evidence, "status": "missing_input" if missing else "refused",
                    "birth": birth, "role": role, "missing_inputs": missing}
        if role == "f":
            f_before = set(case["f_watch"]).issubset(truth[1]) and d.meet(truth[0], case["f_watch"])
        if role == "J":
            available = tuple(pair for pair in target_watches if set(pair).issubset(truth[1]) and d.meet(truth[0], pair))
        truth = literal_play(d, *truth, (payment,))
        if role == "f":
            present = set(case["f_watch"]).issubset(truth[1])
            evidence["f_watch_saved"] = bool(f_before and present and d.meet(truth[0], case["f_watch"]))
        if role == "J":
            saved = tuple(pair for pair in available if d.meet(truth[0], pair))
            if not set(case["J_watch"]).issubset(truth[1]):
                watched = "missing_watch"
            elif case["J_watch"] not in available:
                watched = "already_refused"
            elif case["J_watch"] in saved:
                watched = "saved"
            else:
                watched = "lost_at_J"
            return {**evidence, "status": "legal_through_J", "J_watch": watched,
                    "J_watches_saved": len(saved), "J_watches_offered_before": len(available)}
    raise AssertionError("J absent from the tape")


def literal_omission(case, drop):
    d = Diagram()
    truth = literal_play(d, d.primitive(SEED), frozenset(SEED), case["prefix"])
    events = [("e", case["e"]), *case["steps"]]
    for birth, (role, payment) in enumerate(events, len(case["prefix"]) + 1):
        if role == drop:
            continue
        pay = (payment.x, payment.y)
        missing = tuple(n for n in pay if n not in truth[1])
        if missing or not d.meet(truth[0], pay):
            return {"status": "missing_input" if missing else "refused",
                    "birth": birth, "role": role, "missing_inputs": missing}
        before = truth
        truth = literal_play(d, *truth, (payment,))
    watch = case["J_watch"]
    return {"status": "legal_through_J", "J_watch_before": d.meet(before[0], watch),
            "J_watch_after": d.meet(truth[0], watch)}


def all_earlier_rivals(case, checked, pilot=False):
    before, _ = Replay.start().play(case["prefix"])
    state = before.state
    e = case["e"]
    actual = (e.x, e.y)
    target_watches = checked["J_type"]["actual_old_watches_lost"]
    live = sorted(name for part in state.parts for name in part.names)
    if pilot:
        sample = (case["e_rival"], (83, 84), (62, 83), (83, 104), (103, 104))
        results = [(pair, probe_native(state, case, pair, target_watches)) for pair in sample]
        for pair, result in results:
            assert probe_literal(case, pair, target_watches) == result
        return {"five_literal_pilot_rivals": results}

    all_paid = {n for _, r in case["steps"] for n in (r.x, r.y)}
    guards = set(case["U"]).union(case["R"])
    pinned = set(actual).union(all_paid, case["e_watch"], case["f_watch"], case["J_watch"])
    outcomes = Counter()
    first_failures = Counter()
    direct = []
    samples = {}
    for pair in combinations(live, 2):
        if pair == actual:
            continue
        result = probe_native(state, case, pair, target_watches)
        key = (result["status"], result.get("J_watch"), result["source_watch_saved"], result["f_watch_saved"])
        outcomes[key] += 1
        if result["status"] != "legal_through_J":
            first_failures[result["status"], result["role"], result["birth"]] += 1
        if result.get("J_watches_saved"):
            direct.append({"e_rival": pair, **result})
        if not all_paid.intersection(pair) and guards.intersection(pair):
            role = tuple((0, n) if n in pinned else (1, issue(n)) for n in pair)
            samples.setdefault(("guard", role), (pair, result))
        else:
            samples.setdefault(("outcome", key, result.get("role")), (pair, result))
    assert sum(outcomes.values()) == len(live) * (len(live) - 1) // 2 - 1
    for pair, expected in samples.values():
        assert probe_literal(case, pair, target_watches) == expected, pair
    return {
        "native_labelled_alternatives": sum(outcomes.values()), "independent_literal_checks": len(samples),
        "literal_guard_classes_with_all_future_payers": sum(k[0] == "guard" for k in samples),
        "literal_examples": [{"pair": pair, **v} for pair, v in samples.values()],
        "all_outcomes": [
            {"status": status, "J_watch": fixed, "source_watch_saved": source, "f_watch_saved": f, "count": n}
            for (status, fixed, source, f), n in sorted(outcomes.items())
        ],
        "first_failures": [
            {"status": status, "role": role, "birth": birth, "count": count}
            for (status, role, birth), count in sorted(first_failures.items())
        ],
        "direct_e_to_J_shortcuts": direct,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {}
    treatments = ((True, True),) if args.pilot else ((False, False), (False, True), (True, False), (True, True))
    for retire_w, retire_f in treatments:
        case = make_case(retire_w, retire_f)
        checked = checked_links(case)
        checked["earlier_rivals"] = all_earlier_rivals(case, checked, args.pilot)
        checked["literal_omissions"] = {role: literal_omission(case, role) for role in ("e", "f")}
        label = ("W_retired" if retire_w else "W_idle") + ("_f_issue_retired" if retire_f else "_f_issue_idle")
        result[label] = checked
    common_rank = max(value["J_family_rank_after_e"] for value in result.values())
    for value in result.values():
        waits = common_rank - value["J_family_rank_after_e"]
        n = value["family_size_just_after_J"]
        value["common_observation_rank_after_e"] = common_rank
        value["keep_fresh_at_common_rank"] = prod(Fraction(m - 18, m) for m in range(n, n + 4 * waits, 4))
        value["named_path_fresh_at_common_rank_probability_after_e"] = (
            value["named_probability_after_e"] * value["keep_fresh_at_common_rank"]
        )
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
