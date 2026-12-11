"""Check unordered readings and a deliberately generous all-rival closure."""

import argparse
import json
from collections import Counter, defaultdict, deque
from itertools import combinations, permutations

from replay import SEEDS, Trace, designated, guide, meeting, selected, shifted


def orient(raw, core_size):
    knots = {tuple(sorted(knot)) for knot in raw}
    counts = Counter(pair for knot in knots for pair in combinations(knot, 2))
    pairs = [pair for pair, degree in counts.items() if degree > 1]
    if len(pairs) != 1 or counts[pairs[0]] != core_size:
        return None
    shared = pairs[0]
    initial = {knot for knot in knots if set(shared) <= set(knot)}
    core = {name for knot in initial for name in knot}
    sprouts = knots - initial
    introduced = []
    while sprouts:
        degree = Counter(name for knot in sprouts for name in knot if name not in core)
        leaves = [name for name, uses in degree.items() if uses == 1]
        if not leaves:
            return None
        # The newest name in the actual trace need not be the smallest leaf.
        child = min(leaves)
        knot, = (item for item in sprouts if child in item)
        introduced.append((tuple(name for name in knot if name != child), child))
        sprouts.remove(knot)
    return shared, core - set(shared), introduced[::-1]


def actions(p, q, known, origins, starter):
    result = []
    for c, u in ((p, q), (q, p)):
        primary, helper = known[c], known[u]
        if primary is None:
            continue
        if primary in SEEDS:
            expected = SEEDS[(SEEDS.index(primary) + 1) % 5] if starter is None else None
            accepted = helper == expected
        elif primary[0] == "H":
            accepted = helper is not None and guide(primary[1], helper, origins.get(helper, ("seed", ()))[0])
        else:
            mode, old = origins[primary]
            expected = old[0] if mode == "advance" else designated(primary[0], old)
            accepted = helper == expected
        if accepted and min(shifted(primary)[1:]) >= 0:
            result.append(("advance", (primary, helper), shifted(primary)))
    if known[p] is not None and known[q] is not None:
        target = meeting(known[p], known[q])
        if target is not None:
            result.append(("meet", (known[p], known[q]), target))
    return result


def interpret(a, leaves, starter, introductions):
    known = dict(zip(leaves, SEEDS))
    if starter is not None:
        known[starter] = None
    pending = {}
    origins = {}
    occupied = set(SEEDS)
    for pair, name in introductions:
        if a in pair:
            d, = (item for item in pair if item != a)
            if d not in pending:
                return None
            mode, old, target = pending.pop(d)
            origins[target] = (mode, old)
            known[name] = target
        else:
            if any(item not in known for item in pair):
                return None
            offers = actions(*pair, known, origins, starter)
            assert len(offers) <= 1, (pair, offers)
            if not offers or offers[0][-1] in occupied:
                return None
            pending[name] = offers[0]
            occupied.add(offers[0][-1])
    return known, origins, pending, occupied


def readings(raw, core_size):
    result = orient(raw, core_size)
    if result is None:
        return {}
    shared, leaves, steps = result
    accepted = {}
    for a in shared:
        for order in permutations(sorted(leaves)):
            starter = order[0] if core_size == 6 else None
            typed = interpret(a, order[-5:], starter, steps)
            if typed is not None:
                accepted[(a, *order)] = typed
    return accepted


def check_reading():
    records = []
    for cyclic in (True, False):
        trace = Trace(cyclic=cyclic).line(3)
        core_size = 5 if cyclic else 6
        key = (trace.a, *(() if cyclic else (trace.e,)), *(trace.names[seed] for seed in SEEDS))
        typed = readings(trace.raw, core_size)
        assert set(typed) == {key}
        known, origins, _, _ = typed[key]
        expected = {name: block for block, name in trace.names.items()}
        if not cyclic:
            expected[trace.e] = None
        assert known == expected
        for p, q in combinations(known, 2):
            assert len(actions(p, q, known, origins, trace.e)) <= 1
        reverse = lambda name: trace.next_name - name
        renamed = [tuple(reverse(name) for name in reversed(knot)) for knot in sorted(trace.raw, reverse=True)]
        assert set(readings(renamed, core_size)) == {tuple(map(reverse, key))}

        unfinished = Trace(cyclic=cyclic)
        first = (unfinished.names[SEEDS[0]], unfinished.names[SEEDS[1]] if cyclic else unfinished.e)
        second = (unfinished.names[SEEDS[1]], unfinished.names[SEEDS[2]] if cyclic else unfinished.e)
        d1, d2 = unfinished.next_name, unfinished.next_name + 1
        mixed = unfinished.raw | {(*first, d1), (*second, d2)}
        for stage in (mixed, mixed | {(d2, unfinished.a, d2 + 1)},
                      mixed | {(d2, unfinished.a, d2 + 1), (d1, unfinished.a, d2 + 2)}):
            assert key in readings(stage, core_size)
        assert not readings(mixed | {(d2, unfinished.a, d2 + 1), (d2, unfinished.a, d2 + 2)}, core_size)

        trace.walk(("V", 4, 0), ("V", 4, 32))
        trace.walk(("B", 2, 14), ("B", 4, 32))
        a = trace.meet(("V", 4, 32), ("B", 4, 32))
        assert a == ("A", 4, 32)
        continued = trace.advance(a)
        assert continued == ("A", 5, 35)
        assert not guide(5, continued, "advance")
        assert guide(5, ("R0", 5, 15), "advance")
        typed = readings(trace.raw, core_size)
        known, origins, _, _ = typed[key]
        assert not actions(trace.names[("H", 5, 0)], trace.names[continued], known, origins, trace.e)
        records.append({"core": core_size, "final_seed_typings": len(typed),
                        "interleaved_and_renamed": True, "continuing_gate_lookup_rejected": continued})
    return records


def close(seeds, rules, omitted=None):
    made = set(seeds)
    dependents = defaultdict(list)
    for inputs, out, mode in rules:
        if (inputs, out, mode) != omitted:
            for item in inputs:
                dependents[item].append((inputs, out))
    waiting = deque(made)
    while waiting:
        item = waiting.popleft()
        for inputs, out in dependents[item]:
            if out not in made and inputs <= made:
                made.add(out)
                waiting.append(out)
    return made


def legacy_superroster(limit):
    top = 9 * limit + 5
    made = set(SEEDS)
    while True:
        at = defaultdict(list)
        candidates = set()
        for block in made:
            at[block[1:]].append(block)
            other = shifted(block)
            if 0 <= other[1] <= limit and 0 <= other[2] <= top:
                candidates.add(other)
        for carriers in at.values():
            candidates.update(out for c, u in combinations(carriers, 2) if (out := meeting(c, u)) is not None)
        if candidates <= made:
            return made, at
        made.update(candidates)


def broadened(limit):
    made, at = legacy_superroster(limit)
    born_meets = defaultdict(set)
    predecessor = {}
    rules = set()
    for carriers in at.values():
        for c, u in combinations(carriers, 2):
            out = meeting(c, u)
            if out is not None:
                born_meets[out].add((c, u))
                rules.add((frozenset((c, u)), out, "meet"))
    for c in made:
        if (r := shifted(c)) in made:
            predecessor[r] = c
    by_i = defaultdict(list)
    for c in made:
        by_i[c[1]].append(c)
    for r, c in predecessor.items():
        helpers = set()
        if c in SEEDS:
            helpers.add(SEEDS[(SEEDS.index(c) + 1) % len(SEEDS)])
        elif c[0] == "H":
            helpers.update(u for u in by_i[c[1]] if guide(c[1], u, "meet" if born_meets.get(u) else "advance"))
        else:
            if c in predecessor:
                helpers.add(predecessor[c])
            helpers.update(designated(c[0], parents) for parents in born_meets.get(c, ()))
        for u in helpers:
            if c != u:
                rules.add((frozenset((c, u)), r, "advance"))
    return made, rules


def check_all_rivals(limit):
    legacy, rules = broadened(limit)
    assert close(SEEDS, rules) == legacy
    results = {}
    for i in (1, 2, 4):
        if 2 * i > limit:
            break
        e, j, x = selected(i)
        y = ("A" if x[0] == "B" else "B", i, j)
        omitted = (frozenset((("V", i, j), y)), x, "meet")
        q, r, h, v = ((f"Q{e}", i, j), (f"R{e}", 2 * i, 0), ("H", 2 * i, 0), ("V", 2 * i, 0))
        unsafe = {x, h, v}
        damaged = close(SEEDS, rules, omitted)
        assert not (damaged & (unsafe | {r}))
        rescued = close((*SEEDS, q), rules, omitted)
        assert not (rescued & unsafe) and r in rescued
        step = 5 + 2 * e
        assert all((r[0], i + k, j - step * k) in rescued for k in range(i + 1))
        assert close((*SEEDS, x), rules, omitted) == legacy
        results[i] = {"q_repair_r_after_cut": True, "h_and_v_remain_lost": True}
    return {"extent": limit, "made_before_cut": len(legacy), "allowed_producers": len(rules), "cuts": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--small", action="store_true")
    print(json.dumps({"unordered": check_reading(),
                      "all_rival_upper_bound": check_all_rivals(4 if parser.parse_args().small else 16)}, indent=2))
