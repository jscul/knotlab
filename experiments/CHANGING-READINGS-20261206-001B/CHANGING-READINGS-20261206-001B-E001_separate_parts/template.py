"""All injective copies of the four-birth support recipe in an original roster."""

from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product

from reading import compare
from shortest import N, Part, Offer, Write, cuts_to_events
from grown_controls import held_pairs
from grown_inputs import require


ROLES = ("c", "p", "h", "j", "u", "v", "z", "k", "l", "m")


def occurrences(base):
    """Read only original knot incidence when counting support for the recipe."""
    around = defaultdict(list)
    for i, law in enumerate(base):
        for name in law:
            a, b = sorted(set(law) - {name})
            around[name].extend(((a, b, i), (b, a, i)))
    common_pairs = defaultdict(list)
    for i, law in enumerate(base):
        for c, p, x in permutations(law):
            common_pairs[(c, p)].append((x, i))
    for (c, p), support in sorted(common_pairs.items()):
        for ((h, left), (j, right)) in permutations(support, 2):
            initial = {c, p, h, j}
            sources = [tuple((w, x, i) for w, x, i in around[holder] if not ({w, x} & initial)) for holder in (h, j, c)]
            for (u, k, uk), (v, l, vl), (z, m, zm) in product(*sources):
                if len({u, k, v, l, z, m}) == 6:
                    yield (c, p, h, j, u, v, z, k, l, m), (left, right, uk, vl, zm)


def registered_cases(base):
    """Group equal real offers and explicit lower roles, retaining their support aliases."""
    distinct = defaultdict(list)
    for names, rows in occurrences(base):
        distinct[names[:7], rows[:2]].append({"private_support_names": names[7:], "support_rows": rows[2:]})
    for (names, designated), aliases in sorted(distinct.items()):
        c, p, h, j, u, v, z = names
        a, b = N, N + 1
        left = Part((Write(tuple(sorted((c, z))), a), Write(tuple(sorted((u, h))), a)), a)
        right = Part((Write(tuple(sorted((v, j))), b),), b)
        close = Write((c, a), b)
        yield {"values": dict(zip(ROLES[:7], names, strict=True)), "lower_indices": designated, "support_aliases": aliases,
               "axes": (c, p, u, v), "offer": Offer(left, right, close, (u, v), "injective_lower_support_recipe")}


def spellings(candidate):
    """Enumerate the three normalized interleavings of the actual parts."""
    offer = candidate["offer"]
    A, B = offer.first.writes, offer.second.writes
    for b_at in (2, 1, 0):
        indexed = list(enumerate(A, 0))
        indexed.insert(b_at, (2, B[0]))
        names = {N: N+1, N+1: N} if b_at == 0 else {}

        def relabel(w):
            return Write(tuple(sorted(names.get(x, x) for x in w.payer)), names.get(w.third, w.third))

        path = tuple(relabel(w) for _, w in indexed) + (relabel(offer.closing),)
        parts = (tuple(i for i, (role, _) in enumerate(indexed, 1) if role < 2), (b_at+1,))
        joined = tuple(names.get(x, x) for x in (offer.first.joined, offer.second.joined))
        yield path, parts, joined


def raw_probability(base, path):
    """Exact mass of these successive raw spellings under the ordinary law."""
    stage, width = base, N
    prob, checks = Fraction(1), []
    for event in path:
        pairs = held_pairs(stage)
        require(event.payer in pairs and event.third not in event.payer and event.third <= width and event.knot not in stage,
                "The offered spelling lies outside ordinary held-pair support")
        fresh = event.third == width
        # The ordinary raw old-name draw includes the two payer names. Those
        # repeat offers retain their probability in the native denominator.
        third_mass = Fraction(1, 10) if fresh else Fraction(9, 10 * width)
        chance = third_mass / len(pairs)
        checks.append({"payer": event.payer, "third": event.third, "knot": event.knot, "live_names": width,
                       "held_pairs": len(pairs), "fresh": fresh, "probability": [chance.numerator, chance.denominator]})
        prob *= chance
        stage += (event.knot,)
        width += fresh
    return prob, checks


def score_spelling(base, candidate, spelling):
    path, parts, joined = spelling
    result = compare(base, cuts_to_events(base, path), parts=parts, joined=joined, axes=candidate["axes"],
                     private_outputs=candidate["offer"].readings, required_cuts=candidate["lower_indices"])
    return {key: value for key, value in candidate.items() if key != "offer"} | {"outcome": result}


def score(base, candidate):
    return score_spelling(base, candidate, next(spellings(candidate)))
