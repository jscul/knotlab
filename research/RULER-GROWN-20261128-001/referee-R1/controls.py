"""Replay the frozen random draw stream. Compare subsets of knots with parity supports."""
from collections import Counter
import json
from pathlib import Path
from random import Random

from bonds import LeastBond, Meetings

HERE = Path(__file__).resolve().parent


def reached(start, allowed, neighbours):
    pending = 1 << start
    seen = 0
    while pending:
        bit = pending & -pending
        seen |= bit
        pending ^= bit
        pending |= neighbours[bit.bit_length() - 1] & allowed & ~seen
    return seen


def pattern(rng):
    n = rng.randint(3, 6)
    count = rng.randint(n, 2 * n + 3)
    ends = []
    for _ in range(count):
        if rng.random() < 0.3:
            ends.append((rng.randrange(n), n))
        else:
            ends.append(tuple(rng.sample(range(n), 2)))
    return n, ends


def check(n, ends, rng):
    at = [0] * (n + 1)
    near = [0] * (n + 1)
    for d, (a, b) in enumerate(ends):
        at[a] |= 1 << d
        at[b] |= 1 << d
        near[a] |= 1 << b
        near[b] |= 1 << a
    all_knots = (1 << (n + 1)) - 1
    if reached(n, all_knots, near) != all_knots:
        return None
    # Keep the set giving each XOR so that a barred set can be checked.
    supports = {}
    joined_sets = {}
    for u in range(1, 1 << n):
        cut = 0
        for i in range(n):
            if u & (1 << i):
                cut ^= at[i]
        supports[cut] = u
        comp = all_knots ^ u
        first = (u & -u).bit_length() - 1
        if reached(first, u, near) == u and reached(n, comp, near) == comp:
            joined_sets[u] = sum(1 << d for d, (a, b) in enumerate(ends)
                                 if ((u >> a) ^ (u >> b)) & 1)
    minimal = {u: c for c, u in supports.items()
               if not any(c != other and c & other == other for other in supports)}
    assert minimal == joined_sets
    stats = Counter(patterns=1)
    supports = [{d for d, ends_of_d in enumerate(ends) if k in ends_of_d} for k in range(n)]
    graph = Meetings(supports)
    engine = LeastBond(graph)
    def query(groups, roots, barred=0):
        sizes = [v.bit_count() for u, v in minimal.items() if not u & barred
                 and all(v & group for group in groups)]
        optimum = min(sizes, default=None)
        rooted = [v.bit_count() for u, v in joined_sets.items()
                  if (u & roots) and not (u & barred) and all(v & g for g in groups)]
        assert optimum == min(rooted, default=None)
        if optimum is not None:
            assert min(size for size in rooted if size <= optimum) == optimum
        groups_as_sets = [{d for d in range(len(ends)) if g & (1 << d)} for g in groups]
        barred_set = {k for k in range(n) if barred & (1 << k)}
        solution, _ = engine.solve_needs(groups_as_sets, barred_set)
        actual = len(graph.cut(solution)) if solution is not None else None
        assert optimum == actual, (ends, groups, barred, actual, optimum)
        if solution is not None:
            assert graph.valid(solution, groups_as_sets, barred_set)
        stats["optimizer_queries_compared"] += 1
        return optimum

    a, b = rng.sample(range(len(ends)), 2)
    roots = sum(1 << i for i in ends[a] if i != n)
    size = query([1 << a, 1 << b], roots)
    stats["distinction_pair_queries"] += 1
    stats["distinction_queries_with_two_place_optimum"] += size == 2
    u, v = rng.sample(range(n), 2)
    stats["drawn_knot_pairs"] += 1
    for loose in (False, True):
        groups = [at[i] & (at[n] if loose else -1) for i in (u, v)]
        if not all(groups):
            continue
        bar = rng.choice([k for k in range(n) if k not in (u, v)])
        roots = 1 << u
        if not loose:
            roots |= near[u] & ((1 << n) - 1)
        size = query(groups, roots)
        query(groups, roots, 1 << bar)
        stats["knot_pair_readings"] += 1
        stats["loose_readings" if loose else "held_readings"] += 1
        stats["knot_readings_with_optimum_below_three"] += size is not None and size < 3
    engine.close()
    return stats


def main():
    rng = Random(20261128)
    tally = Counter()
    result = {}
    draws = 0
    while tally["patterns"] < 300:
        draws += 1
        tally.update(check(*pattern(rng), rng) or {})
        if draws == 300 or tally["patterns"] == 300:
            result[str(draws) + " draws"] = dict(tally)
    (HERE / "controls.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


if __name__ == "__main__":
    main()
