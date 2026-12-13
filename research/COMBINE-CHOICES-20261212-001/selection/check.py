"""Check all stages of the two-parity interface, including external flips."""

import argparse
import importlib.util
import json
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("named_parity_plan", HERE.parent / "parity_replay/check.py")
named = importlib.util.module_from_spec(spec)
spec.loader.exec_module(named)
physical = named.R
boundary = 1


def mixed(d, group):
    return d.weight(group, range(1, len(group)))


def stages(plan, a, b):
    for birth in (*plan.pre, plan.marker):
        yield birth, (birth,), None
    yield plan.input_pair[b], plan.input_pair, "free"
    for pair, chosen in zip(plan.copies, (a, b, a, b)):
        yield pair[chosen], pair, "only"
    for birth in (*plan.two_gates[0], *plan.two_gates[1]):
        yield birth, (birth,), None
    for pair, chosen in zip(plan.to_last_gate, (a & b, (1 - a) & (1 - b))):
        yield pair[chosen], pair, "only"
    for birth in plan.last_gate:
        yield birth, (birth,), None
    yield plan.reports[a ^ b], plan.reports, "only"


def case(a, b, limit):
    layout = tuple(physical.fresh(i) for i in (10, 20, 30, 40))
    reserve, other, a_one, a_zero = layout
    groups = (reserve, other, a_one[a:], a_zero[1-a:])
    local = set().union(*groups)
    d = physical.FIRST.DIAGRAM()
    h = d.all([d.parity(sorted(local | {boundary}), 0), *(mixed(d, group) for group in groups)])
    plan = named.make_plan(layout, 1)
    steps = list(stages(plan, a, b))
    assert len(steps) == 33
    smallest = 1000
    cuts = []
    for s in range(limit + 1):
        names = sorted(local | {boundary})
        assert len(local) == 23 + 4*s
        assert all(d.fix(h, boundary, q) != 0 for q in (0, 1))
        offers = physical.FIRST.READER.meeting_pairs(d, h, names)
        parts = physical.FIRST.READER.components(names, offers)
        core = next(set(group) for group in parts if boundary in group)
        smallest = min(smallest, len(core) - 1)
        assert len(core) - 1 > 10
        separate = [set(group) for group in parts if boundary not in group]
        assert all(len(group) in (2, 6, 10) for group in separate)
        tens = [group for group in separate if len(group) == 10]
        assert tens == ([set(plan.ten)] if s >= 14 and b else [])
        cuts.append(sorted(map(len, separate)))
        if s == limit:
            break
        birth, options, kind = steps[s]
        actual = {x.pair for x in options if tuple(sorted(x.pair)) in offers}
        assert actual == ({x.pair for x in options} if kind == "free" else {birth.pair})
        if kind == "free":
            assert not physical.POLICY.joint(d, h, [x.pair for x in options])
        assert not any(set(birth.pair) & group for group in tens)
        h = physical.reverse_write(d, h, birth.pair, birth.output)
        local = (local - set(birth.pair)) | set(birth.output)
        fresh = physical.FIRST.DIAGRAM()
        h = d.copy_to(h, fresh)
        d = fresh
    if limit == 33:
        new_value = a ^ b
        r, ell, one, zero = plan.keep
        ready_groups = (r, ell, one[new_value:], zero[1-new_value:])
        next_names = set().union(*ready_groups)
        assert len(next_names) == 23
        exterior = h
        for i in sorted(next_names):
            exterior = d.hide(exterior, i)
        factored = d.all([exterior, d.parity(sorted(local | {boundary}), 1),
                          *(mixed(d, group) for group in ready_groups)])
        assert factored == h
        output = set(steps[-1][0].output)
        assert output <= core and output.isdisjoint(next_names)
        assert all(tuple(sorted((i, j))) in offers for i in output for j in next_names)
    return {"a": a, "b": b, "cuts": len(cuts), "smallest_local_continuing_part": smallest,
            "separate_part_sizes_by_stage": cuts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    cases = [(1, 0)] if args.pilot else product((0, 1), repeat=2)
    print(json.dumps([case(a, b, 16 if args.pilot else 33) for a, b in cases], indent=2))
