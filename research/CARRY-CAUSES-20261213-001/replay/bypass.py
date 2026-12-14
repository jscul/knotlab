"""Can birth 35 reach two fresh copies past an expired first copy?"""

import argparse
import json
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import count
from math import comb, prod
from pathlib import Path


def load(label, relative):
    spec = spec_from_file_location(label, Path(__file__).with_name(relative))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FORK = load("exact_fork_reference", "fork.py")
STOCK = load("exact_stock_reference", "stock.py")
CHECK, ADV, R = FORK.CHECK, FORK.ADV, FORK.R
PAIR = CHECK.PAIR


def plan(prefix, prior, effect):
    source = list(prefix)
    names = count(9+6*len(source), 6)

    def pay(role, inputs):
        row = R.step(role, inputs, next(names))
        source.append(row)
        return row.output

    q = pay("redeem birth 35", prior["ten"]["remainder"][2:])
    a = pay("first X first double", q[:2])
    b = pay("first X second double", q[2:4])
    receipt = pay("first X", (a[0], b[0]))
    first = {"pair": q[4:], "first": a, "second": b, "receipt": receipt}

    rows, watches, copies, q_next = FORK.recipe(tuple(source), {"ten": {"remainder": q[2:]}})
    probe = receipt[:2] if effect == "spend receipt" else (a[1], b[1])
    outside = R.step(effect, probe, 900)
    after_redeem = len(source)+1
    rows = rows[:after_redeem] + (outside,) + rows[after_redeem:]
    watches["first X"] = PAIR(q[4], a[1])
    return rows, watches, {"first X": first, **copies}, q_next


def complete_factors(diagram, word, names):
    result, menu = CHECK.units(diagram, word, names)
    assert len(menu) == sum(comb(len(group), 2) for group, _, _ in result)
    return result, menu


def type_order(part, reference):
    names, d, missing = part
    if len(names) != 14 or d.count(missing, names) != sum(reference):
        return None
    positions = tuple(sorted(names))
    truth = FORK.word_table(part, tuple(reversed(positions)))
    buffer = bytearray(len(truth)//8)
    for i, value in enumerate(truth):
        buffer[i//8] |= value << (i % 8)
    table = int.from_bytes(buffer, "little")
    groups = [tuple(positions[i] for i in subset) for subset in STOCK.mandatory_sixes(14, table)]
    if len(groups) != 2 or set(groups[0]) & set(groups[1]):
        return None
    leftover = tuple(sorted(names - set(groups[0]) - set(groups[1])))
    ordering = leftover + sum(groups, ())
    return ordering if FORK.word_table(part, ordering) == reference else None


def material_run(state, tail, first_slot, reference, copies):
    _, _, truth = reference
    d, missing = R.missing_diagram(state)
    factors, _ = complete_factors(d, missing, state.live)
    charges, events, ready, children = {}, {}, {}, {}
    for slot, row in enumerate(tail, first_slot):
        x_now = [item for item in (type_order(factor, truth) for factor in factors) if item]
        if x_now:
            ready[slot-1] = x_now
        ix = next(i for i, (names, _, _) in enumerate(factors) if set(row.pair) <= names)
        old = factors[ix]
        names, d, missing = old
        size = len(names)
        eligible = sum(len(group) for group, _, _ in factors if len(group) >= 2)
        total_pairs = sum(comb(len(group), 2) for group, _, _ in factors)
        charges[slot] = {"payment": row.role, "part_size": size, "eligible_names": eligible, "legal_pairs": total_pairs,
                         "uniform_first_name": str(Fraction(2, eligible*(size-1))),
                         "uniform_pairs": str(Fraction(1, total_pairs))}
        factors.pop(ix)
        before = ADV.READER.meeting_pairs(d, missing, names)
        assert PAIR(*row.pair) in before
        phases = [p for p in (0, 1) if d.both(missing, d.parity(names, p))]
        assert len(phases) == 1
        new_names = (names - set(row.pair)) | set(row.output)
        new_word = R.reverse_write(d, missing, row.pair, row.output)
        assert new_word and not d.both(new_word, d.parity(new_names, phases[0]))
        parts, after = complete_factors(d, new_word, new_names)
        factors.extend(parts)
        assert any(not d.evaluate(h, dict.fromkeys(n, 0)) for n, d, h in factors)
        events[row.role] = {p for p in before - after if set(p) <= new_names}

        compatible_x = any(frozenset(layout) == names and
                           any(x in layout[2:8] and y in layout[8:] for x, y in (row.pair, row.pair[::-1]))
                           for layout in x_now)
        assert compatible_x == (row.role in copies), (slot, row.role, x_now)
        if row.role in copies:
            assert len(events[row.role]) == 20
            leaves = FORK.check_children(parts, copies[row.role])
            assert leaves["sixteen_missing_words"] == 27900
            children[row.role] = (slot, parts, leaves)

    frame = {unit[0]: unit for unit in factors}
    report = {}
    for role, (slot, parts, leaves) in children.items():
        seen = [r.role for r in tail[slot-first_slot+1:]
                if set(r.pair) & set(leaves["pair"] + leaves["sixteen"])]
        report[role] = {"slot": slot, **leaves, "later_payments_in_children": seen}
        if role != "first X":
            assert not seen and all(part[0] in frame and FORK.same_unit(part, frame[part[0]]) for part in parts)
            report[role]["untouched_at_final_cut"] = True
    return events, report, ready, charges


def parity_prefix(seed, rows, q, control):
    cut = FORK.slots_since_start(rows)[control]
    result = {}
    for source in ((), ("f",), ("first X",)):
        states, receipts = CHECK.replay(seed, rows[:cut], source)
        label = source[0] if source else "actual"
        reads = {slot: CHECK.parity_read(states[slot], q) for slot in (cut-1, cut) if slot < len(states)}
        entry = {"parities": reads}
        if len(states) <= cut:
            entry["blocked"] = receipts[-1]
        result[label] = entry
    return result


def check_descent(names, rows):
    current = set(names)
    for row in rows:
        assert set(row.pair) <= current, row
        current.difference_update(row.pair)
        current.update(row.output)


def inspect(seed, prefix, state, reference, prior, control, pilot=False):
    rows, watches, copies, new_six = plan(prefix, prior, control)
    slots = FORK.slots_since_start(rows)
    parity = parity_prefix(seed, rows, new_six, control)
    end = slots[control]
    assert parity["actual"]["parities"] == {end-1: [0], end: [0]}
    assert parity["f"]["parities"] == {end-1: [0, 1], end: [0, 1]}
    if control == "spend receipt":
        assert parity["first X"]["blocked"]["unavailable_names"] == [237, 238]
    else:
        assert parity["first X"]["parities"] == {end-1: [0, 1], end: [0]}
    if pilot:
        rows = rows[:end]
    check_descent(prior["ten"]["remainder"][2:], rows[len(prefix):])
    check_descent(new_six, rows[end:])
    events, children, ready, charges = material_run(state, rows[len(prefix):], len(prefix)+1, reference, copies)
    actual = CHECK.raw_tape(rows)
    assert actual[1] is None
    probes = {}
    for role, slot in slots.items():
        if slot <= len(prefix) or slot > len(rows):
            continue
        assert bool(events[role]) == (role in watches)
        if role in watches:
            trial = CHECK.raw_comparison(actual, slot, watches[role])
            assert trial["watch_before_after"] == ["written", "refused"]
            probes[role] = {"slot": slot, "watch": watches[role], "actual_losses": len(events[role]), "omissions": {}}
    sources = ("f", "first X") if pilot else ("f", "first X", "high")
    for source in sources:
        tape = CHECK.raw_tape(rows, (source,))
        for role, probe in probes.items():
            if slots[source] >= probe["slot"]:
                continue
            trial = CHECK.raw_comparison(tape, probe["slot"], watches[role], events[role] if role in copies else ())
            if source == "first X" and control == "spend receipt":
                assert trial["blocked"]["slot"] == slots[control]
                assert trial["blocked"]["missing"] == [237, 238]
            elif source == "first X":
                assert trial["watch_before_after"] == ["written", "refused"]
                assert trial.get("restored", 0) == 0
            else:
                assert trial["watch_before_after"] == ["written", "written"]
                assert trial.get("restored", 20) == 20
            probe["omissions"][source] = trial
    assert children["first X"]["later_payments_in_children"] == ["redeem old pair", control]
    probabilities = {key: str(prod(Fraction(step[key]) for step in charges.values()))
                     for key in ("uniform_first_name", "uniform_pairs")}
    return {"actual_rows_after_35": {row.role: row.row for row in rows[len(prefix):]}, "through": len(rows),
            "all_payments_in_original_pair_daughter": True,
            "all_post_control_payments_in_newest_six_descendants": True,
            "parities_before_and_after_exterior_payment": parity, "ready_X_factors_by_cut": ready,
            "named_actual_losses": probes, "copy_children": children, "per_payment_charges": charges,
            "conditional_global_path_probability": probabilities}


def run(pilot):
    seed = R.POLICY.seed()
    prefix, _, last = ADV.plan(3)
    old, _ = CHECK.replay(seed, prefix)
    reference = FORK.root_type(old, prefix, last)
    return {control: inspect(seed, prefix, old[-1], reference, last, control, pilot)
            for control in ("spend receipt", "cross two fives")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(run(parser.parse_args().pilot), indent=2))
