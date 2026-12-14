"""Check two fresh copies of the paired 14-name loss at birth 35."""

import argparse
import json
from importlib.util import module_from_spec, spec_from_file_location
from itertools import count, product
from pathlib import Path


SPEC = spec_from_file_location("carry_physical_reference", Path(__file__).with_name("check.py"))
CHECK = module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
ADV, BASE, R, MissingQuery = CHECK.ADV, CHECK.BASE, CHECK.R, CHECK.MissingQuery
PAIR = CHECK.PAIR


def recipe(prefix, last):
    rows, names = list(prefix), count(9+6*len(prefix), 6)

    def pay(role, inputs):
        row = R.step(role, inputs, next(names))
        rows.append(row)
        return row.output

    q = pay("redeem old pair", last["ten"]["remainder"][2:])
    b = pay("B", q[:2])
    d = pay("D", q[2:4])
    c = pay("C", q[4:])
    i = pay("I", b[:2])
    s = pay("S", b[2:4])
    t = pay("T", i[:2])
    w = pay("W", (b[4], i[2]))
    pay("J", (t[0], w[0]))
    pay("high", (s[0], i[3]))

    watches = {"high": PAIR(d[4], c[4])}
    copies = {}
    for label, six in (("D", d), ("C", c)):
        a = pay(f"{label} first double", six[:2])
        b = pay(f"{label} second double", six[2:4])
        receipt = pay(f"{label} copy", (a[0], b[0]))
        watches[f"{label} copy"] = PAIR(six[4], a[1])
        copies[f"{label} copy"] = {"six": six, "pair": six[4:], "first": a, "second": b, "receipt": receipt}
    return tuple(rows), watches, copies, q


def slots_since_start(rows):
    return {row.role: slot for slot, row in enumerate(rows, 1)}


def word_table(factor, ordering):
    names, d, missing = factor
    assert set(ordering) == names
    return bytes(d.evaluate(missing, dict(zip(ordering, word, strict=True)))
                 for word in product((0, 1), repeat=len(ordering)))


def root_type(actual, prefix, last):
    old_slots = slots_since_start(prefix)
    first, second = (prefix[old_slots[label]-1].output for label in ("last first double", "last second double"))
    order = last["ten"]["remainder"][2:] + first + second
    names = frozenset(order)
    d, missing = BASE.FAN.local_factor(actual[-2], names)
    pay = prefix[-1]
    assert pay.role == "f" and pay.pair == (first[0], second[0])
    truth = word_table((names, d, missing), order)
    assert sum(truth) == 5640
    return order, pay.pair, truth


def check_six(factors, six):
    names, d, missing = next(unit for unit in factors if unit[0] == frozenset(six))
    assert missing == d.both(d.weight(names, (1, 2, 3, 4, 5)), d.parity(names, 0))


def same_unit(a, b):
    names, d, word = a
    other_names, other, other_word = b
    return names == other_names and word == other.copy_to(other_word, d)


def check_children(parts, copies):
    small, large = sorted(parts, key=lambda item: len(item[0]))
    two, d, missing = small
    assert two == frozenset(copies["pair"]) and missing == d.weight(two, (1,))
    sixteen, e, reduced = large
    groups = (copies["first"][1:], copies["second"][1:], copies["receipt"])
    assert sixteen == frozenset(sum(groups, ())) and len(sixteen) == 16
    assert reduced == e.all((e.parity(sixteen, 0), *(e.weight(g, range(1, len(g))) for g in groups)))
    return {"pair": sorted(two), "sixteen": sorted(sixteen), "sixteen_missing_words": e.count(reduced, sixteen)}


def actual_factors(state, tail, first_slot, reference, watches, copies, issued_six):
    d, missing = R.missing_diagram(state)
    factors, _ = CHECK.units(d, missing, state.live)
    template_names, template_pair, template = reference
    records, losses, tracked = {}, {}, {}
    for slot, row in enumerate(tail, first_slot):
        ix = next(i for i, (names, _, _) in enumerate(factors) if set(row.pair) <= names)
        old = factors.pop(ix)
        names, d, missing = old
        before = ADV.READER.meeting_pairs(d, missing, names)
        assert PAIR(*row.pair) in before
        phases = [p for p in (0, 1) if d.both(missing, d.parity(names, p))]
        assert len(phases) == 1
        next_names = (names - set(row.pair)) | set(row.output)
        next_word = R.reverse_write(d, missing, row.pair, row.output)
        assert next_word and not d.both(next_word, d.parity(next_names, phases[0]))
        parts, after = CHECK.units(d, next_word, next_names)
        factors.extend(parts)
        assert any(not d.evaluate(h, dict.fromkeys(n, 0)) for n, d, h in factors)
        lost = {x for x in before - after if set(x) <= next_names}
        losses[slot] = lost
        if row.role == "redeem old pair":
            check_six(factors, issued_six)
        if row.role == "high":
            for construction in copies.values():
                check_six(factors, construction["six"])
        if row.role in watches:
            assert watches[row.role] in lost
            records[row.role] = {"slot": slot, "watch": watches[row.role], "lost": len(lost)}
        if row.role in copies:
            names = copies[row.role]["pair"] + copies[row.role]["first"] + copies[row.role]["second"]
            mapping = dict(zip(template_names, names, strict=True))
            assert tuple(mapping[x] for x in template_pair) == row.pair
            assert word_table(old, names) == template
            children = check_children(parts, copies[row.role])
            assert children["sixteen_missing_words"] == 27900 and len(lost) == 20
            tracked[row.role] = parts
            records[row.role].update(type_map=mapping, acting_names=names, children=children)
    final_factors = {unit[0]: unit for unit in factors}
    for role, parts in tracked.items():
        descendants = frozenset().union(*(g for g, _, _ in parts))
        later = records[role]["slot"] - first_slot + 1
        assert all(descendants.isdisjoint(row.pair) for row in tail[later:])
        assert all(part[0] in final_factors and same_unit(part, final_factors[part[0]]) for part in parts)
        records[role]["both_parts_untouched_at_final_cut"] = True
    return records, losses, final_factors


def order(rows, requested):
    by_role = {row.role: row for row in rows[-6:]}
    return rows[:-6] + tuple(by_role[role] for role in requested)


def joint_control(omitted, copies, watches):
    cuts, _ = omitted
    retained = cuts[-1]
    result = {}
    for first, second in (("D copy", "C copy"), ("C copy", "D copy")):
        before = MissingQuery(retained)
        assert all(before.offered(watches[role]) for role in copies)
        proposed = R.step("joint control first watch", watches[first], 7900)
        following = MissingQuery((*retained, proposed))
        assert set(watches[second]) <= following.live
        assert not following.offered(watches[second])
        result[first] = {"first_watch": "written", "second_watch": "refused"}
    return result


def inspect(rows, prefix, state, reference, watches, copies, q, pilot):
    records, events, factors = actual_factors(state, rows[len(prefix):], len(prefix)+1, reference, watches, copies, q)
    actual = CHECK.raw_tape(rows)
    assert actual[1] is None
    assert set.union(*(set(names) for names in factors)) == MissingQuery(actual[0][-1]).live
    assert {record["slot"] for record in records.values()} == {slot for slot, lost in events.items() if lost}
    for role, record in records.items():
        verdict = CHECK.raw_comparison(actual, record["slot"], watches[role])
        assert verdict["watch_before_after"] == ["written", "refused"]
        record["actual_watch"] = verdict["watch_before_after"]
        record["omissions"] = {}

    slots = slots_since_start(rows)
    earlier = ("f", "high") if pilot else (*CHECK.HIGHS, "f", "high", "D copy", "C copy")
    joint = {}
    for source in earlier:
        tests = [role for role in records if slots[source] < slots[role]]
        if not tests:
            continue
        omitted = CHECK.raw_tape(rows, (source,))
        assert omitted[1] is None, (source, omitted[1])
        assert set(rows[slots[source]-1].output) <= MissingQuery(actual[0][-1]).live
        for role in tests:
            slot = slots[role]
            losing = events[slot] if role in copies else ()
            trial = CHECK.raw_comparison(omitted, slot, watches[role], losing)
            positive = source not in copies
            assert trial["watch_before_after"] == ["written", "written" if positive else "refused"]
            if losing:
                assert trial["restored"] == (20 if positive else 0)
            records[role]["omissions"][source] = trial
        if source in ("f", "high") and not pilot:
            joint[source] = joint_control(omitted, copies, watches)
    return factors, {"physical_rows": {row.role: row.row for row in rows}, "losses": records,
                     "joint_watch_controls_on_omission_tapes": joint}


def run(pilot):
    prefix, _, last = ADV.plan(3)
    physical, _ = CHECK.replay(R.POLICY.seed(), prefix)
    reference = root_type(physical, prefix, last)
    rows, watches, copies, q = recipe(prefix, last)
    result = {"source_type": {"slot": len(prefix), "input_names": reference[0], "paid_pair": reference[1],
                              "missing_words": sum(reference[2])}, "initial_redeemed_six": q}
    if pilot:
        _, check = inspect(rows[:-3], prefix, physical[-1], reference, watches, copies, q, True)
        return {**result, "pilot": check}

    d1, d2, dc = "D first double", "D second double", "D copy"
    c1, c2, cc = "C first double", "C second double", "C copy"
    orders = {"D block first": (d1, d2, dc, c1, c2, cc), "C block first": (c1, c2, cc, d1, d2, dc),
              "both prepared D copy first": (d1, c1, d2, c2, dc, cc),
              "both prepared C copy first": (d1, c1, d2, c2, cc, dc)}
    earlier = None
    result["orders"] = {}
    for label, arrangement in orders.items():
        final, report = inspect(order(rows, arrangement), prefix, physical[-1], reference, watches, copies, q, False)
        if earlier is None:
            earlier = final
        else:
            assert earlier.keys() == final.keys() and all(same_unit(earlier[names], final[names]) for names in final)
        result["orders"][label] = report
    result["all_four_whole_final_relations_agree"] = True
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(run(parser.parse_args().pilot), indent=2))
