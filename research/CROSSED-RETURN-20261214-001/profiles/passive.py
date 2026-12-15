"""Check first-hit controls for a passive mark that moves on final use."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
import json
from math import comb

from study import Diagram, Numbering, Replay, Row, SEED, literal_play, names_mask, new_six, pair_weight


EVEN_ENTRY = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))
LARGER_STARTS = {
    "seed_double": (((1, 2),), 3),
    "ordinary_four_double": (((1, 2), (3, 9), (4, 10), (5, 6)), 12),
    "double_in_even_six": (EVEN_ENTRY + ((39, 40),), 41),
}


def starting(pairs):
    tape = Numbering()
    for pair in pairs:
        mark = tape.pay(*pair)
    cut, _ = Replay.start().play(tape.tape)
    return cut, tape, mark


def sizes(cut):
    return sorted(map(len, cut.state.parts))


def word_filter(diagram, names, parity, mixed):
    names = tuple(sorted(names))

    @cache
    def visit(i, ones):
        if i == len(names):
            matching = parity is None or ones % 2 == parity
            return int(matching and (not mixed or 0 < ones < len(names)))
        return diagram.node(names[i], visit(i + 1, ones), visit(i + 1, ones + 1))

    return visit(0, 0)


def literal(cut):
    diagram = Diagram()
    allowed, live = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), cut.tape)
    return diagram, allowed, live


def check_isolated_even(cut, marker):
    marker = frozenset(marker)
    assert cut.state.part_of(min(marker)).names == marker
    diagram, allowed, live = literal(cut)
    missing = diagram.negate(allowed)
    inside = diagram.exists(missing, live.difference(marker))
    outside = diagram.exists(missing, marker)
    assert inside == word_filter(diagram, marker, 0, True)
    assert missing == diagram.and_(inside, outside)


def hit_probabilities(cut, retained):
    """Measure the probabilities immediately before one unrestricted draw."""
    part = cut.state.part_of(retained[0])
    assert set(retained) <= part.names
    r, s = len(retained), len(part)
    unit = Fraction(2, sum(sizes(cut)) * (s - 1))
    singles = r * (s - r)
    hits = singles + comb(r, 2)
    return {
        "mark_size": r, "paying_part": s, "global_parts": sizes(cut),
        "single_pairs": singles, "mark_hit_pairs": hits,
        "single_next_global": singles * unit, "mark_hit_next_global": hits * unit,
        "single_given_a_mark_hit_at_this_cut": Fraction(singles, hits),
    }


def even_route():
    cut, tape, source = starting(EVEN_ENTRY)
    check_isolated_even(cut, source)
    payment_opening = len(tape.tape)
    u = tape.pay(*source[:2])
    v = tape.pay(*source[2:4])
    tape.pay(u[0], v[0])
    next_mark = tape.pay(*source[4:])
    current = cut
    log = []
    for step in tape.tape[payment_opening:]:
        weight = pair_weight(current.state, (step.x, step.y))
        current = current.pay(step)
        log.append({"pair": (step.x, step.y), "fresh": step.fresh,
                    "probability": weight, "global_parts": sizes(current)})
    assert current.state.part_of(source[4]) is None
    assert current.tape[-1].fresh == next_mark
    check_isolated_even(current, next_mark)
    return log


def synthetic_odd_route():
    """Check the bare odd six case conditional on its local missing relation."""
    source = tuple(range(1, 7))
    number = Numbering()
    number.next_name = 7
    for step in range(0, 6, 2):
        number.pay(*source[step:step + 2])
    diagram = Diagram()
    missing = word_filter(diagram, source, 1, True)
    final, live = literal_play(diagram, diagram.negate(missing), frozenset(source), number.tape)
    expected = word_filter(diagram, live, 0, False)
    for row in number.tape:
        expected = diagram.and_(expected, word_filter(diagram, row.fresh, None, True))
    assert diagram.negate(final) == expected
    assert all(diagram.meet(final, p) for p in combinations(sorted(live), 2))
    mark = number.tape[-1].fresh
    singles = len(mark) * (len(live) - len(mark))
    hits = singles + comb(len(mark), 2)
    return {
        "parts": [len(live)], "latest_issue": mark,
        "single_on_next_family_draw": Fraction(singles, comb(len(live), 2)),
        "single_given_a_mark_hit_at_this_cut": Fraction(singles, hits),
    }


def four_single_tape(tape, source, outside):
    start = len(tape.tape)
    for marked in source[:4]:
        recent = tape.pay(marked, outside)
        outside = recent[0]
    tape.pay(*source[4:])
    return tuple(tape.tape[start:])


def check_suffix(cut, rows):
    for row in rows:
        pair = row.x, row.y
        if any(cut.state.part_of(n) is None for n in pair):
            return "named_input_spent"
        if not cut.state.can_meet(*pair):
            return "named_input_pair_refused"
        cut = cut.pay(row)
    last = rows[-1].fresh
    assert cut.tape[-1].fresh == last
    found, = (p for p in cut.factors if set(p.names) == set(last))
    assert found.parity == 0
    assert len(found.blocks) == 1 and found.blocks[0].vars == (last,)
    return "even_reset"


def waiting_census(cut, suffix, retained, fresh):
    """Insert each legal pair avoiding the residual mark before the next single."""
    recent = frozenset(cut.tape[-1].fresh)
    assert suffix[0].y in recent
    counts = Counter()
    representatives = {}
    retained = frozenset(retained)
    previous = cut.state.part_of(min(retained)).names
    for part in cut.state.parts:
        for pair in combinations(sorted(part.names.difference(retained)), 2):
            row = Row(*pair, fresh, names_mask(fresh))
            after = cut.pay(row)
            new_part = after.state.part_of(min(retained)).names
            outcome = check_suffix(after, suffix)
            no_longer_meets = previous.difference(pair).difference(new_part)
            if set(pair).isdisjoint(recent):
                category = "protected_same_part" if part.names == previous else "protected_outside_part"
                assert all(after.state.can_meet(a, b) for a in retained for b in recent)
                assert outcome == "even_reset"
            else:
                category = "touches_latest_issue"
            group = category, outcome, bool(no_longer_meets)
            counts[group] += 1
            if group not in representatives:
                representatives[group] = {
                    "payment": pair, "weight": pair_weight(cut.state, pair),
                    "immediately_after": hit_probabilities(after, sorted(retained)),
                    "sizes_before": sizes(cut), "old_survivors_outside_marked_part": sorted(no_longer_meets),
                }
    expected = sum(comb(len(p.names.difference(retained)), 2) for p in cut.state.parts)
    assert sum(counts.values()) == expected
    return [{"class": key[0], "continuation": key[1], "old_survivors_split": key[2],
             "payments": counts[key], **representatives[key]} for key in sorted(counts)]


def larger_route(pairs, outside, pilot):
    current, tape, source = starting(pairs)
    full = four_single_tape(tape, source, outside)
    rows = []
    for i, step in enumerate(full):
        present = hit_probabilities(current, source[min(i, 4):])
        price = pair_weight(current.state, (step.x, step.y))
        waits = []
        if i in (1, 2, 3) and (not pilot or i == 1):
            waits = waiting_census(current, full[i:], source[i:], new_six(tape.next_name))
        current = current.pay(step)
        rows.append({"pay": (step.x, step.y), "fresh": step.fresh, "global_price": price,
                     "before": present, "waits": waits})
    assert all(current.state.part_of(n) is None for n in source)
    check_isolated_even(current, current.tape[-1].fresh)
    return {"start": pairs, "original_issue": source, "continuation": rows}


def missed_first_cross():
    """A wait releases an even mark before either prescribed input is spent."""
    pairs, outside = LARGER_STARTS["ordinary_four_double"]
    cut, numbering, marker = starting(pairs)
    probe = marker[0], outside
    wait = numbering.row(7, 11)
    replacement = cut.pay(wait)
    first_diagram, first, _ = literal(cut)
    diagram, after, retained = literal(replacement)
    assert set(probe) <= retained
    assert cut.state.can_meet(*probe) and not replacement.state.can_meet(*probe)
    assert first_diagram.meet(first, probe) and not diagram.meet(after, probe)
    check_isolated_even(replacement, marker)
    return {
        "start": pairs, "marked_issue": marker, "proposed_first_single": probe,
        "wait": (wait.x, wait.y), "wait_weight": pair_weight(cut.state, (wait.x, wait.y)),
        "before": hit_probabilities(cut, marker), "after": hit_probabilities(replacement, marker),
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    panels = list(LARGER_STARTS.items())
    selected = panels[:1] if args.pilot else panels
    result = {
        "bare_even_route": even_route(),
        "bare_odd_conditional_route": synthetic_odd_route(),
        "prehit_wait_counterexample": missed_first_cross(),
        "larger_routes": {k: larger_route(*start, args.pilot) for k, start in selected},
    }
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
