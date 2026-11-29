"""Finite checks of the parity, matching and all-depth interpretations."""
from collections import Counter, defaultdict, deque
from itertools import combinations, product
import json

from record_audit import HERE, describe


def shared_pairs(knots):
    owners = defaultdict(list)
    for i, t in enumerate(knots):
        for p in combinations(sorted(t), 2):
            owners[p].append(i)
    return owners


def odd_cycle(knots):
    adj = [set() for _ in knots]
    for pair, indices in shared_pairs(knots).items():
        for i, j in combinations(indices, 2):
            adj[i].add(j)
            adj[j].add(i)
    paths = {0: [0]}
    todo = deque([0])
    while todo:
        i = todo.popleft()
        for j in sorted(adj[i]):
            if j not in paths:
                paths[j] = paths[i] + [j]
                todo.append(j)
            elif (len(paths[i]) - len(paths[j])) % 2 == 0:
                a, b = paths[i], paths[j]
                m = next(k for k in range(min(len(a), len(b)) - 1, -1, -1) if a[k] == b[k])
                cycle = a[m:] + b[m + 1:][::-1]
                assert len(cycle) % 2 and all(q in adj[p] for p, q in zip(cycle, cycle[1:] + cycle[:1]))
                return cycle
    assert len(paths) == len(knots)
    return None


def parity_control():
    # Pair names differing only in their simultaneous sign. Begin with all
    # signed triples picking one name from each of three distinct pairs.
    def ID(names):
        names = tuple(sorted(names))
        return min(names, tuple(sorted(-x for x in names)))

    pattern = set()
    for a, b, c in product((1, -1), (2, -2), (3, -3)):
        ab, bc, ca = ID((a, b)), ID((b, c)), ID((c, a))
        pattern.update(tuple(sorted(t)) for t in (
            (ID([a]), ab, ca), (ID([b]), bc, ab), (ID([c]), ca, bc), (ab, bc, ca)))
    names = sorted({x for t in pattern for x in t})
    knots = sorted(tuple(sorted(names.index(x) for x in t)) for t in pattern)
    membership = describe(knots)
    assert set(map(len, shared_pairs(knots).values())) == {2}
    assert not membership["selvage"] and all(k % 2 == 0 for k in membership["closed"])
    cycle = odd_cycle(knots)
    assert cycle
    return {"knots": knots, "membership": membership, "odd cycle, zero-based knot indices": cycle}


def matching_check():
    knots = [(3, 4, 5), (4, 5, 8), (4, 8, 12), (5, 8, 10), (8, 10, 13),
             (8, 12, 18), (8, 13, 14), (8, 14, 18), (12, 18, 25), (13, 14, 15)]
    owners = shared_pairs(knots)
    names = sorted({x for t in knots for x in t})
    unmatched = Counter()
    for vals in product((0, 1), repeat=len(names)):
        state = dict(zip(names, vals))
        if any(len({state[x] for x in t}) == 1 for t in knots):
            continue
        matches = [p for p in owners if state[p[0]] == state[p[1]]]
        covered = [i for p in matches if len(owners[p]) == 2 for i in owners[p]]
        assert len(covered) == len(set(covered))
        alone = [i for p in matches if len(owners[p]) == 1 for i in owners[p]]
        assert sorted(covered + alone) == list(range(len(knots)))
        unmatched[len(alone)] += 1
    return {"allowed states": sum(unmatched.values()),
            "states by number of knots paired at the selvage only": dict(sorted(unmatched.items())),
            "membership": describe(knots), "odd cycle, zero-based knot indices": odd_cycle(knots)}


def common_distinction(count):
    return [(0, j, j + 1) for j in range(1, count)] + [(0, 1, count)]


def all_depth_control():
    knots = common_distinction(80)
    diameters = Counter()
    previous_pairs = {}
    for length in range(1, 81):
        prefix = knots[:length]
        if length > 1:
            assert any(len(previous_pairs.get(pair, [])) == 1 for pair in combinations(sorted(prefix[-1]), 2))
        previous_pairs = shared_pairs(prefix)
        result = describe(prefix)
        diameters[result["maximum steps apart"]] += 1
    assert result["closed"] == {80: 1} and max(diameters) == 2
    # Direct projection check of a smaller complete cycle and all its prefixes.
    small = common_distinction(8)
    count_triples = 0
    for i in range(1, len(small) + 1):
        prefix = small[:i]
        n = max(x for t in prefix for x in t) + 1
        allowed = [s for s in product((0, 1), repeat=n)
                   if all(0 < sum(s[x] for x in t) < 3 for t in prefix)]
        for p in combinations(range(n), 2):
            assert len({tuple(s[x] for x in p) for s in allowed}) == 4
        for t in combinations(range(n), 3):
            size = len({tuple(s[x] for x in t) for s in allowed})
            assert size == (6 if t in prefix else 8)
            count_triples += 1
    return {"long control, final membership": result, "prefixes by maximum steps apart": diameters,
            "truth-table control, prefixes": len(small), "triple projections across prefixes": count_triples}


def two_knot_control():
    knots = [(0, 1, 2), (0, 1, 3)]
    states = [s for s in product((0, 1), repeat=4)
              if all(len({s[x] for x in t}) == 2 for t in knots)]
    def choices(t):
        return len({tuple(s[x] for x in t) for s in states})
    bonds = [t for size in (1, 2, 3, 4) for t in combinations(range(4), size)
             if 0 < choices(t) < 2**size and all(choices(q) == 2**(size - 1) for q in combinations(t, size - 1))]
    assert bonds == knots
    return {"knots and all bonds": bonds, "allowed states": len(states),
            "unbonded pair two steps apart": [2, 3]}


if __name__ == "__main__":
    result = {"even closed counts and an odd return through shared pairs": parity_control(),
              "ten-knot patch, matching within the patch": matching_check(),
              "one permitted growth at the 80-knot cap": all_depth_control(),
              "a faithful start with an unbonded pair": two_knot_control()}
    (HERE / "scope_checks.json").write_text(json.dumps(result, indent=2) + "\n")
