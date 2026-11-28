"""Independently recount the least parity bonds of the two grown rosters."""

import argparse
from collections import Counter, defaultdict
from functools import cache
from heapq import heappop, heappush
from itertools import combinations
import json
from pathlib import Path
from random import Random
import resource
import sys
from time import monotonic

from pysat.card import ITotalizer
from pysat.solvers import Solver

import histories


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from knotlab.knots import check_knot
from knotlab.relations import Relation


ROUNDS = ((3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (4, 2), (4, 3), (4, 4))
LARGE = {(3, 6), (4, 4)}
EXTRA_ORBITS = 12


class Meetings:
    def __init__(self, supports):
        self.supports = tuple(map(frozenset, supports))
        self.outside = len(supports)
        self.knots = frozenset(range(self.outside))
        self.all = self.knots | {self.outside}
        holding = defaultdict(list)
        for knot, support in enumerate(self.supports):
            for distinction in support:
                holding[distinction].append(knot)
        self.holders = {}
        self.neighbours = [set() for _ in self.all]
        for distinction, knots in sorted(holding.items()):
            assert 1 <= len(knots) <= 2
            a, b = knots if len(knots) == 2 else (knots[0], self.outside)
            self.holders[distinction] = (a, b)
            self.neighbours[a].add(b)
            self.neighbours[b].add(a)
        self.bit = {d: 1 << index for index, d in enumerate(self.holders)}
        self.parity_checks = tuple(sum(self.bit[d] for d in s) for s in self.supports)

    def components(self, knots):
        remaining = set(knots)
        groups = []
        while remaining:
            initial = min(remaining)
            stack = [initial]
            group = {initial}
            remaining.remove(initial)
            while stack:
                neighbours = self.neighbours[stack.pop()] & remaining
                remaining.difference_update(neighbours)
                group.update(neighbours)
                stack.extend(neighbours)
            groups.append(group)
        return groups

    def boundary_knots(self, group):
        return set().union(*(self.neighbours[k] for k in group)) - group

    def cut(self, selected):
        """Sum the raw parity supports of the selected knots modulo two."""
        distinctions = set()
        for knot in selected:
            distinctions.symmetric_difference_update(self.supports[knot])
        return distinctions

    def meets_needs(self, cut, needs):
        return all(cut & group for group in needs)

    def valid(self, selected, needs, barred):
        return (
            not (selected & barred)
            and len(self.components(selected)) == 1
            and len(self.components(self.all - selected)) == 1
            and self.meets_needs(self.cut(selected), needs)
        )

    def projected_parity(self, cut):
        """Forget hidden distinctions by eliminating their columns in the check rows."""
        observed = sum(self.bit[d] for d in cut)
        hidden_basis = {}
        surviving = set()
        for row in self.parity_checks:
            while hidden := row & ~observed:
                pivot = hidden.bit_length()
                if pivot not in hidden_basis:
                    hidden_basis[pivot] = row
                    break
                row ^= hidden_basis[pivot]
            else:
                if row:
                    surviving.add(row)
        return surviving == {observed}

    def needs(self, u, v, loose):
        return tuple(
            frozenset(d for d in self.supports[k] if not loose or self.outside in self.holders[d])
            for k in (u, v)
        )

    def path_candidate(self, u, v, loose, allowed):
        """Get an optional upper bound. Its cut must pass the full witness check."""
        if loose:
            starts, ends = {u}, {v}
        else:
            allowed = allowed - {u, v}
            starts, ends = self.neighbours[u], self.neighbours[v]
        starts, ends = starts & allowed, ends & allowed
        weight = [max(1, len(support) - 2) for support in self.supports]
        best = {k: weight[k] for k in starts}
        queue = []
        for k in sorted(starts):
            heappush(queue, (best[k], (k,)))
        while queue:
            score, path = heappop(queue)
            knot = path[-1]
            if score != best[knot]:
                continue
            if knot in ends:
                return set(path)
            for new in sorted(self.neighbours[knot] & allowed):
                total = score + weight[new]
                if new not in best or total < best[new]:
                    best[new] = total
                    heappush(queue, (total, (*path, new)))
        return set()


class LeastBond:
    """Boolean cut minimization with exact cardinality and component separation."""

    def __init__(self, meetings):
        self.meetings = meetings
        self.cut_literals = {
            distinction: literal
            for literal, distinction in enumerate(meetings.holders, start=meetings.outside + 2)
        }
        self.solver = Solver(name="cd")
        self.separation_count = 0
        self.sat_count = 0
        outside_lit = self.literal(meetings.outside)
        self.solver.add_clause([-outside_lit])
        for d, (a, b) in meetings.holders.items():
            x, y, cut = self.literal(a), self.literal(b), self.cut_literals[d]
            self.solver.append_formula(((-x, -y, -cut), (x, y, -cut), (x, -y, cut), (-x, y, cut)))
        with ITotalizer(lits=list(self.cut_literals.values()), ubound=len(self.cut_literals)) as count:
            self.solver.append_formula(count.cnf.clauses)
            self.threshold = tuple(count.rhs)
            self.top_id = count.top_id

        for i in sorted(meetings.knots):
            neighbours = meetings.neighbours[i]
            # An isolated selected knot can only form a singleton.
            selected_boundary = [self.literal(k) for k in sorted(neighbours & meetings.knots)]
            for j in sorted(meetings.knots - neighbours - {i}):
                self.solver.add_clause([-self.literal(i), -self.literal(j), *selected_boundary])
            # An unselected knot with no unselected neighbor cannot reach the outside.
            if meetings.outside not in neighbours:
                self.solver.add_clause([self.literal(i), *(-self.literal(k) for k in sorted(neighbours))])

    @staticmethod
    def literal(knot):
        return knot + 1

    def close(self):
        self.solver.delete()

    def require(self, gate, clause):
        self.solver.add_clause([-gate, *clause])

    def place_layers(self, gate, origins, targets, allowed):
        """Any connected selected set meeting both demand groups meets each intervening layer."""
        layer = set(origins)
        reached = set(origins)
        while layer and not layer & targets:
            self.require(gate, [self.literal(k) for k in sorted(layer)])
            layer = self.meetings.boundary_knots(layer) & (allowed - reached)
            reached.update(layer)
        return bool(layer)

    def reject_components(self, selected_parts, outside_parts):
        usual_knots = self.meetings.knots
        for group in selected_parts if len(selected_parts) > 1 else ():
            boundary = self.meetings.boundary_knots(group) & usual_knots
            required = [self.literal(k) for k in sorted(boundary)]
            # If any knot in this part and another away from it are selected,
            # a connected set must select a knot on this part's boundary.
            for k in sorted(group):
                for other in sorted(usual_knots - group - boundary):
                    self.solver.add_clause([-self.literal(k), -self.literal(other), *required])
                    self.separation_count += 1
        for group in outside_parts:
            if self.meetings.outside in group:
                continue
            boundary = self.meetings.boundary_knots(group)
            required = [-self.literal(k) for k in sorted(boundary)]
            for k in sorted(group):
                self.solver.add_clause([self.literal(k), *required])
                self.separation_count += 1

    def within(self, assumptions, maximum):
        if maximum < len(self.threshold):
            assumptions = [*assumptions, -self.threshold[maximum]]
        while True:
            self.sat_count += 1
            if not self.solver.solve(assumptions=assumptions):
                return None
            selected = {
                lit - 1 for lit in self.solver.get_model() if 0 < lit <= self.meetings.outside
            }
            selected_parts = self.meetings.components(selected)
            outside_parts = self.meetings.components(self.meetings.all - selected)
            if len(selected_parts) == len(outside_parts) == 1:
                return selected
            self.reject_components(selected_parts, outside_parts)

    def solve(self, u, v, loose=False, barred=frozenset()):
        graph = self.meetings
        needs = graph.needs(u, v, loose)
        candidate = graph.path_candidate(u, v, loose, graph.knots - barred)
        return self.solve_needs(needs, barred, candidate)

    def solve_needs(self, needs, barred=frozenset(), candidate=None):
        """Minimize with any two groups of required distinction IDs."""
        graph = self.meetings
        allowed = graph.knots - barred
        starts, ends = ({k for d in group for k in graph.holders[d]} & allowed for group in needs)
        self.top_id += 1
        gate = self.top_id
        for group in needs:
            self.require(gate, [self.cut_literals[d] for d in sorted(group)])
        try:
            if not (self.place_layers(gate, starts, ends, allowed)
                    and self.place_layers(gate, ends, starts, allowed)):
                return None, "separated"
            assumptions = [gate, *(-self.literal(k) for k in sorted(barred))]
            best = candidate
            if best is None or not graph.valid(best, needs, barred):
                best = self.within(assumptions, len(self.threshold))
                if best is None:
                    return None, "inaccessible"
            # Consecutive strict bounds generally need only one refutation: the optional
            # path bound is tight or nearly tight here. Every model can jump several sizes.
            while (better := self.within(assumptions, len(graph.cut(best)) - 1)) is not None:
                best = better
            return best, "finite"
        finally:
            self.solver.add_clause([-gate])


@cache
def canonical_parity(size):
    names = tuple(map(str, range(size)))
    rows = frozenset(
        tuple(bool(state & (1 << i)) for i in range(size))
        for state in range(1 << size)
        if state.bit_count() % 2 == 0
    )
    return check_knot(Relation(names, rows), names[:-1], names[-1]).is_knot


def witness(meetings, pair, selected, status, loose, barred, starts):
    if selected is None:
        return {"distance": None, "status": status}
    cut = meetings.cut(selected)
    assert meetings.valid(selected, meetings.needs(*pair, loose), barred)
    assert meetings.projected_parity(cut), (pair, selected, cut)
    if 3 <= len(cut) <= 8:
        assert canonical_parity(len(cut))
    shared_places = sum(a in selected and b in selected for a, b in meetings.holders.values())
    return {
        "status": status,
        "distance": len(cut) - 1,
        "set": sorted(selected),
        "cut": sorted(cut),
        "cycles": shared_places - len(selected) + 1,
        "held_start": bool(selected & starts),
        "projected_parity": True,
    }


def selections(m, t, probe):
    pairs = list(combinations(histories.members(m, t), 2))
    if probe:
        return {pairs[i]: "probe" for i in (0, len(pairs) // 2, len(pairs) - 1)}
    if (m, t) not in LARGE:
        return dict.fromkeys(pairs, "exhaustive")
    orbits = {pair: histories.pair_orbit(m, t, *pair) for pair in pairs}
    representatives = {pair for pair, orbit in orbits.items() if pair == orbit[0]}
    sampleable = [orbit for pair, orbit in orbits.items() if pair in representatives and len(orbit) > 1]
    count = min(EXTRA_ORBITS, len(sampleable))
    extra = set()
    for i in range(count):
        orbit = sampleable[i * len(sampleable) // count]
        extra.add(orbit[1 + i % (len(orbit) - 1)])
    selected = dict.fromkeys(pairs, "remaining non-representative")
    selected.update(dict.fromkeys(representatives, "representative"))
    selected.update(dict.fromkeys(extra, "non-representative sample"))
    return selected


def recount(m, t, probe=False):
    start = monotonic()
    meetings = Meetings(histories.build(m, t))
    starts = histories.start_set(m, t)
    choices = selections(m, t, probe)
    readings = [("B", False, frozenset()), ("B S", False, starts)]
    if (m, t) not in LARGE:
        readings.extend((("B loose", True, frozenset()), ("B loose S", True, starts)))
    search = LeastBond(meetings)
    rows = []
    counts = Counter()
    try:
        for i, (pair, selection) in enumerate(choices.items(), 1):
            measures = {}
            for key, loose, barred in readings:
                selected, status = search.solve(*pair, loose=loose, barred=barred)
                measures[key] = witness(meetings, pair, selected, status, loose, barred, starts)
                counts[(key, status)] += 1
            rows.append({"u": pair[0], "v": pair[1], "selection": selection, "readings": measures})
            if i % 20 == 0:
                print(f"{m},{t}: {i}/{len(choices)} direct pairs in {monotonic() - start:.1f}s", flush=True)
    finally:
        search.close()
    orbit_rechecks = 0
    if not probe:
        by_pair = {
            (row["u"], row["v"]): tuple(r["distance"] for r in row["readings"].values())
            for row in rows
        }
        for pair, distance in by_pair.items():
            representative = histories.pair_orbit(m, t, *pair)[0]
            if representative != pair:
                assert distance == by_pair[representative], (m, t, pair, representative, distance)
                orbit_rechecks += 1
    result = {
        "m": m,
        "round": t,
        "pairs": rows,
        "selection_counts": dict(Counter(choices.values())),
        "direct_non_representative_comparisons": orbit_rechecks,
        "counts": {key: {status: count for (reading, status), count in counts.items() if reading == key}
                   for key, _, _ in readings},
        "exact_sat_queries": search.sat_count,
        "component_clauses": search.separation_count,
        "seconds": round(monotonic() - start, 3),
    }
    print(f"{m},{t}: {len(rows)} direct pairs in {result['seconds']}s, {search.sat_count} SAT queries", flush=True)
    return result


def smoke():
    """Compare exact optimum and inaccessibility with enumeration on arbitrary small meetings."""
    rng = Random(306231)
    count = 0
    for n in range(3, 8):
        for _ in range(8):
            supports = [set() for _ in range(n)]
            distinction = 0
            for a, b in combinations(range(n + 1), 2):
                for copy in range(2):
                    if rng.randrange(4 + 5 * copy) != 0:
                        continue
                    supports[a].add(distinction)
                    if b < n:
                        supports[b].add(distinction)
                    distinction += 1
            graph = Meetings(supports)
            if len(graph.components(graph.all)) != 1:
                continue
            search = LeastBond(graph)
            try:
                for u, v in combinations(range(n), 2):
                    for loose in (False, True):
                        barred = frozenset(k for k in range(n) if rng.randrange(6) == 0)
                        needs = graph.needs(u, v, loose)
                        candidates = [
                            selected for size in range(1, n + 1) for row in combinations(range(n), size)
                            if graph.valid(selected := set(row), needs, barred)
                        ]
                        expected = min((len(graph.cut(s)) for s in candidates), default=None)
                        selected, _ = search.solve(u, v, loose, barred)
                        actual = None if selected is None else len(graph.cut(selected))
                        assert actual == expected, (supports, u, v, loose, barred, actual, expected)
                        count += 1
            finally:
                search.close()
    print(f"Exhaustive control agreed on {count} exact queries", flush=True)
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true", help="run the small control and three pairs per round")
    parser.add_argument("--round", type=int, nargs=2, action="append", metavar=("M", "T"),
                        help="check only a selected round without saving a result")
    args = parser.parse_args()
    start = monotonic()
    control = smoke()
    selected_rounds = tuple(map(tuple, args.round)) if args.round else ROUNDS
    assert all(mt in ROUNDS for mt in selected_rounds)
    results = [recount(*mt, probe=args.probe) for mt in selected_rounds]
    peak_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    result = {
        "exhaustive_control_queries": control,
        "orbit_representatives": "lexicographically first pair of knot indices in each start-permutation orbit",
        "orbit_sample": "one alternate pair from each of 12 evenly spaced nontrivial orbits in each largest round; all other pairs also read directly",
        "rounds": results,
        "seconds": round(monotonic() - start, 3),
        "peak_rss_kib": peak_kib,
    }
    if not args.probe and not args.round:
        (HERE / "bonds.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Finished in {result['seconds']}s, peak RSS {peak_kib} KiB", flush=True)


if __name__ == "__main__":
    main()
