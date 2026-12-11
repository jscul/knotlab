"""Recover from complete bit tables, then compare with the written knots."""

import argparse
import json
import random
from collections import Counter
from functools import cache
from itertools import combinations

from replay import Witness, edge


@cache
def columns(n):
    width = 1 << (n - 3)
    planes = []
    for i in range(n):
        if i < 3:
            blob = bytes(([0xAA, 0xCC, 0xF0][i],)) * width
        else:
            half = 1 << (i - 3)
            blob = (bytes(half) + b"\xff" * half) * (width // (2 * half))
        planes.append(int.from_bytes(blob, "little"))
    return (1 << (1 << n)) - 1, tuple(planes)


def truth(names, raw):
    all_words, planes = columns(len(names))
    value = dict(zip(names, planes))
    allowed = all_words
    for knot in raw:
        a, b, c = (value[x] for x in knot)
        forbidden = (a & b & c) | ((all_words ^ a) & (all_words ^ b) & (all_words ^ c))
        allowed &= all_words ^ forbidden
    return allowed


def leaves_from_states(names, allowed):
    all_words, planes = columns(len(names))
    result = {}
    for i, x in enumerate(names):
        step = 1 << i
        through = ((allowed & (all_words ^ planes[i])) << step) | ((allowed & planes[i]) >> step)
        changed = allowed & through
        candidates = []
        for y, z in combinations(range(len(names)), 2):
            if i not in (y, z) and changed == allowed & (planes[y] ^ planes[z]):
                candidates.append((names[y], names[z]))
        if candidates:
            pair, = candidates
            result[x] = edge(*pair, x)
    return result


@cache
def nibble(i):
    def compress(value):
        packed = 0
        for j in range(4):
            lower = (j & ((1 << i) - 1)) | ((j >> i) << (i + 1))
            packed |= int(bool(value & ((1 << lower) | (1 << (lower + (1 << i)))))) << j
        return packed
    return tuple(compress(value) for value in range(256))


def forget(allowed, n, i):
    blob = allowed.to_bytes(1 << (n - 3), "little")
    if i < 3:
        table = nibble(i)
        projected = bytes(table[blob[j]] | (table[blob[j + 1]] << 4) for j in range(0, len(blob), 2))
    else:
        half = 1 << (i - 3)
        projected = bytearray()
        for j in range(0, len(blob), 2 * half):
            projected.extend(a | b for a, b in zip(blob[j:j + half], blob[j + half:j + 2 * half]))
    return int.from_bytes(projected, "little")


def check_stripping(initial, exhaustive):
    records = {}

    def visit(raw, names, allowed, chooser):
        if raw in records:
            assert records[raw] == allowed
            return
        records[raw] = allowed
        assert allowed == truth(names, raw)
        counts = Counter(name for knot in raw for name in knot)
        expected = {x: knot for knot in raw for x in knot if counts[x] == 1}
        found = leaves_from_states(names, allowed)
        assert found and found == expected
        if len(raw) == 1:
            return
        choices = tuple(found) if exhaustive else (chooser(found),)
        for x in choices:
            i = names.index(x)
            visit(raw - {found[x]}, names[:i] + names[i + 1:], forget(allowed, len(names), i), chooser)

    raw = frozenset(initial)
    names = tuple(sorted({x for knot in raw for x in knot}))
    allowed = truth(names, raw)
    visit(raw, names, allowed, max)
    if not exhaustive:
        first_chain = len(records)
        del records[raw]
        visit(raw, names, allowed, min)
        assert len(records) > first_chain
    return {"names": len(names), "knots": len(raw), "states": allowed.bit_count(),
            "pruned_presentations": len(records), "all_leaf_choices": exhaustive}


def controls():
    a, b, x = 0, 1, 9
    plan = Witness()
    plan.make((("A", 1, 5),), ("A", 2, 8))
    names = tuple(range(plan.next_name))
    assert x == plan.names[("A", 2, 8)]
    added = edge(a, b, x)
    raw = truth(names, plan.raw)
    assert added not in plan.raw and truth(names, plan.raw | {added}) == raw
    assert leaves_from_states(names, raw)[x] == plan.writes[("A", 2, 8)][1]

    rival = Witness()
    rival.make((("V", 1, 0),), ("V", 1, 1))
    other = truth(names, rival.raw)
    assert raw != other
    for i in (8, 2):
        raw = forget(raw, len(names), i)
        other = forget(other, len(names), i)
        names = names[:i] + names[i + 1:]
    assert raw == other
    return {"implied_extra_knot_same_states": list(added),
            "forgetting_helper_and_private_name_hides_distinct_advances": True}


def check(large):
    plan = Witness()
    h, v = ("H", 0, 0), ("V", 1, 0)
    stages = [check_stripping({edge(0, 1, 2), edge(0, 1, 3)}, True), check_stripping(plan.raw, True)]
    h_first = plan.claim((h,), ("H", 1, 0))
    v_first = plan.claim((v,), ("V", 1, 1))
    stages.append(check_stripping(plan.raw, True))
    plan.finish(h_first, ("H", 1, 0))
    plan.finish(v_first, ("V", 1, 1))
    stages.append(check_stripping(plan.raw, True))
    if large:
        guide_plan = Witness()
        guide_plan.advance_to(v, ("V", 1, 5))
        guide_plan.claim((("V", 1, 5), ("A", 1, 5)), ("B", 1, 5))
        guide_plan.claim((("V", 1, 5), ("G0", 1, 5)), ("P0", 1, 5))
        stages.append(check_stripping(guide_plan.raw, False))
        names = list(range(guide_plan.next_name))
        random.Random(61031).shuffle(names)
        renamed = {edge(*(names[x] for x in knot)) for knot in guide_plan.raw}
        stages.append(check_stripping(renamed, False))
    return {"patterns": stages, "rejected_generalizations": controls()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--small", action="store_true")
    print(json.dumps(check(not parser.parse_args().small), indent=2))
