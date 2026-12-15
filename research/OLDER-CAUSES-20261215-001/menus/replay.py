"""Physical watched replays of a fourth Y single after an earlier release."""

from argparse import ArgumentParser
from fractions import Fraction
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "CROSSED-RETURN-20261214-001/profiles"))
from study import Diagram, Replay, Row, SEED, literal_play, names_mask, ordinary_stock, pair_weight


def word_filter(diagram, names, weights):
    def visit(i, weight):
        if i == len(names):
            return int(weight in weights)
        return diagram.node(names[i], visit(i + 1, weight), visit(i + 1, weight + 1))

    return visit(0, 0)


def factor(diagram, truth, names, weights):
    allowed, live = truth
    missing = diagram.negate(allowed)
    names = frozenset(names)
    relation = word_filter(diagram, tuple(sorted(names)), weights)
    outside = diagram.exists(missing, names)
    assert diagram.and_(relation, outside) == missing
    assert diagram.exists(missing, live - names) == relation


def possibilities(diagram, truth, names):
    missing = diagram.negate(truth[0])
    return tuple(
        parity for parity in (0, 1)
        if diagram.and_(missing, word_filter(diagram, names, set(range(parity or 2, 6, 2))))
    )


def data(row):
    return [row.x, row.y, row.fresh]


def reverse_payment(diagram, old, new, row):
    paid = row.x, row.y
    neg = diagram.negate
    allowed = new[0]
    sections = []
    for original, fresh in (({0, 2}, {1, 3, 5}), ({1}, {2, 4})):
        old_sector = word_filter(diagram, tuple(sorted(paid)), original)
        issue_sector = word_filter(diagram, row.fresh, fresh)
        both = neg(diagram.exists(diagram.and_(old[0], old_sector), set(paid)))
        sections.append(diagram.and_(both, issue_sector))
    reconstructed = neg(diagram.and_(*(neg(section) for section in sections)))
    assert reconstructed == neg(allowed)


def make_tape(y_kind, w_kind, x_first, burn, waits, issued_x):
    numbering, groups = ordinary_stock(6)
    y_group, q, h, k, s, t = groups
    x = (12, 13, 14) if issued_x else (6, 7, 8)
    if y_kind == "four":
        for a, b in zip(y_group[:2], q[:2], strict=True):
            numbering.pay(a, b)
        y = y_group[2:]
        adaptive = q[2], k[0]
    elif y_kind == "prior_double":
        numbering.pay(*y_group[:2])
        y = y_group[2:]
        adaptive = q[0], k[0]
    else:
        y = y_group
        adaptive = q[0], k[0]
    prefix = tuple(numbering.tape)
    if issued_x:
        original_x = set(prefix[0].fresh)
        taken = [original_x.intersection((row.x, row.y)) for row in prefix[1:]]
        taken = [names for names in taken if names]
        assert len(taken) == 3 and all(len(names) == 1 for names in taken)
        assert original_x.difference(*taken) == set(x)
    w = numbering.pay(x[0], y[0])
    e = numbering.tape[-1]
    suffix = []

    def pay(label, a, b):
        fresh = numbering.pay(a, b)
        suffix.append((label, numbering.tape[-1]))
        return fresh

    if x_first:
        pay("redeem_X", *x[1:])
    if w_kind == "doubles":
        for i in (0, 2, 4):
            pay("retire_W_double", *w[i:i + 2])
        work_a, work_b = s, t
    else:
        work_a = pay("first_W_single", w[0], s[0])
        work_b = pay("second_W_single", w[1], t[0])
        pay("third_W_single", w[2], s[1])
        pay("fourth_W_single", w[3], t[1])
        pay("redeem_W", *w[4:])
    if not x_first:
        pay("redeem_X", *x[1:])

    work_used = 0
    if len(y) == 6:
        pay("second_Y_single", y[1], work_a[work_used])
        work_used += 1
        pay("third_Y_single", y[2], work_b[work_used])
        work_used += 1
    if burn:
        pay("spend_fixed_rival_name", h[0], work_a[-1])
    helper_issue = None
    for i in range(waits):
        j = work_used + i
        helper_issue = pay("other_work_while_three_Y_names_wait", work_a[j], work_b[j])
    partner = helper_issue[0] if helper_issue else work_b[-1]
    pay("final_Y_single", y[-3], partner)
    receipt = pay("redeem_Y", *y[-2:])
    return {
        "prefix": prefix, "e": e, "suffix": suffix, "x": x, "y": y, "w": w,
        "fixed": (h[0], k[0]), "adaptive": adaptive,
        "source_watch": (x[1], y[-2] if issued_x else k[1]),
        "target_watch": (y[-2], h[1]), "receipt": receipt
    }


def one_case(y_kind, w_kind, x_first, burn=False, waits=2, pilot=False, issued_x=False):
    case = make_tape(y_kind, w_kind, x_first, burn, waits, issued_x)
    prefix, source = case["prefix"], case["e"]
    diagram = Diagram()
    seed = diagram.primitive(SEED), frozenset(SEED)
    pre = literal_play(diagram, *seed, prefix)
    before, prefix_price = Replay.start().play(prefix)
    assert len(before.state.parts) == 1
    source_watch, target_watch = case["source_watch"], case["target_watch"]
    assert diagram.meet(pre[0], source_watch)
    labels = ("actual", "fixed_rival", "adaptive_rival") if burn else ("actual", "fixed_rival")
    payers = {"actual": (source.x, source.y), "fixed_rival": case["fixed"], "adaptive_rival": case["adaptive"]}
    rows = {label: Row(*payers[label], source.fresh, names_mask(source.fresh)) for label in labels}
    worlds = {label: before.pay(rows[label]) for label in labels}
    truths = {label: literal_play(diagram, *pre, (rows[label],)) for label in labels}
    for label, truth in truths.items():
        reverse_payment(diagram, pre, truth, rows[label])
    watch = {label: diagram.meet(truth[0], source_watch) for label, truth in truths.items()}
    assert watch == {label: label != "actual" for label in labels}
    if pilot:
        return {"birth_of_source": len(prefix) + 1, "paying_size": len(before.state.part_of(source.x)),
                "actual_and_rival_own_watch": watch, "bdd_nodes": len(diagram.nodes)}

    actual_price = pair_weight(before.state, (source.x, source.y))
    own_price = actual_price
    prices, f_control, failures, redemptions = [], {}, {}, {}
    alternate = "adaptive_rival" if burn else "fixed_rival"
    for i, (action, row) in enumerate(case["suffix"], len(prefix) + 2):
        actual = worlds["actual"].state
        first, second = row.x, row.y
        actual_count = sum(len(part) for part in actual.parts)
        paying = len(actual.part_of(first))
        price = pair_weight(actual, (first, second))
        assert price == Fraction(2, actual_count * (paying - 1))
        actual_price *= price
        if action == "final_Y_single":
            f_control.update({"birth": i, "part_size": paying, "family_size": actual_count,
                              "named_prefix_probability_given_source": actual_price / own_price})
            f_control["before"] = {label: diagram.meet(truth[0], target_watch) for label, truth in truths.items()}
            assert all(f_control["before"].values())
            assert not (set(case["w"]) & truths["actual"][1])
            assert not (set(case["x"]) & truths["actual"][1])
        replay_part_sizes = {}
        for label in tuple(truths):
            truth = truths[label]
            missing_inputs = sorted({first, second} - truth[1])
            if missing_inputs or not diagram.meet(truth[0], (first, second)):
                assert label == "fixed_rival" and burn and action == "spend_fixed_rival_name"
                assert missing_inputs == [case["fixed"][0]]
                failures[label] = {"birth": i, "missing_inputs": missing_inputs, "payment": data(row)}
                del truths[label], worlds[label]
                continue
            replay_part_sizes[label] = len(worlds[label].state.part_of(first))
            truths[label] = literal_play(diagram, *truth, (row,))
            if action == "final_Y_single" or action.startswith("redeem"):
                reverse_payment(diagram, truth, truths[label], row)
            worlds[label] = worlds[label].pay(row)
        if action in ("redeem_X", "redeem_W") or action == "redeem_Y" and y_kind != "prior_double":
            for truth in truths.values():
                factor(diagram, truth, row.fresh, {2, 4})
        if action == "redeem_X":
            for label in truths:
                if label != "actual":
                    assert diagram.meet(truths[label][0], (case["x"][0], source_watch[1]))
        if action == "redeem_Y":
            redemptions = {label: possibilities(diagram, truth, row.fresh) for label, truth in truths.items()}
            assert all(value == ((0, 1) if y_kind == "prior_double" else (0,)) for value in redemptions.values())
        if action == "final_Y_single":
            f_control["after"] = {label: diagram.meet(truth[0], target_watch) for label, truth in truths.items()}
            assert f_control["after"][alternate]
            assert f_control["after"]["actual"] == (y_kind == "prior_double")
            y_last = frozenset(case["y"][-2:])
            if y_kind != "prior_double":
                factor(diagram, truths["actual"], y_last, {1})
                assert worlds["actual"].state.part_of(min(y_last)).names == y_last
            assert worlds[alternate].state.part_of(min(y_last)).names != y_last
        prices.append({"birth": i, "action": action, "row": data(row), "part_size": paying,
                       "family_size": actual_count, "named_pair_price": price,
                       "paying_sizes_across_replays": replay_part_sizes})

    return {
        "entrance": y_kind, "W_turnover": w_kind, "X_redeemed_first": x_first,
        "X_from_issued_six": issued_x, "burn_fixed_rival": burn,
        "prefix": tuple(map(data, prefix)), "source_birth": len(prefix) + 1, "source_pairs": payers,
        "source_paying_size": len(before.state.part_of(source.x)), "source_pair_price": own_price,
        "source_issue": source.fresh, "source_watch": source_watch, "source_watch_after": watch,
        "target_watch": target_watch, "target": f_control, "steps": prices, "failed_replays": failures,
        "parities_of_Y_redemption": redemptions, "named_probability_from_seed": prefix_price * actual_price,
        "named_probability_after_source": actual_price / own_price
    }


def ready_guard():
    """A previously made guard can receive a different direct causal child."""
    numbering, (ordinary, guard_source, helper, spare, delay, _) = ordinary_stock(6)
    x = (12, 13, 14)
    for slot in range(2):
        numbering.pay(guard_source[slot], helper[slot])
    u = numbering.pay(*guard_source[2:4])
    r = guard_source[4:]
    prefix = tuple(numbering.tape)
    w = numbering.pay(x[0], ordinary[0])
    e = numbering.tape[-1]
    alt = Row(*u[:2], w, names_mask(w))
    redeemed_x = numbering.pay(*x[1:])
    redeem = numbering.tape[-1]
    numbering.pay(spare[1], delay[1])
    wait = numbering.tape[-1]
    numbering.pay(r[0], spare[0])
    final = numbering.tape[-1]

    diagram = Diagram()
    initial = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), prefix)
    prefix_world, prefix_price = Replay.start().play(prefix)
    source_watch, final_watch = (x[1], ordinary[1]), (u[2], w[0])
    assert diagram.meet(initial[0], source_watch)
    truth = [literal_play(diagram, *initial, (row,)) for row in (e, alt)]
    worlds = [prefix_world.pay(row) for row in (e, alt)]
    assert [diagram.meet(t[0], source_watch) for t in truth] == [False, True]
    for i in range(2):
        reverse_payment(diagram, initial, truth[i], (e, alt)[i])

    price = Fraction(1)
    steps = []
    for row in (redeem, wait, final):
        assert all(set(w) <= t[1] for t in truth)
        if row == final:
            assert all(diagram.meet(t[0], final_watch) for t in truth)
        unit = pair_weight(worlds[0].state, (row.x, row.y))
        price *= unit
        steps.append({"payment": data(row), "price": unit,
                      "part_size": len(worlds[0].state.part_of(row.x)),
                      "family_size": sum(map(len, worlds[0].state.parts))})
        updated = [literal_play(diagram, *t, (row,)) for t in truth]
        for old, new in zip(truth, updated, strict=True):
            reverse_payment(diagram, old, new, row)
        truth = updated
        worlds = [world.pay(row) for world in worlds]
        if row == redeem:
            for t in truth:
                factor(diagram, t, redeemed_x, {2, 4})

    assert [diagram.meet(t[0], final_watch) for t in truth] == [False, True]
    assert all(set(w) <= t[1] for t in truth)
    factor(diagram, truth[0], u, {2, 4})
    u_tail = u[2:]
    neg = diagram.negate
    tail_even = word_filter(diagram, u_tail, {0, 2, 4})
    w_even = word_filter(diagram, w, {2, 4})
    missing = neg(truth[1][0])
    assert not diagram.and_(missing, diagram.and_(tail_even, w_even))
    assert not diagram.and_(missing, diagram.and_(neg(tail_even), neg(w_even)))
    assert diagram.and_(missing, diagram.and_(tail_even, neg(w_even)))
    assert diagram.and_(missing, diagram.and_(neg(tail_even), w_even))
    return {
        "prefix": tuple(map(data, prefix)), "source": data(e), "rival": data(alt), "source_watch": source_watch,
        "source_watch_after": {"actual": False, "rival": True}, "U": u, "R": r, "W": w,
        "target": data(final), "target_birth": len(prefix) + 4, "target_watch": final_watch,
        "target_watch_after": {"actual": False, "rival": True}, "actual_U_independent_even": True,
        "rival_parities_of_U_tail_and_W": [[0, 1], [1, 0]], "steps": steps,
        "named_probability_after_source": price,
        "named_probability_from_seed": prefix_price * pair_weight(prefix_world.state, (e.x, e.y)) * price,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.pilot:
        out = {"pilot": one_case("four", "singles", True, pilot=True)}
    else:
        out = {
            "six_with_early_X_and_W_singles": one_case("six", "singles", True),
            "four_with_late_X_and_W_singles": one_case("four", "singles", False),
            "four_with_early_X_and_W_doubles": one_case("four", "doubles", True),
            "four_with_fixed_rival_exhausted": one_case("four", "singles", True, burn=True),
            "four_made_by_prior_double": one_case("prior_double", "singles", True),
            "four_with_source_also_an_issued_fourth": one_case("four", "singles", False, issued_x=True),
            "guard_already_present_at_source": ready_guard(),
        }
    result = json.dumps(out, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
