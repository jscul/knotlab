"""Check complete parity-round predicates and two distinct present-state matches."""

import argparse
import importlib.util
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("parity_recipe", HERE.parent / "parity_replay/check.py")
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)
R = P.R


def block(kind, *groups):
    return kind, tuple(tuple(g) for g in groups)


def ordinary(names):
    names = tuple(names)
    kind = {1: "free", 2: "opposite"}.get(len(names), f"M{len(names)}")
    return block(kind, names)


def keep(group, removed):
    return tuple(x for x in group if x not in set(removed))


def flat(item):
    return tuple(x for g in item[1] for x in g)


def ready(layout, bit):
    r, l, one, zero = layout
    return [ordinary(g) for g in (r, l, one[bit:], zero[1-bit:])]


def local_groups(layout, plan, a, b, marked, cut):
    r, l, a_one, a_zero = layout
    pre = plan.pre
    b_one, b_zero, spare, reserve = (row.output for row in pre[:4])
    groups = [ordinary(l[4:]), ordinary(keep(r[3:], plan.input_pair[b].pair)),
              ordinary(plan.input_pair[b].output)]
    for p_one, p_zero, source, value, tagged in (
            (a_one, a_zero, pre[4:8], a, False),
            (b_one, b_zero, pre[8:12], b, marked)):
        short, long = (p_one, p_zero) if value else (p_zero, p_one)
        active, disabled = source[2+value].output, source[3-value].output
        groups += [ordinary(short[3:4]), ordinary((long[0], long[3]))]
        if tagged and value:
            groups.append(block("ten", keep(disabled, plan.marker.pair), plan.marker.output))
        else:
            groups.append(block("even", disabled))
        if tagged and not value:
            groups.append(block("conditional", active[4:], plan.marker.output))
        else:
            groups.append(ordinary(active[2:]))
    for alternatives, value in zip(plan.copies, (a, b, a, b)):
        groups.append(ordinary(alternatives[value].output))

    values = [(a, b), (1-a, 1-b), (1-(a & b), 1-((1-a) & (1-b)))]
    destinations = ((pre[4].output, pre[5].output), (pre[8].output, pre[9].output),
                    (plan.two_gates[0][0].output, plan.two_gates[0][1].output))
    if cut in (19, 20):
        assert marked
        groups += [ordinary(reserve), ordinary(spare[cut-18:]), ordinary(plan.two_gates[0][0].output)]
        if cut == 20:
            groups.append(ordinary(plan.two_gates[0][1].output))
        for i, ((h, j), bits) in enumerate(zip(destinations[:2], values)):
            spent_h = [h[pos] for pos, v in enumerate(bits) if v]
            spent_j = [j[pos] for pos, v in enumerate(bits) if not v]
            if i == 0:
                spent_h.append(h[2])
                spent_j += j[2:cut-16]
            groups += [ordinary(keep(h, spent_h)), ordinary(keep(j, spent_j))]
        return groups

    assert cut == 32 + int(marked)
    for gate, (h, j), bits in zip((*plan.two_gates, plan.last_gate), destinations, values):
        h_old = [h[3], *(h[i] for i, v in enumerate(bits) if not v)]
        j_old = [j[i] for i, v in enumerate(bits) if v]
        groups += [ordinary(g) for g in (h_old, j_old) if g]
        truth = int(all(bits))
        groups.extend((ordinary(gate[2+truth].output[1:]), block("even", gate[3-truth].output)))
    for alternatives, bits in zip(plan.to_last_gate, values):
        groups.append(ordinary(alternatives[int(all(bits))].output))
    groups += [ordinary(plan.reports[a ^ b].output), ordinary(spare[3:]),
               ordinary(plan.two_gates[1][0].output[1:])]
    return groups


def rows(plan, a, b, marked=True):
    return [*plan.pre, *([plan.marker] if marked else []), plan.input_pair[b],
            *(options[v] for options, v in zip(plan.copies, (a, b, a, b))),
            *plan.two_gates[0], *plan.two_gates[1],
            *(options[v] for options, v in zip(plan.to_last_gate, (a & b, (1-a) & (1-b)))),
            *plan.last_gate, plan.reports[a ^ b]]


def pay(state, operations):
    for row in operations:
        state, receipt = state.attempt(row)
        assert state is not None, receipt
    return state


def formula(d, item):
    kind, groups = item
    def mixed(g):
        return d.weight(g, range(1, len(g)))
    if kind in ("even", "ten"):
        return d.all([*(mixed(g) for g in groups), d.parity(flat(item), int(kind == "ten"))])
    if kind == "conditional":
        pair, six = groups
        return d.both(mixed(six), d.either(mixed(pair), d.parity(six, 0)))
    return 1 if kind == "free" else mixed(groups[0])


def assert_full(state, groups):
    all_names = [x for g in groups for x in flat(g)]
    assert len(all_names) == len(state.live) and set(all_names) == state.live
    d, h = R.missing_diagram(state)
    expected = d.all([d.parity(sorted(state.live), (len(state.roster)-1) % 2),
                      *(formula(d, g) for g in groups)])
    assert expected == h, (len(state.roster)-1, Counter(g[0] for g in groups))


def assert_template(layout, plan, a, b, cut, groups):
    boundary = 1
    entrance = ready(layout, a)
    names = {x for g in entrance for x in flat(g)} | {boundary}
    d = R.FIRST.DIAGRAM()
    h = d.all([d.parity(sorted(names), 0), *(formula(d, g) for g in entrance)])
    for row in rows(plan, a, b)[:cut]:
        h = R.reverse_write(d, h, row.pair, row.output)
        names.difference_update(row.pair)
        names.update(row.output)
        fresh = R.FIRST.DIAGRAM()
        h = d.copy_to(h, fresh)
        d = fresh
    assert names == {x for g in groups for x in flat(g)} | {boundary}
    assert h == d.all([d.parity(sorted(names), cut % 2), *(formula(d, g) for g in groups)])
    assert all(d.fix(h, boundary, v) != 0 for v in (0, 1))


def history(bits, marked):
    state, layout, _ = P.opening(0)
    retired = [ordinary(g) for g in ((7, 8), (12, 13, 14), (18, 19, 20), (24, 25, 26), R.fresh(60))]
    a = 0
    for i, b in enumerate(bits, 1):
        plan = P.make_plan(layout, i)
        state = pay(state, rows(plan, a, b, marked))
        retired.extend(local_groups(layout, plan, a, b, marked, 32+int(marked)))
        a ^= b
        layout = plan.keep
        assert_full(state, retired + ready(layout, a))
    return state, retired, layout, a


def bijection(local, present, pinned=()):
    # Keep identical sets wherever possible so tables at different cuts use the
    # same names unless a witness actually borrows a previous group.
    outside = list(present)
    mapping = {}
    for g in sorted(local, key=lambda x: (not any(i in flat(x) for i, _ in pinned), x not in present)):
        images = [h for h in outside if h[0] == g[0]]
        for i, j in pinned:
            if i in flat(g):
                images = [h for h in images if j in flat(h)]
        assert images, g
        h = g if g in images else images[0]
        outside.remove(h)
        for left, right in zip(g[1], h[1]):
            right = list(right)
            for i, j in pinned:
                if i in left:
                    index, other = left.index(i), right.index(j)
                    right[index], right[other] = right[other], right[index]
            mapping.update(zip(left, right))
    return mapping, outside


def rename(groups, correspondence):
    return [block(kind, *([correspondence[x] for x in g] for g in lists)) for kind, lists in groups]


def transplant():
    old, retired, layout, a = history((1, 1), True)
    assert a == 0
    plan = P.make_plan(layout, 3)
    tape = rows(plan, 0, 0)
    s19 = pay(old, tape[:19])
    local19 = local_groups(layout, plan, 0, 0, True, 19)
    full19 = retired + local19
    assert_full(s19, full19)
    other19 = local_groups(layout, plan, 1, 1, True, 19)
    assert_template(layout, plan, 1, 1, 19, other19)
    spare, old_j = tape[19].pair
    old_h = plan.pre[4].output[3]
    matched, outside19 = bijection(other19, full19, ((spare, spare), (old_j, old_h)))
    assert any(g[0] == "M6" for g in outside19)
    assert_full(s19, outside19 + rename(other19, matched))
    actual = R.POLICY.physical.Birth("changed witness at birth 20", (spare, old_h), tape[19].output)
    s20 = pay(s19, [actual])
    full20 = list(full19)
    for name in actual.pair:
        prior, = [g for g in full20 if name in flat(g)]
        assert prior[0] == "M5"
        full20.remove(prior)
        full20.append(ordinary(keep(flat(prior), actual.pair)))
    full20.append(ordinary(actual.output))
    assert_full(s20, full20)
    local20 = local_groups(layout, plan, 0, 0, True, 20)
    assert_template(layout, plan, 0, 0, 20, local20)
    matched, outside20 = bijection(local20, full20)
    assert any(g[0] == "M6" for g in outside20)
    assert_full(s20, outside20 + rename(local20, matched))
    state = s20
    for row in tape[20:]:
        for options in (*plan.to_last_gate, plan.reports):
            if row in options:
                d, h = R.missing_diagram(state)
                verdicts = [R.POLICY.joint(d, h, [tuple(matched[x] for x in opt.pair)]) for opt in options]
                assert verdicts == [opt == row for opt in options]
        state = pay(state, [R.POLICY.physical.Birth(row.role, tuple(matched[x] for x in row.pair), row.output)])
        matched.update((x, x) for x in row.output)
    fixed_end = local_groups(layout, plan, 0, 0, True, 33) + ready(plan.keep, 0)
    normal = pay(s19, tape[19:])
    assert_full(normal, retired + fixed_end)
    switched_end = outside20 + rename(fixed_end, matched)
    assert_full(state, switched_end)
    usual = Counter(g[0] for g in retired + fixed_end)
    changed = Counter(g[0] for g in switched_end)
    assert changed-usual == {"M3": 1, "M4": 1}
    assert usual-changed == {"M5": 1, "opposite": 1}
    return {"word": "110", "names": len(state.live), "birth_20_fixed": tape[19].pair,
            "birth_20_changing_match": actual.pair, "usual_inventory": usual,
            "changed_match_inventory": changed, "both_cuts_match_whole_relations": True}


def collision(bits1, bits2, marked):
    a, g, layout_a, bit_a = history(bits1, marked)
    b, h, layout_b, bit_b = history(bits2, marked)
    g = g + ready(layout_a, bit_a)
    h = h + ready(layout_b, bit_b)
    mapping, outside = bijection(g, h)
    assert not outside
    assert_full(b, rename(g, mapping))
    return {"inputs": [bits1, bits2], "latest": [bit_a, bit_b], "names": len(a.live),
            "whole_isomorphic_under_one_bijection": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    if parser.parse_args().pilot:
        state, _, _, bit = history((1,), True)
        print(json.dumps({"pilot_width": len(state.live), "latest": bit}))
    else:
        print(json.dumps({"unmarked": collision((1, 1), (0, 1), False),
                          "marked": collision((1, 1, 0), (0, 1, 1), True),
                          "changing_match": transplant()}, indent=2))
