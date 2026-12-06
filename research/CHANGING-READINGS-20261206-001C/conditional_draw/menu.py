"""An outcome-blind necessary menu of raw spellings for the two-part reading."""

from collections import defaultdict
from itertools import combinations, product

from pysat.solvers import Minisat22


ORIGINALS = 27


def clauses(stage):
    return [tuple(sign * (n + 1) for n in law) for law in stage for sign in (1, -1)]


def ancestry(upper):
    """Mandatory earlier names if an isolated part replays a given grown name."""
    must = {}
    for law in upper:
        grown = tuple(n for n in law if n >= ORIGINALS)
        fresh = set(grown) - must.keys()
        if fresh:
            if len(fresh) != 1:
                raise ValueError("An older accepted birth introduced too many distinctions")
            h, = fresh
            must[h] = frozenset({h}).union(*(must[n] for n in grown if n != h))
    return must


def menu(lower, earlier):
    """List eligible raw payer/third spellings on the exact immutable prebirth roster.

    The SAT test uses only the old stage. It makes both unmeasured joining
    names and the remaining participant zero, and asks for a blocking old law
    on each side, with both of that law's other operands one. The complementary
    orientation is equivalent under global sign reversal.
    """
    upper = tuple(tuple(event["knot"]) for event in earlier)
    stage = tuple(map(tuple, lower)) + upper
    width = max(map(max, stage)) + 1
    past = set(stage)
    held = {pair for law in stage for pair in combinations(law, 2)}
    must = ancestry(upper)
    neighbors, rows = defaultdict(set), defaultdict(list)
    for a, b in held:
        neighbors[a].add(b)
        neighbors[b].add(a)
    for law in upper:
        G = tuple(n for n in law if n >= ORIGINALS)
        compulsory = frozenset().union(*(must[n] for n in G))
        for h in G:
            rows[h].append((tuple(v for v in law if v != h), compulsory))
    certified, checks = {}, 0

    def distinct_parts(x, y):
        return not x.intersection(y) and not any(neighbors[n].intersection(y) for n in x)

    with Minisat22(bootstrap_with=clauses(stage)) as board:
        tested = {}
        for a, b in combinations(sorted(must), 2):
            if not distinct_parts(must[a], must[b]):
                continue
            for c in sorted((neighbors[a] | neighbors[b]) - {a, b}):
                law = tuple(sorted((a, b, c)))
                if law in certified or law in past:
                    continue
                for (others_a, kind_a), (others_b, kind_b) in product(rows[a], rows[b]):
                    if c in others_a or c in others_b or not distinct_parts(kind_a, kind_b):
                        continue
                    plus = tuple(n + 1 for n in sorted(set(others_a + others_b)))
                    units = tuple(-(n + 1) for n in law) + plus
                    if units not in tested:
                        tested[units] = board.solve(assumptions=units)
                        checks += 1
                    if tested[units]:
                        certified[law] = a, b
                        break
    spellings = tuple((payer, next(n for n in law if n not in payer)) for law in sorted(certified)
                      for payer in combinations(law, 2) if payer in held)
    return {"spellings": spellings, "width": width, "held_pair_count": len(held),
            "knots_with_support": len(certified), "sat_checks": checks}
