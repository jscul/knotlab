"""Rebuild the ordinary parity histories and independently read their paths."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import cache
from gzip import open as gzip_open
from heapq import heappop, heappush
from itertools import combinations, permutations, product
import json
from math import comb, factorial
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "FORBID-EDITS-20261126-001"))
import forbid


@cache
def _stage(m, t):
    if t == 0:
        shared = tuple((u, v, 1) for u, v in combinations(range(m), 2))
        return forbid.supports_of((m, shared, (2,) * m))
    previous = _stage(m, t - 1)
    grown, status, _ = forbid.grown(previous, "parity", "ordinary")
    assert status == "funded", (m, t, status)
    assert previous == grown[:len(previous)]
    return grown


def build(m, t) -> list[frozenset[int]]:
    """Return supports in the archive's numbering, using the ordinary growth engine."""
    return list(map(frozenset, _stage(m, t)))


def members(m, t) -> list[int]:
    """Return the knot indices of the members born in round t."""
    previous = len(_stage(m, t - 1)) if t else 0
    return list(range(previous, len(_stage(m, t))))


def _holdings(supports):
    holders = defaultdict(list)
    for knot, support in enumerate(supports):
        for distinction in support:
            holders[distinction].append(knot)
    assert set(holders) == set(range(len(holders)))
    assert all(1 <= len(row) <= 2 for row in holders.values())
    return {distinction: tuple(row) for distinction, row in holders.items()}


def _units(m, i, count):
    return tuple(count if j == i else 0 for j in range(m))


def _expected_births(m, t):
    """Keys are exact parent sets derived from the roster proof."""
    if t == 1:
        return {
            frozenset(("R", i) for i in range(m)): ("P", (0,) * m),
            **{frozenset({("R", i)}): ("E", i, 1) for i in range(m)},
        }
    births = {frozenset({("E", i, t - 1)}): ("E", i, t) for i in range(m)}
    for coords in product(range(t), repeat=m):
        if sum(coords) != t - 1:
            continue
        terms = [i for i, value in enumerate(coords) if value]
        parents = {
            ("P", tuple(value - (j == i) for j, value in enumerate(coords)))
            for i in terms
        }
        if len(terms) == 1:
            parents.add(("E", terms[0], t - 1))
        key = frozenset(parents)
        assert key not in births
        births[key] = ("P", coords)
    return births


def _places(m, label):
    if label[0] == "R":
        return m + 1
    if label[0] == "E":
        return 3
    positive = sum(value > 0 for value in label[1])
    if positive == 0:
        return 2 * m
    return m + max(2, positive)


@dataclass(frozen=True)
class History:
    labels: tuple
    holders: dict
    meetings: tuple
    loose: tuple


@cache
def _history(m, t):
    supports = build(m, t)
    holders = _holdings(supports)
    meetings = [set() for _ in supports]
    loose = [0 for _ in supports]
    for holding in holders.values():
        if len(holding) == 1:
            loose[holding[0]] += 1
        else:
            a, b = holding
            assert b not in meetings[a], (m, t, a, b)
            meetings[a].add(b)
            meetings[b].add(a)

    if t == 0:
        expected = [frozenset(range(m)) - {i} for i in range(m)]
        assert meetings == expected and loose == [2] * m
        return History(tuple(("R", i) for i in range(m)), holders, tuple(map(frozenset, meetings)), tuple(loose))

    old = _history(m, t - 1)
    labels = list(old.labels)
    births = _expected_births(m, t)
    new_indices = members(m, t)
    for k in new_indices:
        assert all(p < len(old.labels) for p in meetings[k]), (m, t, k, meetings[k])
        parent_set = frozenset(old.labels[p] for p in meetings[k])
        assert parent_set in births, (m, t, k, parent_set)
        labels.append(births.pop(parent_set))
    assert not births and len(set(labels)) == len(supports)

    for k in range(len(old.labels)):
        assert meetings[k].intersection(range(len(old.labels))) == old.meetings[k]
        assert loose[k] == 0
        used = {d for d in supports[k] if holders[d][-1] >= len(old.labels)}
        assert used == {d for d in supports[k] if old.holders[d] == (k,)}
    for k in new_indices:
        assert loose[k] == (2 if labels[k][0] == "E" else m)
    assert all(len(support) == _places(m, label) for label, support in zip(labels, supports))
    assert len(new_indices) == comb(t + m - 2, m - 1) + m
    assert len(supports) == comb(t + m - 1, m) + m * (t + 1)
    return History(tuple(labels), holders, tuple(map(frozenset, meetings)), tuple(loose))


def labels(m, t):
    """Return the labels determined by the archive numbering's parent meetings."""
    return _history(m, t).labels


def names(m, t):
    """Return a knot-index-to-label mapping for the history through round t."""
    return dict(enumerate(labels(m, t)))


@cache
def start_set(m, t):
    """Return the indices of the starting knots and the first sum."""
    return frozenset(k for k, name in names(m, t).items() if name[0] == "R" or name == ("P", (0,) * m))


def _permute_label(label, perm):
    if label[0] == "P":
        return ("P", tuple(label[1][i] for i in perm))
    return (label[0], perm.index(label[1]), *label[2:])


@cache
def start_permutations(m, t):
    """Return history permutations as tuples mapping original to image index."""
    label_at = labels(m, t)
    number_of = {label: k for k, label in enumerate(label_at)}
    return tuple(tuple(number_of[_permute_label(label, perm)] for label in label_at)
                 for perm in permutations(range(m)))


def pair_orbit(m, t, u, v):
    """Return every unordered image of (u, v) under the start permutations."""
    return tuple(sorted({tuple(sorted((perm[u], perm[v]))) for perm in start_permutations(m, t)}))


def _distances(graph, origin, blocked=frozenset()):
    distances = {origin: 0}
    queue = deque([origin])
    while queue:
        knot = queue.popleft()
        for neighbour in graph[knot] - blocked - distances.keys():
            distances[neighbour] = distances[knot] + 1
            queue.append(neighbour)
    return distances


def _least_routes(graph, weights, u, v, blocked=frozenset(), discounts=frozenset()):
    """Shortest u–v routes, charging only their intermediate knots."""
    remaining = [(0, u)]
    distances = {u: 0}
    preceding = defaultdict(set)
    while remaining:
        cost, knot = heappop(remaining)
        if cost != distances[knot]:
            continue
        if knot == v:
            continue
        if v in distances and cost > distances[v]:
            break
        for neighbour in graph[knot] - blocked - {u}:
            if neighbour == v:
                next_cost = cost
            else:
                step = weights[neighbour] - ((knot, neighbour) in discounts)
                assert step > 0
                next_cost = cost + step
            best = distances.get(neighbour)
            if best is None or next_cost < best:
                distances[neighbour] = next_cost
                preceding[neighbour] = {knot}
                heappush(remaining, (next_cost, neighbour))
            elif next_cost == best:
                preceding[neighbour].add(knot)

    if v not in distances:
        return None, ()

    @cache
    def prefixes(knot):
        if knot == u:
            return ((u,),)
        return tuple(path + (knot,) for parent in sorted(preceding[knot]) for path in prefixes(parent))

    return distances[v], tuple(sorted(path[1:-1] for path in prefixes(v)))


def _reverse_route_count(graph, weights, u, v, blocked):
    """Cross-check the optimum and number of routes by bounded reverse relaxation."""
    allowed = set(range(len(graph))) - blocked
    costs = {v: 0}
    for _ in range(len(allowed)):
        previous = costs.copy()
        for k in allowed - {v}:
            choices = (previous[w] for w in (graph[k] & previous.keys()) - {u})
            first = min(choices, default=None)
            if first is not None:
                candidate = first + (0 if k == u else weights[k])
                costs[k] = min(candidate, costs.get(k, candidate))
        if costs == previous:
            break

    @cache
    def count(k):
        if k == v:
            return 1
        charge = 0 if k == u else weights[k]
        return sum(count(w) for w in (graph[k] & costs.keys()) - {u}
                   if costs[k] == charge + costs[w])

    return (costs[u], count(u)) if u in costs else (None, 0)


@cache
def _path_read(m, t, u, v, barred):
    h = _history(m, t)
    blocked = start_set(m, t) if barred else frozenset()
    assert u not in blocked and v not in blocked and v not in h.meetings[u]
    costs = tuple(len(row) - 2 for row in _stage(m, t))
    score, paths = _least_routes(h.meetings, costs, u, v, blocked)
    assert _reverse_route_count(h.meetings, costs, u, v, blocked) == (score, len(paths))
    return score, paths


def cheapest_paths(m, t, u, v, barred=False) -> tuple[tuple[int, ...], ...]:
    """Return all cheapest paths as tuples of intermediate knots from u toward v."""
    if u > v:
        return tuple(sorted(path[::-1] for path in cheapest_paths(m, t, v, u, barred)))
    return _path_read(m, t, u, v, barred)[1]


def path_score(m, t, u, v, barred=False) -> int | None:
    """Return W or W_S and use None when no path exists."""
    return _path_read(m, t, min(u, v), max(u, v), barred)[0]


@cache
def _contracted_start(m, t):
    h = _history(m, t)
    start = start_set(m, t)
    aggregate = len(h.meetings)
    mapped = tuple(aggregate if k in start else k for k in range(aggregate))
    graph = [set() for _ in range(aggregate + 1)]
    for a, old in enumerate(h.meetings):
        graph[mapped[a]].update(mapped[b] for b in old if mapped[b] != mapped[a])
    pure_round_two = {k for k, label in enumerate(h.labels) if label[0] == "P" and sum(label[1]) == 1}
    discounts = frozenset((a, b) for pure in pure_round_two for a, b in ((aggregate, pure), (pure, aggregate)))
    costs = tuple(len(row) - 2 for row in _stage(m, t)) + (2 * m - 2,)
    return tuple(map(frozenset, graph)), costs, discounts


def contracted_score(m, t, u, v, *, discounted=True) -> int:
    """Return the start-contracted path score, using the frozen W° discount by default."""
    graph, costs, discounts = _contracted_start(m, t)
    # The charged path excludes both members. Its first link comes after u.
    discounts = frozenset((a, b) for a, b in discounts if u not in (a, b) and v not in (a, b)) if discounted else frozenset()
    score, _ = _least_routes(graph, costs, u, v, discounts=discounts)
    assert score is not None
    return score


@cache
def _wired_meetings(m, t):
    h = _history(m, t)
    outside = len(h.meetings)
    loose_knots = frozenset(k for k, n in enumerate(h.loose) if n)
    return tuple(h.meetings[k] | {outside} if n else h.meetings[k] for k, n in enumerate(h.loose)) + (loose_knots,)


def bond_cut(m, t, u, v, knots, *, loose=False, barred=False) -> frozenset[int] | None:
    """Return a valid cut for the requested pair and reading, if the set supplies one."""
    h = _history(m, t)
    inside = frozenset(knots)
    if not inside or not inside <= frozenset(range(len(h.labels))):
        return None
    if barred and inside & start_set(m, t):
        return None
    if loose and not {u, v} <= inside:
        return None

    graph = _wired_meetings(m, t)
    outside = len(h.labels)
    rest = frozenset(range(len(graph))) - inside
    if _distances(graph, next(iter(inside)), rest).keys() != inside:
        return None
    if _distances(graph, outside, inside).keys() != rest:
        return None
    supports = _stage(m, t)
    cut = set()
    for k in inside:
        cut.symmetric_difference_update(supports[k])
    for k in (u, v):
        if not any(d in cut and (not loose or h.holders[d] == (k,)) for d in supports[k]):
            return None
    return frozenset(cut)


def _transfer_steps(m, t, a, b):
    """Read witnessed steps from the roster proof's sum and offshoot labels."""
    x = a[1] if a[0] == "P" else _units(m, a[1], t - 1)
    y = b[1] if b[0] == "P" else _units(m, b[1], t - 1)
    return sum(abs(first - second) for first, second in zip(x, y)) // 2 + (a[0] == "E") + (b[0] == "E")


def _check_automorphisms(m, t):
    """Check that each start permutation extends to meetings and loose holdings."""
    h = _history(m, t)
    perms = start_permutations(m, t)
    assert len(set(perms)) == factorial(m)
    start = start_set(m, t)
    live = set(members(m, t))
    for perm in perms:
        assert set(perm) == set(range(len(h.labels)))
        assert {perm[k] for k in start} == start
        assert {perm[k] for k in live} == live
        for k, other in enumerate(perm):
            assert {perm[x] for x in h.meetings[k]} == h.meetings[other]
            assert h.loose[k] == h.loose[other]
    return len(perms)


def _ball_counts(m, t, step_distances):
    diameter = max(max(row.values()) for row in step_distances.values())
    out = []
    for radius in range(diameter + 1):
        greatest = max(sum(value <= radius for value in row.values()) for row in step_distances.values())
        unrestricted = sum(comb(m - 1, j) * comb(m - 1 + j, j) * comb(radius, j) for j in range(m))
        if m == 3:
            assert unrestricted == 3 * radius**2 + 3 * radius + 1
        assert greatest <= unrestricted
        assert (greatest == unrestricted) == (m * radius <= t - 1)
        out.append({"radius": radius, "maximum": greatest, "unrestricted": unrestricted})
    return out


def _verify_cut_sizes(m, t, u, v, paths, score, barred, counts, errors):
    """Verify both cut checks for every tied optimum, irrespective of loose-plan limits."""
    if score is None:
        assert not paths
        return
    supports = _stage(m, t)
    assert paths
    counts["reachable pairs"] += 1
    counts["pairs with ties"] += len(paths) > 1
    counts["paths"] += len(paths)
    counts["largest tie"] = max(counts["largest tie"], len(paths))
    for path in paths:
        assert set(path).isdisjoint({u, v}) and len(set(path)) == len(path)
        assert sum(len(supports[k]) - 2 for k in path) == score
        for loose in (False, True):
            knots = (u, *path, v) if loose else path
            expected_size = score + 2
            if loose:
                expected_size += len(supports[u]) + len(supports[v]) - 4
            cut = bond_cut(m, t, u, v, knots, loose=loose, barred=barred)
            reading = "loose" if loose else "held"
            if cut is None or len(cut) != expected_size:
                errors.append({"pair": (u, v), "path": path, "barred": barred, "reading": reading,
                               "expected cut size": expected_size, "valid cut size": None if cut is None else len(cut)})
            else:
                counts[f"valid {reading} cuts"] += 1


def _archive_label(label):
    return ["P", list(label[1])] if label[0] == "P" else list(label)


def _compare_round(archive):
    m, t = archive["m"], archive["round"]
    h = _history(m, t)
    live = members(m, t)
    supports = _stage(m, t)
    start = start_set(m, t)
    pair_indices = list(combinations(live, 2))
    recorded = {(pair["u"], pair["v"]): pair for pair in archive["pairs"]}
    assert len(recorded) == len(archive["pairs"]) == len(pair_indices)
    assert set(pair_indices) == recorded.keys()
    assert (len(supports), len(h.holders), len(live)) == (archive["knots"], archive["distinctions"], archive["members"])
    assert start == set(archive["start knots"])
    assert not archive["history departures"]

    witnessed = {u: set() for u in live}
    for u, v in pair_indices:
        if h.meetings[u] & h.meetings[v]:
            witnessed[u].add(v)
            witnessed[v].add(u)
    step_distances = {u: _distances(witnessed, u) for u in live}
    meeting_distances = {u: _distances(h.meetings, u) for u in live}
    barred_distances = {u: _distances(h.meetings, u, start) for u in live}
    balls = _ball_counts(m, t, step_distances)
    for ball in balls:
        radius = str(ball["radius"])
        if radius in archive["ball counts"]:
            assert ball["maximum"] == archive["ball counts"][radius]

    orbit_scores = {}
    one_step = Counter()
    counts = {"full": Counter(), "barred": Counter()}
    cut_errors = []
    archive_mismatches = []
    pair_rows = []
    for u, v in pair_indices:
        a, b = h.labels[u], h.labels[v]
        old = recorded[u, v]
        pair = (u, v)
        orbit = pair_orbit(m, t, u, v)
        canonical_labels = min(tuple(sorted((h.labels[x], h.labels[y]))) for x, y in orbit)
        step = step_distances[u][v]
        assert step == _transfer_steps(m, t, a, b)
        distance = meeting_distances[u][v]
        assert distance == 2 * step - (a[0] == "E" and b[0] == "E")
        separated = v not in barred_distances[u]
        offshoot_pair = (a[0] == "E" or b[0] == "E") and step == 1
        common = h.meetings[u] & h.meetings[v]
        assert bool(common) == (step == 1)
        cheapest_parent = min((len(supports[w]) - 1 for w in common), default=None)
        cheapest_parents = sorted(w for w in common if len(supports[w]) - 1 == cheapest_parent)
        if cheapest_parent is not None:
            one_step[cheapest_parent] += 1
            if old["B"] != cheapest_parent:
                archive_mismatches.append({"pair": pair, "field": "one-step B", "archive": old["B"], "recount": cheapest_parent})

        w = path_score(m, t, u, v)
        ws = path_score(m, t, u, v, True)
        assert (ws is None) == separated
        contracted = contracted_score(m, t, u, v)
        plain_contracted = contracted_score(m, t, u, v, discounted=False)
        full_paths = cheapest_paths(m, t, u, v)
        barred_paths = cheapest_paths(m, t, u, v, True)
        for barred, reading, routes, cost in ((False, "full", full_paths, w), (True, "barred", barred_paths, ws)):
            _verify_cut_sizes(m, t, u, v, routes, cost, barred, counts[reading], cut_errors)
            saved_route = old.get("path S" if barred else "path")
            assert bool(saved_route) == bool(routes)
            if saved_route is not None:
                assert tuple(saved_route) in routes
        observed = {"names": [_archive_label(a), _archive_label(b)], "orbit": str(canonical_labels), "s": step,
                    "meeting steps": distance, "places": [len(supports[u]), len(supports[v])],
                    "offshoot pair": offshoot_pair, "separated by S": separated,
                    "W": w, "W S": ws, "W start as one": contracted}
        for field, value in observed.items():
            if old.get(field) != value:
                archive_mismatches.append({"pair": pair, "field": field, "archive": old.get(field), "recount": value})
        observed.update({"pair": pair, "canonical labels": canonical_labels, "representative": orbit[0],
                         "orbit size": len(orbit), "cheapest common parent bond bound": cheapest_parent,
                         "cheapest common parents": cheapest_parents, "plain contracted W": plain_contracted,
                         "W path count": len(full_paths), "W S path count": len(barred_paths)})
        pair_rows.append(observed)

        # The loose bound adds the same endpoint charge to each path's score.
        values = (w, ws, contracted, plain_contracted, len(full_paths), len(barred_paths), step, cheapest_parent)
        assert orbit_scores.setdefault(canonical_labels, values) == values

    assert sum(row["offshoot pair"] for row in pair_rows) == m
    return {
        "m": m, "round": t, "knots": len(supports), "distinctions": len(h.holders), "members": len(live),
        "unordered pairs": len(pair_indices), "start permutations checked": _check_automorphisms(m, t),
        "pair orbits": len(orbit_scores), "offshoot pairs": m, "one-step parent bounds": dict(sorted(one_step.items())),
        "balls": balls, "path checks": counts, "path cut failures": cut_errors, "archive differences": archive_mismatches,
        "discount changes contracted score at pairs": sum(row["W start as one"] != row["plain contracted W"] for row in pair_rows),
        "loose bond optimized in the archive": archive["loose"],
    }, {"m": m, "round": t, "labels in archive order": h.labels, "pairs": pair_rows}


def main():
    with gzip_open(HERE.parent / "rounds.json.gz", "rt") as source:
        archived = json.load(source)
    assert [(r["m"], r["round"]) for r in archived] == [(3, t) for t in range(2, 7)] + [(4, t) for t in range(2, 5)]
    checked = [_compare_round(record) for record in archived]
    counts = [item[0] for item in checked]
    for stem, payload in (("history_counts", counts), ("history_pairs", [item[1] for item in checked])):
        pending = HERE / f"{stem}.pending.json"
        pending.write_text(json.dumps(payload, indent=1) + "\n")
        pending.replace(HERE / f"{stem}.json")
    assert not any(row["archive differences"] or row["path cut failures"] for row in counts)
    for row in counts:
        print(f"m={row['m']} round={row['round']} pairs={row['unordered pairs']} orbits={row['pair orbits']} "
              f"paths={row['path checks']['full']['paths']}/{row['path checks']['barred']['paths']} (full/barred)")


if __name__ == "__main__":
    main()
