"""Typed shortening of a Boolean chain with alternating old partners.

Fix a complete assignment of the names present before the chain. Each
ordinary step then induces one of two binary relations, with both opposed
pairs in either relation. A two-step product contains both equal pairs:
use the two opposed transitions. Every reflexive binary relation on two
values is transitive, so the two-step product is idempotent. The product
of an ordinary stretch therefore depends on its start parity and whether
its length is zero, one, positive even, or odd and at least three.

Keep both ends of a changed step, including an introduction whose close
has yet to occur. Mark the chain names in a projected word. Replacing
each remaining gap by its shortest representative preserves its exact
relation on the marked bits, for every old assignment. Gap one also
stays distinct from every longer gap. A written triple on two chain
names and a fixed old partner can thus be recognized after shortening:
it needs a particular neighboring pair and the same ordinary or
exceptional step. Private writes must keep their named attachments.

With one exceptional edge and a distinct half-last edge, retaining three
word names uses at most eight marks, including the endpoints. Two of the
at most seven gaps are literal edges. The bound is 2 + 5*3 = 17.

There is a stronger simultaneous guarantee when at most two free chain
names are observed per obligation. In each ordinary stretch keep length
at most eight if even and nine if odd. Every subdivision between the
endpoints and k <= 2 observed names has a shortest representative of the
same parity and length at most 3*(k+1). Extra even length can go into any
gap whose type is two or three. If every gap is one, the length is fixed
and no shortening was possible. The transfer works in either direction,
so this preserves the *entire set* of observable types on that stretch.
The two stretches, one exception and half-last together need <= 20
steps.

For the registered fork, the fixed-old anchor pair (a,b) funds the
private writes (a,b,p), (a,p,q). The private choice p=1-a, q=1-third,
where third is the fixed closing partner, extends every real assignment
through either preparation or the neutral write (third,p,q). The true
write separately imposes the actual real closing law. Thus private-free
triples have the exact same projections as the appropriate physical or
literal-omission stage. Once those unpinned gates have been established,
anchor-dependent gate checks involve at least one private name and at
most two free chain names. At the instant of fork selection the ordinary
stretch before the fork has the same observable types after shortening.
The fixed original anchor list has the same order: chain writes put no
new pairs between original names, and the exclusions on originals are
fixed by the phase. Consequently all anchor verdicts, and the first
successful anchor, are preserved. The 20-step result here does not
identify two states on arbitrarily many unmentioned chain coordinates.
"""

from itertools import combinations, product


# Bit 2*a+b denotes the pair (a,b).
OPPOSED = 0b0110
IDENTITY = 0b1001
BIT_VALUES = (0, 1)


def compose(left, right):
    """Compose in the order written, from the left input to the right output."""
    return sum(
        1 << (2 * a + c)
        for a, c in product(BIT_VALUES, repeat=2)
        if any(left & (1 << (2 * a + b)) and right & (1 << (2 * b + c))
               for b in BIT_VALUES)
    )


def ordinary(edges, start, length):
    """Apply alternating ordinary relations for a stretch of a given parity."""
    relation = IDENTITY
    for index in range(start, start + length):
        relation = compose(relation, edges[index % 2])
    return relation


def shortest(length):
    if length < 2:
        return length
    return 2 + length % 2


def stretch_cap(length, observations):
    limit = 3 * (observations + 1)
    return min(length, limit - (limit - length) % 2)


def query_map(length, special_steps, observed):
    """Map chosen names and exceptional edges to a query-specific short stage.

    State indices run from zero to length. A special step i joins i-1
    and i. The map includes all endpoints and is order-preserving.
    """
    marks = sorted({0, length, *observed, *special_steps, *(i - 1 for i in special_steps)})
    new = 0
    result = {marks[0]: new}
    for left, right in zip(marks, marks[1:]):
        new += shortest(right - left)
        result[right] = new
    return result


def stage_map(length, special_steps, observations=2):
    """Map the fixed boundary names to a simultaneous bounded stage type."""
    endpoints = {0, length, *special_steps, *(i - 1 for i in special_steps)}
    fixed = sorted(endpoints)
    mapped = 0
    result = {fixed[0]: mapped}
    for left, right in zip(fixed, fixed[1:]):
        mapped += stretch_cap(right - left, observations)
        result[right] = mapped
    return result


def match_taps(length, target, taps):
    """Find the given interior tap type in another member of a stage type.

    For example it maps observations between an arbitrary long stretch
    and its saturated representative. Every hit keeps order, phase and
    which adjacent observation pairs are neighbors.
    """
    points = (0, *taps, length)
    steps = [shortest(b - a) for a, b in zip(points, points[1:])]
    remaining = target - sum(steps)
    if remaining:
        stretch = next((i for i, span in enumerate(steps) if span >= 2), None)
        if remaining < 0 or remaining % 2 or stretch is None:
            raise ValueError("The target length cannot realize this tap type")
        steps[stretch] += remaining
    mapped = []
    at = 0
    for span in steps[:-1]:
        at += span
        mapped.append(at)
    return tuple(mapped)


def gap_types(length, taps):
    points = (0, *taps, length)
    return tuple(shortest(b - a) for a, b in zip(points, points[1:]))


def paired_words(edges, special, length, observed):
    """Independent small-table evaluation on the marked chain coordinates."""
    marks = sorted({0, length, *observed})
    current = {((hold,), hold) for hold in BIT_VALUES}
    for step in range(1, length + 1):
        edge = special.get(step, edges[(step - 1) % 2])
        nxt = set()
        for seen, left in current:
            for right in BIT_VALUES:
                if edge & (1 << (2 * left + right)):
                    nxt.add(((*seen, right) if step in marks else seen, right))
        current = nxt
    return {seen for seen, _ in current}


def verify():
    """Check abstract two-state identities and a mutation, with no source data."""
    relations = tuple(OPPOSED | equal for equal in (0, 1, 8, 9))
    for edges in product(relations, repeat=2):
        for phase in BIT_VALUES:
            for length in range(13):
                if ordinary(edges, phase, length) != ordinary(edges, phase, shortest(length)):
                    raise AssertionError((edges, phase, length))
    # Shortening an odd long gap to one can change both adjacency and projection.
    unequal = (OPPOSED, OPPOSED | 1)
    if ordinary(unequal, 0, 1) == ordinary(unequal, 0, 3):
        raise AssertionError("The one-versus-three mutation should fail")

    tap_cases = 0
    for maximum in (2, 3):
        for length in range(1, 23):
            representative = stretch_cap(length, maximum)
            for source, target in ((length, representative), (representative, length)):
                for count in range(maximum + 1):
                    for taps in combinations(range(1, source), count):
                        moved = match_taps(source, target, taps)
                        if gap_types(source, taps) != gap_types(target, moved):
                            raise AssertionError((source, target, taps, moved))
                        tap_cases += 1

    length, exceptional = 31, (17, 31)
    taps = (4, 8, 25)
    short = query_map(length, exceptional, taps)
    complete = stage_map(length, exceptional)
    if short[length] > 17 or complete[length] > 20:
        raise AssertionError((short, complete))
    for edges in product(relations, repeat=2):
        special = {17: OPPOSED | 1, 31: OPPOSED | 8}
        kept_edges = {short[step]: relation for step, relation in special.items()}
        kept_taps = tuple(short[tap] for tap in taps)
        if paired_words(edges, special, length, taps) != paired_words(edges, kept_edges, short[length], kept_taps):
            raise AssertionError((edges, short))
    for a, b, third in product(BIT_VALUES, repeat=3):
        p, q = 1 - a, 1 - third
        if any(len(set(knot)) != 2 for knot in ((a, b, p), (a, p, q), (third, p, q))):
            raise AssertionError("The prescribed private lift must admit every real assignment")
    return {"gap_relations_checked": 16 * 2 * 13, "bidirectional_tap_cases": tap_cases,
            "abstract_projection_checks": 16, "private_lifts_checked": 8}


if __name__ == "__main__":
    print(verify())
