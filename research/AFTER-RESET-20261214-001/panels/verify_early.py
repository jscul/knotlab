"""Recheck the first three retirement services without merging marked states."""

from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
from math import comb

from retirement import Diagram, Row, SEED, literal_play, names_mask, new_six, opening, physical_parts


def old_issue_options(tape, part):
    origins = (SEED, *(row.fresh for row in tape))
    groups = [sorted(part.intersection(origin)) for origin in origins]
    for a, b in combinations_with_replacement((g for g in groups if g), 2):
        if a is b:
            if len(a) >= 2:
                yield (a[0], a[1]), comb(len(a), 2)
        else:
            yield (a[0], b[0]), len(a) * len(b)


def bare_parity(tape, names):
    diagram = Diagram()
    allowed, live = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), tape)
    projection = diagram.exists(diagram.negate(allowed), live.difference(names))
    local = tuple(sorted(names))
    possibilities = set()
    for bits in range(1 << len(local)):
        mask = sum(1 << (n - 1) for i, n in enumerate(local) if bits >> i & 1)
        if diagram.allows(projection, mask):
            possibilities.add(bits.bit_count() % 2)
    parity, = possibilities
    return parity


def physical_counts(tape, marker, limit):
    totals = Counter()

    def visit(rows, roster, s, depth, mass):
        if depth == limit:
            totals["frontier"] += mass
            return
        first_name = max(n for row in rows for n in row.fresh) + 1
        fresh = new_six(first_name)
        denom = comb(len(s), 2)
        for paid, multiplicity in old_issue_options(rows, s):
            row = Row(*paid, fresh, names_mask(fresh))
            following = rows + (row,)
            parts = physical_parts(following)
            mass_after = mass * Fraction(multiplicity, denom)
            retained = roster.difference(paid)
            if not retained:
                newest, = (part for part in parts if fresh[0] in part)
                outcome = "even" if len(newest) == 6 and bare_parity(following, newest) == 0 else "other"
                totals[outcome] += mass_after
            else:
                current, = (part for part in parts if part & retained)
                if len(current) == 2:
                    outcome = "even" if bare_parity(following, current) == 1 else "other"
                    totals[outcome] += mass_after
                else:
                    visit(following, retained, current, depth + 1, mass_after)

    roster = frozenset(marker)
    current, = (p for p in physical_parts(tape) if roster <= p)
    visit(tape, roster, current, 0, Fraction(1))
    return totals


def main():
    _, a, b, marks = opening()
    expected = Counter(frontier=Fraction(220247, 220248), other=Fraction(1, 220248))
    for cut, issue in zip((a, b), marks, strict=True):
        counted = physical_counts(cut.tape, issue, 3)
        assert counted == expected, (issue, counted)
        print(f"{issue} gives non-even retirement {counted['other']} and unresolved {counted['frontier']}.")


if __name__ == "__main__":
    main()
