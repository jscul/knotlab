"""Replace all 164 names in the original four-role present."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import json

from spend import check_next
from study import Numbering, Replay, SEED, issuers, pair_weight, physical_parts, scaling_plan


@dataclass(frozen=True)
class PhysicalCut:
    state: object
    tape: tuple

    def pay(self, row):
        state = self.state.copy()
        row.pay(state)
        rows = self.tape + (row,)
        assert {part.names for part in state.parts} == physical_parts(rows)
        return PhysicalCut(state, rows)


def original():
    prefix, finals, bodies, guards, start = scaling_plan(4)
    replay, _ = Replay.start().play(prefix + finals)
    return replay, bodies, guards, start


def live(cut):
    return frozenset().union(*(p.names for p in cut.state.parts))


def two_groups(numbering, a, b):
    assert len(a) == len(b)
    numbering.pay(a[0], a[1])
    numbering.pay(b[0], b[1])
    return [numbering.pay(x, y) for x, y in zip(a[2:], b[2:], strict=True)]


def paired_plan(start, bodies, guards, first_name):
    maker = Numbering()
    maker.next_name = first_name
    pending = []
    tracked = []
    siblings = []
    known = {n for body, guard in zip(bodies, guards, strict=True) for group in (*body, guard) for n in group}
    plain = defaultdict(list)
    origin = issuers(start)
    for name in sorted(live(start).difference(known)):
        plain[origin[name]].append(name)
    triples = tuple(plain.values())
    assert len(triples) == 4 and all(len(g) == 3 for g in triples)
    for i in range(0, len(triples), 2):
        two_groups(maker, triples[i], triples[i + 1])

    for body, guard in zip(bodies, guards, strict=True):
        fours = [g for g in body if len(g) == 4]
        fives = [g for g in body if len(g) == 5]
        full, = (g for g in body if len(g) == 6)
        following = []
        for i in range(0, len(fours), 2):
            following.extend(two_groups(maker, fours[i], fours[i + 1]))
        following.extend(two_groups(maker, *fives))
        maker.pay(*guard)
        children = []
        for i in (0, 2):
            children.append(maker.pay(*full[i:i+2]))
        final = maker.row(*full[4:])
        children.append(final.fresh)
        following.extend(children)
        pending.append(final)
        tracked.append(set().union(*map(set, following)))
        siblings.append(tuple(children[:2]))
    return tuple(maker.tape), tuple(pending), tracked, siblings, maker.next_name


def finish_prefix(cut, tape):
    weight = Fraction(1)
    for i, row in enumerate(tape):
        pair = row.x, row.y
        if not cut.state.can_meet(*pair):
            return cut, weight, {"first_refused_index": i + 1, "pair": pair,
                                 "parts": sorted(map(len, cut.state.parts))}
        weight *= pair_weight(cut.state, pair)
        cut = cut.pay(row)
    return cut, weight, None


def physical_scopes(tape, mapping=None):
    mapping = mapping or {}
    rows = [SEED, *((row.x, row.y, *row.fresh) for row in tape)]
    return Counter(tuple(sorted(mapping.get(n, n) for n in scope)) for scope in rows)


def sibling_exchange(tape, last, sibling):
    earlier, = (row for row in tape if row.fresh == sibling)
    exchanges = tuple(zip((last.x, last.y, *last.fresh),
                          (earlier.x, earlier.y, *earlier.fresh), strict=True))
    mapping = dict(exchanges) | {b: a for a, b in exchanges}
    assert physical_scopes(tape, mapping) == physical_scopes(tape)
    return exchanges


def check_slots(tape, marker):
    first = marker[0]
    physical = physical_scopes(tape)
    for other in marker[1:]:
        assert physical_scopes(tape, {first: other, other: first}) == physical


def paired_replacement(start, bodies, guards, first_name, pilot=False):
    old = live(start)
    tape, pending, following, siblings, next_name = paired_plan(start, bodies, guards, first_name)
    assert Counter(n for row in tape + pending for n in (row.x, row.y)) == Counter(old)
    cut, prefix_weight, refused = finish_prefix(PhysicalCut(start.state, start.tape), tape)
    assert refused is None
    result = []
    scopes = None
    for i, terminal in enumerate(pending[:1] if pilot else pending):
        order = tuple(row for row in pending if row is not terminal) + (terminal,)
        end, last_weight, refused = finish_prefix(cut, order)
        assert refused is None and end.tape[-1] == terminal
        new_names = {n for row in tape + pending for n in row.fresh}
        assert live(end) == new_names and not old.intersection(new_names)
        assert sorted(map(len, end.state.parts)) == [6] * 32 + [300]
        physical = physical_scopes(end.tape)
        if scopes is None:
            scopes = physical
        assert physical == scopes
        check_slots(end.tape, terminal.fresh)
        symmetry = {s[0]: sibling_exchange(end.tape, terminal, s) for s in siblings[i]}
        profile = check_next(end, terminal.fresh, following[i], next_name)
        assert set(profile["preserving_partners"]) == following[i].difference(terminal.fresh)
        assert profile["preserving_partners_per_slot"] == 42 + 12 * i
        result.append({
            "role": i + 1,
            "newest_pair": (terminal.x, terminal.y),
            "newest_issue": terminal.fresh,
            "sibling_transpositions_preserving_physical_scopes": symmetry,
            "prescribed_suffix_probability": prefix_weight * last_weight,
            "older_original_names_remaining": len(old.intersection(live(end))),
            **profile,
        })
    return {
        "suffix_payments_before_final_order": [(r.x, r.y, r.fresh) for r in tape],
        "disjoint_last_payments": [(r.x, r.y, r.fresh) for r in pending],
        "cut_profiles": result,
    }


def unstructured_doubles(start, bodies, first_name):
    """Double within old issues by increasing slots, then try pairing odd leftovers."""
    old = live(start)
    owner = issuers(start)
    groupings = defaultdict(list)
    full_issues = {body[-1] for body in bodies}
    for n in sorted(old):
        groupings[owner[n]].append(n)
    maker = Numbering()
    maker.next_name = first_name
    pending = {}
    odd = []
    for g in groupings.values():
        if len(g) % 2:
            odd.append(g[-1])
        for i in range(0, len(g) - 1, 2):
            if tuple(g) in full_issues and i == 4:
                pending[tuple(g)] = maker.row(*g[i:i+2])
            else:
                maker.pay(*g[i:i+2])
    for a, b in zip(odd[::2], odd[1::2], strict=True):
        maker.pay(a, b)
    all_rows = (*maker.tape, *pending.values())
    assert Counter(n for row in all_rows for n in (row.x, row.y)) == Counter(old)

    physical = PhysicalCut(start.state, start.tape)
    cut, price, refused = finish_prefix(physical, maker.tape)
    if refused:
        return {"refusal": refused, "older_original_names_remaining": len(old.intersection(live(cut))),
                "named_legal_prefix_probability": price}

    expected_scopes = physical_scopes(start.tape + all_rows)
    rows = []
    for body in bodies:
        marked = pending[body[-1]]
        order = tuple(r for r in pending.values() if r is not marked) + (marked,)
        end, suffix_price, refused = finish_prefix(cut, order)
        if refused:
            return {"refusal_after_common_turnover": refused}
        assert end.tape[-1] == marked and physical_scopes(end.tape) == expected_scopes
        assert live(end) == {n for row in all_rows for n in row.fresh}
        check_slots(end.tape, marked.fresh)
        # This control has no designated participating set in the new relation.
        profile = check_next(end, marked.fresh, set(marked.fresh), maker.next_name)
        rows.append({
            "marker": marked.fresh,
            "suffix_probability": price * suffix_price,
            **{key: profile[key] for key in (
                "whole_part_sizes", "older_partners_per_slot", "preserving_partners",
                "preserving_partners_per_slot", "service_probability",
                "service_and_preservation_probability",
            )},
        })
    return {
        "first_refusal": None,
        "suffix_payments_before_final_order": [(r.x, r.y, r.fresh) for r in maker.tape],
        "disjoint_last_payments": [(r.x, r.y, r.fresh) for r in pending.values()],
        "profiles": rows,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start, bodies, guards, fresh = original()
    result = {"pilot": args.pilot, "starting_names": len(live(start)),
              "paired": paired_replacement(start, bodies, guards, fresh, args.pilot)}
    if not args.pilot:
        result["unstructured"] = unstructured_doubles(start, bodies, fresh)
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as out:
            out.write(text)


if __name__ == "__main__":
    main()
