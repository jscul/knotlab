"""Replay the physical guard through the literal eight-name predicates."""

import argparse
from collections import deque
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "UNAIDED-CONTROL-20261214-001/referee-R1"))
from replay_literal import LiteralDiagram, SEED, truth_table_validation


SPEC = spec_from_file_location(
    "record_physical_sections",
    RESEARCH / "OFFERED-RETURNS-20261214-001/positive/sections.py",
)
RECORD = module_from_spec(SPEC)
SPEC.loader.exec_module(RECORD)


def doubles(pay, names, label):
    return tuple(pay(f"{label} {slot}", names[2 * slot : 2 * slot + 2]) for slot in range(3))


def expand(pay, names, label):
    b, second, third = doubles(pay, names, label)
    i = pay(f"{label} I", b[:2])
    j = pay(f"{label} J", b[2:4])
    n = pay(f"{label} N", (i[0], j[0]))
    pay(f"{label} enforce", (b[4], n[1]))
    return second, third


def build(size, oldest):
    rows, pay, redeemed = RECORD.opening()
    assert len(rows) == 36 and rows[34].role == "f"
    terminals = deque(zip(doubles(pay, redeemed, "opening"), range(3), strict=True))
    for step in range(size - 3):
        parent, origin = terminals.popleft() if oldest else terminals.pop()
        terminals.extend((names, origin) for names in expand(pay, parent, f"expand {step + 1}"))
    assert len(rows) == 39 + 7 * (size - 3)
    sections, origins = map(tuple, zip(*terminals, strict=True))
    cross = pay("target X", (sections[0][0], sections[1][0]))
    return rows, redeemed, sections, origins, cross


def replay(rows, snapshots, omitted=None):
    diagram = LiteralDiagram()
    allowed = diagram.primitive(SEED)
    live = set(SEED)
    checked, peak, cuts = 0, 0, {}
    for birth, row in enumerate(rows, 1):
        pair, output = row.pair, row.output
        if birth != omitted:
            assert set(pair) <= live and not live.intersection(output), (birth, pair, omitted)
            assert diagram.meet(allowed, pair), (birth, pair, omitted)
            whole = diagram.and_(allowed, diagram.primitive(pair + output))
            allowed = diagram.exists(whole, set(pair))
            assert allowed not in (0, 1)
            live.difference_update(pair)
            live.update(output)
            checked += 1
        peak = max(peak, len(diagram.nodes))
        if birth % 4 == 0 or birth in snapshots:
            diagram, allowed = diagram.compact(allowed)
        else:
            diagram.conjunctions.clear()
        if birth in snapshots:
            cuts[birth] = diagram, allowed, frozenset(live)
    assert checked == len(rows) - (omitted is not None)
    return cuts, {"payments_checked": checked, "peak_replay_nodes": peak}


def join(diagram, predicates):
    root = 1
    for predicate in predicates:
        root = diagram.and_(root, predicate)
    return root


def either(diagram, left, right):
    return diagram.negate(diagram.and_(diagram.negate(left), diagram.negate(right)))


def weight(diagram, names, allowed_weights):
    names = sorted(names)

    @cache
    def count(slot, ones):
        if slot == len(names):
            return int(ones in allowed_weights)
        return diagram.node(names[slot], count(slot + 1, ones), count(slot + 1, ones + 1))

    return count(0, 0)


def parity(diagram, names, bit):
    return weight(diagram, names, range(bit, len(names) + 1, 2))


def mixed(diagram, names, bit=None):
    weights = range(1, len(names)) if bit is None else range(2 - bit, len(names), 2)
    return weight(diagram, names, weights)


def count_words(diagram, root, names):
    positions = {name: pos for pos, name in enumerate(sorted(names))}

    @cache
    def count(node, slot):
        if node <= 1:
            return node * (1 << (len(positions) - slot))
        name, low, high = diagram.nodes[node]
        pos = positions[name]
        return (count(low, pos + 1) + count(high, pos + 1)) << (pos - slot)

    return count(root, 0)


def projected(diagram, missing, drop):
    return diagram.exists(missing, drop) if drop else missing


def extract(cut, names):
    diagram, allowed, live = cut
    assert names <= live
    missing = diagram.negate(allowed)
    return diagram, missing, projected(diagram, missing, live - names)


def section_predicates(diagram, sections):
    return tuple(tuple(mixed(diagram, group, bit) for bit in (0, 1)) for group in sections)


def select_odd(diagram, by_parity, odd_groups):
    return join(diagram, (group[index in odd_groups] for index, group in enumerate(by_parity)))


def one_odd(diagram, by_parity):
    even_so_far, one_so_far = 1, 0
    for even, odd in by_parity:
        one_so_far = either(diagram, diagram.and_(one_so_far, even), diagram.and_(even_so_far, odd))
        even_so_far = diagram.and_(even_so_far, even)
    return one_so_far


def check_guard(actual, sections):
    names = frozenset().union(*sections)
    assert len(names) == 6 * len(sections)
    diagram, missing, guard = extract(actual, names)
    exterior = projected(diagram, missing, names)
    expected = one_odd(diagram, section_predicates(diagram, sections))
    assert guard == expected and diagram.and_(guard, exterior) == missing
    count = count_words(diagram, guard, names)
    assert count == 32 * len(sections) * 30 ** (len(sections) - 1)
    menu = tuple(combinations(sorted(names), 2))
    assert all(diagram.meet(actual[1], pair) for pair in menu)
    return {"names": len(names), "missing_words": count, "internal_meetings_checked": len(menu),
            "exterior_factors_exactly": True}


def check_opening(cuts, entering):
    names = frozenset(entering)
    original, pair = cuts[35], (151, 152)
    assert frozenset(pair) <= original[2]
    diagram, missing, opposite = extract(original, frozenset(pair))
    assert opposite == parity(diagram, pair, 1)
    assert missing == diagram.and_(opposite, projected(diagram, missing, frozenset(pair)))
    diagram, missing, six = extract(cuts[36], names)
    assert six == mixed(diagram, entering, 0)
    assert missing == diagram.and_(six, projected(diagram, missing, names))


def check_opening_omitted(cut, entering):
    diagram, _, six = extract(cut, frozenset(entering))
    parities = tuple(bit for bit in (0, 1) if diagram.and_(six, parity(diagram, entering, bit)))
    expected = 0
    for bit in parities:
        expected = either(diagram, expected, mixed(diagram, entering, bit))
    assert six == expected and 1 in parities
    return parities


def check_omitted_guard(omitted, sections, origins, entrances):
    diagram, _, guard = extract(omitted, frozenset().union(*sections))
    by_parity = section_predicates(diagram, sections)
    expected = select_odd(diagram, by_parity, ())
    pairs = [(a, b) for a, b in combinations(range(len(sections)), 2) if origins[a] != origins[b]]
    for pair in pairs:
        expected = either(diagram, expected, select_odd(diagram, by_parity, pair))
    if 0 in entrances:
        expected = either(diagram, expected, one_odd(diagram, by_parity))
    assert guard == expected
    return {"odd_entrance_all_even": True, "odd_entrance_two_odd_different_origins": len(pairs),
            "even_entrance_one_odd": 0 in entrances}


def check_cross(before, after, sections, fresh):
    diagram, allowed, live = after
    paid = frozenset((sections[0][0], sections[1][0]))
    names = (frozenset().union(*sections) - paid) | frozenset(fresh)
    _, missing, family = extract(after, names)
    five_a, five_b = sections[0][1:], sections[1][1:]
    central = five_a + five_b + fresh
    expected = join(diagram, (mixed(diagram, five_a), mixed(diagram, five_b), mixed(diagram, fresh),
                              parity(diagram, central, 0), *(mixed(diagram, group, 0) for group in sections[2:])))
    assert family == expected and missing == diagram.and_(family, projected(diagram, missing, names))
    center = projected(diagram, family, names - set(central))
    center_count = count_words(diagram, center, central)
    assert center_count == 27900
    assert not paid.intersection(live) and before[2] - paid < live
    assert all(diagram.meet(allowed, pair) for pair in combinations(central, 2))
    assert all(not diagram.meet(allowed, (group[0], central[0])) for group in sections[2:])
    return {"part_sizes": [6] * (len(sections) - 2) + [16], "sixteen_missing_words": center_count}


def restored_watch(actual, omitted, sections):
    left, right = sections[0][1:], sections[1][1:]
    names = sorted(frozenset().union(left, right, *sections[2:]))
    for pair in combinations(names, 2):
        outcomes = [list(cut[0].meet(cut[1], pair) for cut in branch) for branch in (actual, omitted)]
        if outcomes == [[True, False], [True, True]]:
            return {"pair": pair, "actual": outcomes[0], "birth_35_omitted": outcomes[1]}
    raise AssertionError("the retained target restored no named meeting")


def physical_control(rows, target, watch):
    for omit, expected in (((), ["written", "refused"]), (("f",), ["written", "written"])):
        tape = RECORD.CHECK.raw_tape(rows, omit)
        assert tape[1] is None
        assert RECORD.CHECK.raw_comparison(tape, target, watch)["watch_before_after"] == expected


def audit(size, oldest, record_control):
    started = perf_counter()
    rows, entering, sections, origins, fresh = build(size, oldest)
    source = len(rows)
    snapshots = (35, 36, source - 1, source)
    actual, actual_replay = replay(rows, snapshots)
    omitted, omitted_replay = replay(rows, snapshots, omitted=35)
    check_opening(actual, entering)
    entrances = check_opening_omitted(omitted[36], entering)
    guard = check_guard(actual[source - 1], sections)
    alternate = check_omitted_guard(omitted[source - 1], sections, origins, entrances)
    cross = check_cross(actual[source - 1], actual[source], sections, fresh)
    watch = restored_watch((actual[source - 1], actual[source]),
                           (omitted[source - 1], omitted[source]), sections)
    if record_control:
        physical_control(rows, source, watch["pair"])
    return {"n": size, "order": "oldest first" if oldest else "newest first", "base_births": source - 1,
            "birth_35_pair": rows[34].pair, "birth_36_redemption": rows[35].pair, "redeemed_six": entering,
            "entrance_parities_omitting_35": entrances, "terminal_first_names": [group[0] for group in sections],
            "terminal_origins": origins, "guard": guard, "read_omitting_35": alternate,
            "X_birth": source, "X_pair": rows[-1].pair, "X_receipt": fresh, "after_X": cross,
            "restored_watch": watch, "replay": actual_replay, "replay_omitting_35": omitted_replay,
            "record_raw_replay": record_control,
            "tape_sha256": sha256(json.dumps([(row.pair, row.output) for row in rows]).encode()).hexdigest(),
            "seconds": round(perf_counter() - started, 3)}


def compare_ten_payments():
    oldest, _, sections, _, _ = build(4, oldest=True)
    rows, pay, entering = RECORD.opening()
    outputs = RECORD.prepare(pay, entering, "record", True)
    assert [(row.pair, row.output) for row in rows] == [(row.pair, row.output) for row in oldest[:-1]]
    assert set(outputs) == set(sections)
    actual, _ = replay(rows, (len(rows),))
    check_guard(actual[len(rows)], outputs)

    # Applying the complete opener to an existing terminal is a different payment sequence.
    selected = outputs[0]
    expanded = RECORD.prepare(pay, selected, "whole opener again", True)
    all_sections = (*expanded, *outputs[1:])
    actual, _ = replay(rows, (len(rows),))
    diagram, _, guard = extract(actual[len(rows)], frozenset().union(*all_sections))
    by_parity = section_predicates(diagram, all_sections)
    patterns = []
    for bits in product((0, 1), repeat=len(all_sections)):
        odd = tuple(index for index, bit in enumerate(bits) if bit)
        if diagram.and_(guard, select_odd(diagram, by_parity, odd)):
            patterns.append("".join(map(str, bits)))
    assert all(bits.count("1") in (0, 2) for bits in patterns)
    assert diagram.and_(guard, one_odd(diagram, by_parity)) == 0
    return {"record_opening_same_named_rows_as_oldest_first_at_four": True,
            "record_opening_same_guard_at_four": True,
            "record_ten_payments_repeated_on_a_terminal": {"groups": len(all_sections), "births": len(rows),
                                                             "odd_patterns": patterns, "has_one_odd": False}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=[4, 8, 16])
    parser.add_argument("--oldest-only", action="store_true")
    parser.add_argument("--record-check", action="store_true")
    args = parser.parse_args()
    sys.setrecursionlimit(15_000)
    started = perf_counter()
    result = {"truth_table_control": truth_table_validation(),
              "cases": [audit(size, oldest, args.record_check and size == 4)
                        for size in args.sizes for oldest in ([True] if args.oldest_only else [True, False])],
              "ten_payment_control": compare_ten_payments()}
    result["seconds"] = round(perf_counter() - started, 3)
    result["peak_rss_kib"] = getrusage(RUSAGE_SELF).ru_maxrss
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
