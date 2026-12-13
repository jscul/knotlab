"""Named physical replays of a renewed split and a filtered alternative."""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass
from itertools import count
from pathlib import Path


HERE = Path(__file__).resolve().parent
PREDECESSOR = HERE.parents[1] / "FIRST-DEPARTURE-20261213-001/fan_check/check.py"
SPEC = importlib.util.spec_from_file_location("physical_first_departure", PREDECESSOR)
FAN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FAN)
R, BASE = FAN.R, FAN.BASE

SHORT_OPEN = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 7))
FILTERED = (
    (1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8),
    (39, 40), (41, 42), (45, 51),
    (46, 52), (47, 53), (48, 49),
    (75, 76), (77, 78), (79, 80), (81, 82), (83, 84), (99, 100), (85, 101), (111, 117),
    (87, 88), (93, 94), (105, 102), (50, 63), (89, 90), (129, 153), (95, 96), (135, 165),
)
JOINT_FILTERED = (
    *FILTERED[:12],
    (75, 76), (81, 82), (83, 87), (88, 93), (77, 78), (89, 90), (105, 106), (111, 112),
    (79, 91), (50, 63), (107, 108), (117, 141), (113, 114), (123, 153),
)


def birth_factory():
    starts = count(9, 6)

    def add(label, inputs):
        return R.step(label, inputs, next(starts))

    return add


def turn(initial, rows, omitted=()):
    """Keep physical labels assigned to an omitted birth reserved."""
    cuts = [initial]
    receipts = []
    for row in rows:
        if row.role in omitted:
            cuts.append(cuts[-1])
            receipts.append({"omitted_row": row.row})
            continue
        next_state, receipt = BASE.try_write(cuts[-1], row)
        receipts.append(receipt)
        if next_state is None:
            break
        assert receipt["whole_K1_K2_K3"] == [True, True, True], receipt
        cuts.append(next_state)
    return cuts, receipts


def read(state, pair, want=None):
    _, receipt = BASE.try_write(state, R.step("named trial", pair, 8000))
    if want is not None:
        assert receipt["status"] == want, receipt
    return receipt["status"]


def row_correspondence(actual, omitted, erased):
    knots = tuple(step.row for step in erased if step.row in actual.roster)
    assert omitted.roster == tuple(row for row in actual.roster if row not in knots)
    assert all(set(row[2:]) <= actual.live and not (set(row[2:]) & omitted.live) for row in knots)


@dataclass(frozen=True)
class Loss:
    step: object
    watch: tuple
    previous: str | None


@dataclass(frozen=True)
class Carrier:
    a: tuple
    b: tuple
    pair: tuple
    maker: object


@dataclass(frozen=True)
class Return:
    steps: tuple
    losses: tuple
    daughters: tuple
    tens: tuple
    filter_step: object | None = None


def first_loss(add, opening_six):
    a = add("make A", opening_six[:2])
    b = add("make B", opening_six[2:4])
    g = add("g", (a.output[0], b.output[0]))
    source = Carrier(a.output[1:], b.output[1:], opening_six[4:], g)
    return (a, b, g), source, Loss(g, (opening_six[4], a.output[2]), None)


def check_descent(source, steps):
    local = set(source.a + source.b + source.maker.output)
    for step in steps:
        assert set(step.pair) <= local
        local.difference_update(step.pair)
        local.update(step.output)


def make_return(add, source, label):
    a, b = source.a, source.b
    cross = add(f"shorten both fives {label}", (a[0], b[0]))
    u = add(f"make U {label}", a[1:3])
    v = add(f"make V {label}", b[1:3])
    j = add(f"make J {label}", u.output[:2])
    k = add(f"make K {label}", v.output[:2])
    f = add(f"f{label}", (a[3], b[3]))
    l = add(f"make L {label}", u.output[2:4])
    m = add(f"make M {label}", v.output[2:4])
    gl = add(f"g{label}L", (j.output[0], l.output[0]))
    gr = add(f"g{label}R", (k.output[0], m.output[0]))
    steps = (cross, u, v, j, k, f, l, m, gl, gr)
    check_descent(source, steps)
    daughter_l = Carrier(j.output[1:], l.output[1:], u.output[4:], gl)
    daughter_r = Carrier(k.output[1:], m.output[1:], v.output[4:], gr)
    losses = (Loss(f, (j.output[1], k.output[1]), source.maker.role),
              Loss(gl, (u.output[4], j.output[1]), f.role),
              Loss(gr, (v.output[4], k.output[1]), f.role))
    return Return(steps, losses, (daughter_l, daughter_r), ((u.output[2:], j.output), (v.output[2:], k.output)))


def make_internal_filter_return(add, source, label):
    a, b = source.a, source.b
    z = add(f"first shortening {label}", (a[0], b[0]))
    t = add(f"second shortening {label}", (a[1], b[1]))
    q = add(f"double the residual triple {label}", a[2:4])
    j = add(f"make J {label}", q.output[:2])
    c = add(f"make C {label}", q.output[2:4])
    e = add(f"make E {label}", q.output[4:])
    cp = add(f"prepare C {label}", c.output[:2])
    ep = add(f"prepare E {label}", e.output[:2])
    l = add(f"first J double {label}", j.output[:2])
    m = add(f"second J double {label}", j.output[2:4])
    n = add(f"cross the J outputs {label}", (l.output[0], m.output[0]))
    f = add(f"f{label}", (j.output[4], l.output[1]))
    clean = add(f"spend the remaining original name {label}", (a[4], b[2]))
    cpp = add(f"second C double {label}", c.output[2:4])
    gc = add(f"g{label}L", (cp.output[0], cpp.output[0]))
    epp = add(f"second E double {label}", e.output[2:4])
    ge = add(f"g{label}R", (ep.output[0], epp.output[0]))
    steps = (z, t, q, j, c, e, cp, ep, l, m, n, f, clean, cpp, gc, epp, ge)
    check_descent(source, steps)
    daughters = (Carrier(cp.output[1:], cpp.output[1:], c.output[4:], gc),
                 Carrier(ep.output[1:], epp.output[1:], e.output[4:], ge))
    losses = (Loss(f, (c.output[4], e.output[4]), source.maker.role),
              Loss(gc, (c.output[4], cp.output[1]), f.role),
              Loss(ge, (e.output[4], ep.output[1]), f.role))
    return Return(steps, losses, daughters, ((c.output[2:], cp.output), (e.output[2:], ep.output)), clean)


def read_carrier(state, carrier):
    assert FAN.mixed_factor(state, (carrier.pair,), 1) == 2
    groups = (carrier.a, carrier.b, carrier.maker.output)
    assert FAN.mixed_factor(state, groups, 0) == 27900
    return {"opposite_pair": carrier.pair, "sixteen_groups": groups, "missing_words_on_sixteen": 27900}


def watch_loss(cuts, slot, loss):
    return [read(cuts[slot - 1], loss.watch), read(cuts[slot], loss.watch)]


def joint(state, left, right, expected):
    proposals = tuple(R.step("pay restored meeting", loss.watch, 8010 + 6 * i) for i, loss in enumerate((left, right)))
    return FAN.CUBE.both_orders(state, *proposals, expected)


def loss_omissions(tape, actual, losses, positions, tested):
    histories = {}
    for erased in losses[:-1]:
        role = erased.step.role
        start = positions[role] - 1
        held_suffix, paid = turn(actual[start], tape[start:], (role,))
        held = actual[:start] + held_suffix
        histories[role] = {"prefix_through_slot": len(held) - 1,
                           "first_block": paid[-1] if len(held) <= len(tape) else None}
        for event in losses:
            slot = positions[event.step.role]
            if positions[role] >= slot:
                continue
            if len(held) <= slot:
                assert event.previous != role, (role, event, paid[-1])
                continue
            row_correspondence(actual[slot], held[slot], (erased.step,))
            got = watch_loss(held, slot, event)
            if event.previous == role:
                assert got == ["written", "written"], (role, event, got)
            tested[event.step.role]["single_omissions"][role] = got
    return histories


def compare_swapped_first_cross(seed, tape, actual, first, block, positions):
    g = first.step
    c = block.steps[0]
    n = positions[g.role]
    assert positions[c.role] == n + 1
    swapped_tape = (*tape[:n - 1], c, g, *tape[n + 1:])
    swapped, receipts = turn(seed, swapped_tape)
    assert len(actual) == len(swapped), receipts[-1]
    assert watch_loss(swapped, n, first) == ["written", "refused"]
    for cut in (n + 1, -1):
        assert set(actual[cut].roster) == set(swapped[cut].roster)
        assert R.exact_equality(actual[cut], swapped[cut])
    cutoff = positions[block.losses[-1].step.role]
    omitted, paid = turn(seed, tape[:cutoff], (c.role,))
    assert len(omitted) == cutoff + 1, paid[-1]
    row_correspondence(actual[cutoff], omitted[-1], (c,))
    observed = [watch_loss(omitted, positions[event.step.role], event) for event in block.losses]
    assert observed == [["written", "written"]] * 3
    return {"earlier_crosses_in_swapped_order": [c.row, g.row], "first_watched_pair_is_lost_in_both_orders": first.watch,
            "same_roster_and_whole_reading_after_both": True, "omit_the_other_first_cross": observed}


def internal_filter_control(seed, tape, actual, entry, block, positions):
    through = positions[block.losses[-1].step.role]
    filter_step = block.filter_step
    readings = {}
    for label, erased, wanted in (
        ("omit_filter", (filter_step,), "refused"),
        ("omit_entry_and_filter", (entry, filter_step), "written"),
    ):
        held, receipts = turn(seed, tape[:through], tuple(x.role for x in erased))
        assert len(held) == through + 1, receipts[-1]
        row_correspondence(actual[through], held[-1], erased)
        observed = [watch_loss(held, positions[event.step.role], event) for event in block.losses[1:]]
        assert observed == [["written", wanted]] * 2
        readings[label] = observed
    return readings


def return_case(generations, inside_filter=False):
    add = birth_factory()
    opening = tuple(add(f"opening {i}", pair) for i, pair in enumerate(SHORT_OPEN, 1))
    seed, root = R.POLICY.seed(), opening[-1].output
    first, initial, loss = first_loss(add, root)
    build = make_internal_filter_return if inside_filter else make_return
    block = build(add, initial, "")
    returns = [block]
    if generations == 2:
        returns += [build(add, carrier, label) for carrier, label in zip(block.daughters, "LR")]
    tape = opening + first + tuple(step for part in returns for step in part.steps)
    losses = (loss, *(event for part in returns for event in part.losses))
    positions = {step.role: i for i, step in enumerate(tape, 1)}
    actual, actual_receipts = turn(seed, tape)
    assert len(actual) == len(tape) + 1, actual_receipts[-1]
    BASE.RAW(actual[len(opening)])
    assert FAN.mixed_factor(actual[len(opening)], (root,), 0) == 30
    tested = {event.step.role: {"watch": event.watch, "previous": event.previous, "single_omissions": {}}
              for event in losses}
    for event in losses:
        got = watch_loss(actual, positions[event.step.role], event)
        assert got == ["written", "refused"]
        tested[event.step.role]["actual"] = got
    histories = loss_omissions(tape, actual, losses, positions, tested)
    for event in block.losses[1:]:
        assert tested[event.step.role]["single_omissions"]["g"] == ["written", "refused" if inside_filter else "written"]

    separated = {initial.maker.role: read_carrier(actual[positions[initial.maker.role]], initial)}
    simultaneous = {}
    for part in returns:
        split = part.losses[0].step.role
        after_split = actual[positions[split]]
        assert all(FAN.mixed_factor(after_split, groups, 1) == 432 for groups in part.tens)
        separated[split] = {"tens": part.tens, "missing_words_each": 432}
        for c in part.daughters:
            separated[c.maker.role] = read_carrier(actual[positions[c.maker.role]], c)
        through_daughters = positions[part.losses[-1].step.role]
        without_split, _ = turn(seed, tape[:through_daughters], (split,))
        simultaneous[split] = joint(without_split[-1], *part.losses[1:], expected=not inside_filter)

    f = block.losses[0].step
    f_after = actual[positions[f.role]]
    first_f_control = {"inside_f_receipt": read(f_after, f.output[:2], "written"),
                       "f_receipt_to_either_ten": [read(f_after, (f.output[0], n), "refused") for n in block.losses[0].watch]}
    no_f, _ = turn(seed, tape[:positions[f.role]], (f.role,))
    first_f_control["same_receipt_trial_omitting_f"] = read(no_f[-1], f.output[:2], "unavailable")
    daughters_fresh = {}
    for daughter in block.losses[1:]:
        cut = actual[positions[daughter.step.role]]
        x, y = daughter.watch
        fresh = daughter.step.output[0]
        daughters_fresh[daughter.step.role] = [read(cut, (fresh, y), "written"), read(cut, (x, fresh), "refused")]

    blocks = {}
    producers = (block.steps[2],) if inside_filter else block.steps[1:5]
    for erased in producers:
        _, paid = turn(seed, tape, (erased.role,))
        blocked = paid[-1]
        assert blocked["status"] == "unavailable" and set(blocked["unavailable_names"]) <= set(erased.output)
        blocks[erased.role] = blocked

    result = {"generations": generations, "opening_even_six": root, "actual_rows": [step.row for step in tape],
              "births_with_actual_K1_K2_K3": len(actual_receipts), "losses": tested,
              "single_omission_histories": histories, "actual_released_factors": separated,
              "both_daughter_offers_in_both_orders": simultaneous,
              "fresh_f_receipt_controls": first_f_control, "fresh_daughter_receipt_controls": daughters_fresh,
              "omitting_a_producer_first_block": blocks}
    if inside_filter:
        result["effect_of_retaining_the_filter"] = internal_filter_control(seed, tape, actual, initial.maker, block, positions)
    else:
        result["exchange_two_earlier_crosses"] = compare_swapped_first_cross(seed, tape, actual, loss, block, positions)
    return result


def filtered_case(rows, split_slot, watched, sources, allow_joint, omit_both):
    add = birth_factory()
    filter_slot = split_slot + 1
    daughters = split_slot + 3, split_slot + 5
    labels = {9: "g", split_slot: "f", filter_slot: "exterior filter", daughters[0]: "gL", daughters[1]: "gR"}
    tape = tuple(add(labels.get(i, str(i)), pair) for i, pair in enumerate(rows, 1))
    slots = (9, split_slot, *daughters)
    losses = tuple((i, Loss(tape[i - 1], pair, None)) for i, pair in zip(slots, watched))
    seed = R.POLICY.seed()
    actual, actual_receipts = turn(seed, tape)
    assert len(actual) == len(tape) + 1, actual_receipts[-1]
    assert FAN.mixed_factor(actual[6], (R.fresh(39),), 0) == 30
    filtered = {}
    common = {}
    endings = {}
    for omit, expected in (
        ((), "0000"), ((9,), "1100"), ((split_slot,), "0111"),
        ((filter_slot,), "0000"), ((9, filter_slot), omit_both),
    ):
        names = tuple(tape[i - 1].role for i in omit)
        cuts, receipts = turn(seed, tape, names)
        assert len(cuts) == len(actual), receipts[-1]
        verdicts = []
        for (i, event), expect in zip(losses, expected):
            row_correspondence(actual[i], cuts[i], tuple(tape[x - 1] for x in omit))
            result = watch_loss(cuts, i, event)
            assert result == ["written", "written" if expect == "1" else "refused"], (omit, i, result)
            verdicts.append({"slot": i, "pair": event.watch, "before_after": result})
        key = ",".join(map(str, omit)) or "actual"
        filtered[key] = verdicts
        endings[omit] = cuts[-1]
        common[key] = [read(cuts[-1], event.watch, "written" if expect == "1" else "refused")
                       for (_, event), expect in zip(losses[-2:], expected[-2:])]

    both_tens = tuple((R.fresh(q)[2:], R.fresh(a)) for q, a in sources)
    daughter_data = []
    for (four, six), slot in zip(both_tens, daughters):
        second = tape[slot - 2].output
        carrier = Carrier(six[1:], second[1:], four[2:], tape[slot - 1])
        daughter_data.append(read_carrier(actual[slot], carrier))
    assert all(FAN.mixed_factor(actual[split_slot], groups, 1) == 432 for groups in both_tens)
    fresh = {}
    for i, event in losses[1:]:
        current = event.step.output[0]
        fresh[i] = [read(actual[i], (current, p)) for p in event.watch]
    f = tape[split_slot - 1]
    without_f = endings[(split_slot,)]
    simultaneous = joint(without_f, losses[-2][1], losses[-1][1], expected=allow_joint)
    missing_receipt = read(without_f, f.output[:2], "unavailable")
    return {"actual_rows": [r.row for r in tape], "births_with_actual_K1_K2_K3": len(tape),
            "split_tens": both_tens, "daughters": daughter_data, "literal_omissions_by_birth_slot": filtered,
            "daughter_offers_at_one_common_cut": common,
            "fresh_output_substitutions": fresh, "both_daughter_trials_after_omitting_f": simultaneous,
            "same_receipt_trial_with_f_unwritten": missing_receipt}


def joint_filtered_case():
    return filtered_case(JOINT_FILTERED, 21, ((43, 46), (118, 99), (109, 118), (115, 124)),
                         ((105, 117), (111, 123)), allow_joint=True, omit_both="1110")


def run(pilot, internal_pilot, joint_only):
    if pilot or internal_pilot:
        return return_case(1, inside_filter=internal_pilot)
    if joint_only:
        return joint_filtered_case()
    filtered = filtered_case(FILTERED, 23, ((43, 46), (130, 136), (91, 130), (97, 136)),
                             ((87, 129), (93, 135)), allow_joint=False, omit_both="1111")
    return {"short_case": return_case(2), "filtered_case": filtered,
            "internal_filter_case": return_case(2, inside_filter=True), "joint_filtered_case": joint_filtered_case()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="one generation of the short split")
    parser.add_argument("--internal-pilot", action="store_true", help="one generation with a filter inside the main part")
    parser.add_argument("--joint-only", action="store_true", help="only the alternative with joint restored offers")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    print(json.dumps(run(args.pilot, args.internal_pilot, args.joint_only), indent=2))
