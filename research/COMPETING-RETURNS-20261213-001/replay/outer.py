"""Named exterior preparations and two-way omissions from the advanced loss."""

import argparse
import json
from itertools import combinations, product

from advance import BASE, R, READER, Cut, fixture, legal, literal_watch, lost_pairs, pair


H = "advanced loss"


def plan(n):
    previous, _, names = fixture()
    rows = list(previous[:names["ready"]])

    def pay(role, inputs):
        row = R.step(role, inputs, 9 + 6 * len(rows))
        rows.append(row)
        return row.output

    a = names["V"]
    p = pay("p", (names["U"][0], names["B"][0]))
    b = pay("outer double", a[:2])
    c = pay("outer C", (a[2], b[0]))
    q = pay("outer Q", (a[3], b[1]))
    u = pay("outer auxiliary double", b[2:4])
    pin_start = len(rows)
    i = pay("C first double", c[:2])
    j = pay("C second double", c[2:4])
    k = pay("C third double", c[4:])
    pay("C first cross", (i[0], j[0]))
    pay("pin C odd", (i[1], k[0]))
    c_rows = tuple(rows[pin_start:])

    root = q
    leaves = []
    for depth in range(1, n):
        def high(label, inputs):
            return pay(f"high {depth} {label}", inputs)

        high_b = high("B", root[:2])
        d = high("D", root[2:4])
        leaves.append(high("T", root[4:]))
        high_i = high("I", high_b[:2])
        s = high("S", high_b[2:4])
        private_t = high("private T", high_i[:2])
        w = high("W", (high_b[4], high_i[2]))
        high("J", (private_t[0], w[0]))
        high("payment", (s[0], high_i[3]))
        root = d
    leaves.append(root)
    q_rows = tuple(rows[pin_start + len(c_rows):])
    pay("f", (b[4], u[0]))
    pay("retire h", names["F"][:2])
    pay("retire p", p[:2])
    watches, controls, alternatives = {}, {}, {}
    for index, leaf in enumerate(leaves, 1):
        double = pay(f"leaf {index} double", leaf[:2])
        first_cross = pay(f"leaf {index} first cross", (leaf[2], double[0]))
        label = f"g{index}"
        output = pay(label, (leaf[3], first_cross[0]))
        watches[label] = pair(leaf[4], double[1])
        controls[label] = pair(double[1], output[0])
        alternatives[label] = pair(leaf[3], double[2])
    return tuple(rows), {"A": a, "C": c, "Q": q, "leaves": tuple(leaves), "g_watches": watches,
                         "fresh_controls": controls, "alternatives": alternatives,
                         "C_rows": c_rows, "Q_rows": q_rows, "p_watch": pair(a[0], names["U"][4]),
                         "exterior_inputs": pair(names["t"], names["U"][1])}


def replace_receipt_spends(rows, inputs):
    result = []
    for row in rows:
        if row.role == "retire h":
            result.append(R.step("exterior bridge", inputs, row.output[0]))
        elif row.role != "retire p":
            result.append(row)
    return tuple(result)


def descendants(original, rows):
    names = set(original)
    for row in rows:
        assert set(row.pair) <= names
        names.difference_update(row.pair)
        names.update(row.output)
    return tuple(sorted(names))


def old_parities(state, groups):
    diagram, missing = R.missing_diagram(state)
    for names, _ in groups:
        assert set(names) <= state.live
    return [bits for bits in product((0, 1), repeat=len(groups))
            if diagram.all((missing, *(diagram.parity(names, old ^ shift)
                                       for (names, shift), old in zip(groups, bits, strict=True))))]


def flip_entrances(state, names, shift, watched):
    diagram, missing = R.missing_diagram(state)
    assert set(watched) <= set(names) <= state.live
    result = []
    for old in (0, 1):
        section = diagram.both(missing, diagram.parity(names, old ^ shift))
        a, b = watched
        oriented = {(x, y): diagram.fix(diagram.fix(section, a, x), b, y)
                    for x, y in product((0, 1), repeat=2)}
        if any(diagram.both(oriented[0, y], oriented[1, 1-y]) for y in (0, 1)):
            result.append(old)
    return result


def physical_compare(actual, other, omitted, slot, watch, actual_pairs):
    cuts, receipts = other
    if len(cuts) <= slot:
        return {"blocked": receipts[-1], "last_legal_cut": len(cuts)-1}
    BASE.row_correspondence(actual[slot], cuts[slot], omitted)
    before, after = (Cut.of(state) for state in cuts[slot-1:slot+1])
    return {"watch_before_after": [literal_watch(state.state, watch) for state in (before, after)],
            "restored_actual_pairs": len(actual_pairs & before.offers & after.offers)}


def inspect(seed, rows, names, pilot=False):
    slots = {row.role: i for i, row in enumerate(rows, 1)}
    f_slot = slots["f"]
    if pilot:
        rows = rows[:f_slot]
    by_label = {row.role: row for row in rows}
    actual, receipts = legal(seed, rows)
    menus = [Cut.of(state) for state in actual]
    assert BASE.FAN.mixed_factor(actual[slots["p"]], (names["A"],), 0) == 30
    variants = ((H,), ("p",), (H, "p"))
    exterior = "exterior bridge"
    g_variants = (*variants, ("f",))
    if exterior in by_label:
        g_variants = (*g_variants, (exterior,))
    omissions = {labels: BASE.turn(seed, rows, labels) for labels in g_variants}

    def compare(labels, slot, watched, losses):
        omitted = tuple(by_label[label] for label in labels)
        return physical_compare(actual, omissions[labels], omitted, slot, watched, losses)

    c_rows, q_rows = (names[key] for key in ("C_rows", "Q_rows"))
    sectors = ((descendants(names["C"], c_rows), len(c_rows) % 2),
               (descendants(names["Q"], q_rows), len(q_rows) % 2))
    moving_pair = pair(names["leaves"][0][0], names["leaves"][-1][0])
    before, after = menus[f_slot-1:f_slot+1]
    old_losses = lost_pairs(before, after)
    cross_leaf = {pair(a, b) for one, two in combinations(names["leaves"], 2) for a, b in product(one, two)}
    assert cross_leaf <= old_losses
    assert [literal_watch(state.state, moving_pair) for state in (before, after)] == ["written", "refused"]
    assert old_parities(before.state, sectors) == [(1, 0), (1, 1)]
    assert old_parities(after.state, sectors) == [(1, 0)]
    mixed = [BASE.FAN.mixed_factor(after.state, (leaf,), 0) for leaf in names["leaves"]]
    assert mixed == [30] * len(names["leaves"])
    restored_f = {}
    for labels in variants:
        omitted, _ = omissions[labels]
        answer = compare(labels, f_slot, moving_pair, old_losses)
        assert answer["watch_before_after"] == ["written", "written"]
        prior, later = (Cut.of(state) for state in omitted[f_slot-1:f_slot+1])
        answer["restored_cross_leaf_pairs"] = len(cross_leaf & prior.offers & later.offers)
        assert answer["restored_cross_leaf_pairs"] == len(cross_leaf)
        answer["C_Q_old_parities_after_f"] = old_parities(later.state, sectors)
        assert (1, 1) in answer["C_Q_old_parities_after_f"]
        restored_f[" + ".join(labels)] = answer

    p_slot = slots["p"]
    without_h, _ = omissions[(H,)]
    p_before, p_after = (Cut.of(state) for state in without_h[p_slot-1:p_slot+1])
    answer = {"rows": {row.role: row.row for row in rows}, "leaf_names": names["leaves"],
              "all_actual_births_pass_K1_K2_K3": all(r["whole_K1_K2_K3"] == [True, True, True] for r in receipts),
              "p_without_h": {"usual_watch_before_after": [literal_watch(cut.state, names["p_watch"])
                                                           for cut in (p_before, p_after)],
                              "survivor_losses": len(lost_pairs(p_before, p_after))},
              "f": {"slot": f_slot, "watch": moving_pair, "watch_before_after": ["written", "refused"],
                    "actual_losses": len(old_losses), "cross_leaf_pairs_lost": len(cross_leaf),
                    "C_Q_old_parities": [old_parities(cut.state, sectors) for cut in (before, after)],
                    "leaf_missing_word_counts": mixed, "omissions": restored_f}}
    if pilot:
        return answer

    expired = {}
    for source, name in ((H, "retire h"), ("p", "retire p")):
        if name not in slots:
            continue
        slot = slots[name]
        omitted, entries = omissions[(source,)]
        assert len(omitted) == slot
        assert entries[-1]["role"] == name and entries[-1]["status"] == "unavailable"
        assert set(by_label[name].pair) <= set(by_label[source].output)
        assert all(set(by_label[source].output).isdisjoint(row.pair) for row in rows[slots[source]:slot-1])
        assert not lost_pairs(*menus[slot-1:slot+1])
        expired[source] = {"slot": slot, "inputs": by_label[name].pair, "blocked_omission": entries[-1]}
    answer["retirements"] = expired

    if exterior in by_label:
        slot = slots[exterior]
        before, after = menus[slot-1:slot+1]
        part = next(group for group in READER.components(before.state.live, before.offers)
                    if set(names["exterior_inputs"]) <= set(group))
        assert len(part) == 22
        alive = {label: by_label[label].output for label in (H, "p")}
        assert set(alive[H] + alive["p"]) <= actual[-1].live
        sections = {}
        for labels in ((), *variants):
            cuts = actual if not labels else omissions[labels][0]
            assert len(cuts) == len(rows)+1, labels
            sections[" + ".join(labels) or "actual"] = [old_parities(cut, sectors)
                                                          for cut in cuts[slot-1:slot+1]]
        for label in (H, "p"):
            assert sections[label] == [[(1, 0), (1, 1)], [(1, 0)]]
        assert sections[f"{H} + p"] == [[(1, 0), (1, 1)]] * 2
        exterior_losses = len(lost_pairs(before, after))
        assert exterior_losses == 0
        answer[exterior] = {"slot": slot, "inputs": names["exterior_inputs"], "part_before": sorted(part),
                            "receipt_names_still_live_at_end": alive,
                            "C_Q_old_parities_before_after": sections,
                            "actual_losses": exterior_losses}

    answer["g"] = {}
    for leaf, (label, watch) in zip(names["leaves"], names["g_watches"].items(), strict=True):
        slot = slots[label]
        before, after = menus[slot-1:slot+1]
        losses = lost_pairs(before, after)
        assert watch in losses
        tested = {" + ".join(omitted): compare(omitted, slot, watch, losses) for omitted in g_variants}
        full_restoration = {"watch_before_after": ["written", "written"], "restored_actual_pairs": len(losses)}
        assert tested["f"] == full_restoration
        no_f, _ = omissions[("f",)]
        leaf_rows = rows[slot-3:slot]
        after_names = descendants(leaf, leaf_rows)
        entrances = {"actual_after": flip_entrances(after.state, after_names, 1, watch),
                     "f_omitted_after": flip_entrances(no_f[slot], after_names, 1, watch)}
        assert entrances == {"actual_after": [], "f_omitted_after": [1]}
        if expired:
            assert all(tested[" + ".join(key)]["blocked"]["status"] == "unavailable" for key in variants)
        if exterior in by_label:
            for source in (H, "p", exterior):
                assert tested[source] == {"watch_before_after": ["written", "refused"], "restored_actual_pairs": 0}
            assert tested[f"{H} + p"] == full_restoration
        elif not expired:
            assert all(tested[" + ".join(key)] == full_restoration for key in variants)
        control = names["fresh_controls"][label]
        assert literal_watch(after.state, control) == "written"
        other = R.step("use another double slot instead", names["alternatives"][label], 7900)
        altered, attempt = R.attempt(before.state, other)
        alternative = {"inputs": other.pair, "status": attempt["status"]}
        if altered is not None:
            alternative["same_watch_after"] = literal_watch(altered, watch)
            altered_section, _ = R.attempt(no_f[slot-1], other)
            assert altered_section is not None
            new_names = descendants(leaf, (*leaf_rows[:2], other))
            alternative["f_omitted_entrance_parities"] = flip_entrances(altered_section, new_names, 1, watch)
        answer["g"][label] = {"slot": slot, "watch": watch, "watch_before_after": [literal_watch(cut.state, watch)
                                                                                   for cut in (before, after)],
                              "actual_losses": len(losses), "omissions": tested, "fresh_offer": control,
                              "watch_after_by_leaf_entrance": entrances, "alternate_last_cross": alternative}
    return answer


def run(pilot):
    seed = R.POLICY.seed()
    rows, names = plan(2)
    actual = inspect(seed, rows, names, pilot=pilot)
    if pilot:
        return actual
    held = tuple(row for row in rows if not row.role.startswith("retire "))
    exterior = replace_receipt_spends(rows, names["exterior_inputs"])
    assert tuple(row for row in exterior if row.role != "exterior bridge") == held
    long_rows, long_names = plan(3)
    return {"two_leaves": actual, "retirements_held_out": inspect(seed, held, names),
            "exterior_bridge": inspect(seed, exterior, names), "three_leaves": inspect(seed, long_rows, long_names)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
