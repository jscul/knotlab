"""Exact co-knotted-pair balls, measured from every physical centre."""

from collections import Counter, deque
from itertools import combinations
from statistics import median


def spread(values):
    values = tuple(values)
    if not values:
        return None
    return {"minimum": min(values), "median": median(values), "maximum": max(values)}


def bits(mask):
    while mask:
        first = mask & -mask
        yield first.bit_length()-1
        mask ^= first


def from_pairs(names, pairs):
    index = {name: j for j, name in enumerate(names)}
    adjacent = [0 for _ in names]
    for a, b in pairs:
        i, j = index[a], index[b]
        adjacent[i] |= 1 << j
        adjacent[j] |= 1 << i
    by_centre = []
    for i, name in enumerate(names):
        frontier = seen = 1 << i
        cumulative = [1]
        while frontier:
            incoming = 0
            for j in bits(frontier):
                incoming |= adjacent[j]
            frontier = incoming & ~seen
            if frontier:
                seen |= frontier
                cumulative.append(seen.bit_count())
        by_centre.append((name, seen, cumulative))
    return by_centre


def reference(names, pairs):
    """A separate labelled queue traversal returns exact finite steps to every reachable name."""
    neighbors = {name: [] for name in names}
    for a, b in pairs:
        neighbors[a].append(b)
        neighbors[b].append(a)
    for centre in names:
        steps = {centre: 0}
        needed = deque([centre])
        while needed:
            place = needed.popleft()
            next_step = steps[place] + 1
            for other in neighbors[place]:
                if other not in steps:
                    steps[other] = next_step
                    needed.append(other)
        yield centre, steps


def compare_to_queue(names, pairs, centres):
    for (centre, component, counts), (root, steps) in zip(centres, reference(names, pairs), strict=True):
        assert root == centre and set(steps) == {names[i] for i in bits(component)}
        shells = [0] * (1 + max(steps.values()))
        for radius in steps.values():
            shells[radius] += 1
        total = 0
        other = []
        for size in shells:
            total += size
            other.append(total)
        assert counts == other, (centre, counts, other)


def profile(names, pairs):
    computed = from_pairs(names, pairs)
    compare_to_queue(names, pairs, computed)
    component_masks = tuple(dict.fromkeys(mask for _, mask, _ in computed))
    component_index = {mask: k for k, mask in enumerate(component_masks)}
    largest = max(len(counts)-1 for _, _, counts in computed)
    connected = len(component_masks) == 1
    centres = []
    for centre, component, counts in computed:
        fill = len(counts)-1
        centres.append({"physical_name": centre, "component": component_index[component],
                        "component_first_fill": fill, "whole_first_fill": fill if connected else None,
                        "balls_by_radius": counts + [counts[-1]]*(largest-fill)})
    component_data = []
    for mask in component_masks:
        index = component_index[mask]
        members = tuple(names[i] for i in bits(mask))
        fills = spread(row["component_first_fill"] for row in centres if row["component"] == index)
        component_data.append({"component": index, "names": members, "size": len(members),
                               "fill_across_centres": fills, "diameter_in_steps": fills["maximum"]})
    assert sum(group["size"] for group in component_data) == len(names)
    firsts = spread(x["component_first_fill"] for x in centres)
    whole = firsts if connected else None
    return {"centres": centres, "components": component_data, "connected_whole": connected,
            "largest_finite_steps_apart": largest, "whole_diameter": largest if connected else None,
            "component_fill_across_centres": firsts, "whole_fill_across_centres": whole,
            "component_first_fill_histogram": dict(sorted(Counter(row["component_first_fill"] for row in centres).items())),
            "radii": [spread(x["balls_by_radius"][r] for x in centres) for r in range(largest+1)]}


def weave_check(state, profiles):
    """Match the archived periodic weave to modular moves and the infinite-word formula."""
    side = 9
    pts = tuple(range(side**2))
    variants = ((1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1))
    modular = set()
    for p in pts:
        a, b = p % side, p // side
        for da, db in variants:
            q = (a+da) % side + side*((b+db) % side)
            modular.add(tuple(sorted((p, q))))
    assert state.centres == pts and set(state.pairs) == modular and len(modular) == 243
    per_knot = Counter(n for row in state.knots for n in row)
    per_pair = Counter(pair for row in state.knots for pair in combinations(row, 2))
    assert set(per_knot.values()) == {6} and set(per_pair.values()) == {2}
    compared = 0
    for (p, distance), centre in zip(reference(state.centres, tuple(sorted(modular))), profiles["centres"], strict=True):
        assert p == centre["physical_name"]
        for q in pts:
            du, dv = q % side - p % side, q // side - p // side
            words = ((du + i*side, dv + j*side) for i in (-1, 0, 1) for j in (-1, 0, 1))
            expected = min(abs(a)+abs(b) if a*b >= 0 else max(abs(a), abs(b)) for a,b in words)
            assert distance[q] == expected
            compared += 1
    counts = {tuple(row["balls_by_radius"]) for row in profiles["centres"]}
    assert len(counts) == 1
    return {"length": side, "names": len(pts), "written_knots": len(state.knots), "co_knotted_pairs": len(modular),
            "knots_per_name": 6, "knots_per_co_knotted_pair": 2, "ordered_pairs_replayed": compared,
            "independent_finite_lattice_step_formula": True, "balls_from_every_centre": next(iter(counts)),
            "whole_fill_radius": profiles["whole_diameter"]}


def calibrated_controls():
    from time import perf_counter

    def adjacency(rows):
        n = tuple(sorted({v for row in rows for v in row}))
        p = tuple(sorted({pair for row in rows for pair in combinations(row, 2)}))
        return n, p

    start = perf_counter()
    disconnected = ((0,1,2),(2,3,4),(20,21,22))
    for _ in range(1000):
        result = profile(*adjacency(disconnected))
    tiny = perf_counter()-start
    assert not result["connected_whole"] and result["whole_diameter"] is None
    assert [c["size"] for c in result["components"]] == [5,3]
    assert result["centres"][0]["balls_by_radius"] == [1,3,5] and result["centres"][5]["balls_by_radius"] == [1,3,3]
    chain = tuple((i,i+1,i+2) for i in range(0,79,2))
    start = perf_counter()
    for _ in range(50):
        result = profile(*adjacency(chain))
    larger = perf_counter()-start
    assert result["whole_diameter"] == 40 and result["centres"][0]["balls_by_radius"] == list(range(1,82,2))
    return {"disconnected": {"repetitions": 1000, "names": 8, "seconds": tiny, "whole_fill_is_unbounded": True},
            "path_like": {"repetitions": 50, "names": 81, "seconds": larger, "whole_diameter": 40}}
