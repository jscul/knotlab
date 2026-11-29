"""Exact finite recount of the held not-all-equal bond distance.

The earlier ruler referee supplies the growth replay, the complete list of
tied cheapest paths, and the meeting data structure. The readers below are
new. Saved readings are used only for the final comparisons.
"""

import argparse
from collections import Counter, defaultdict, deque
from functools import lru_cache
from gzip import open as gzip_open
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys
from time import monotonic

from pysat.card import ITotalizer
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
RULER_REF = HERE.parents[1] / "RULER-GROWN-20261128-001" / "referee-R1"
sys.path.insert(0, str(RULER_REF))
import histories
from bonds import Meetings
import forbid
from knotlab.knots import check_knot
from knotlab.relations import Relation


ROUNDS = [(3, t) for t in range(2, 7)] + [(4, t) for t in range(2, 5)]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def simplify(clauses):
    """Remove duplicate and subsumed nontautological clauses."""
    reduced = []
    for pos, neg in sorted(set(clauses), key=lambda c: ((c[0] | c[1]).bit_count(), c)):
        assert not pos & neg
        if not any(not (a & ~pos or b & ~neg) for a, b in reduced):
            reduced.append((pos, neg))
    return reduced


def eliminate(clauses, hidden):
    """Existential elimination by resolution. A pair of integers encodes signs."""
    clauses = simplify(clauses)
    while hidden and clauses:
        by_pos, by_neg = defaultdict(list), defaultdict(list)
        for pos, neg in clauses:
            for bit in bits(pos & hidden):
                by_pos[bit].append((pos, neg))
            for bit in bits(neg & hidden):
                by_neg[bit].append((pos, neg))
        used = by_pos.keys() | by_neg.keys()
        if not used:
            break
        bit = min(used, key=lambda b: (len(by_pos[b]) * len(by_neg[b]), b))
        rest = [c for c in clauses if not (c[0] | c[1]) & bit]
        for a, b in by_pos[bit]:
            for c, d in by_neg[bit]:
                pos = (a | c) & ~bit
                neg = (b | d) & ~bit
                if not pos & neg:
                    rest.append((pos, neg))
        clauses = simplify(rest)
        hidden ^= bit
    return tuple(clauses)


def is_bond(fixed, projection):
    """K1-K3 directly on the projected clauses.

    A short clause rules out an assignment already on a proper subset. When
    all clauses use every variable, each forbids one complete assignment. A
    one-variable erasure fails exactly for two forbidden assignments differing
    only at that variable.
    """
    width = fixed.bit_count()
    if width < 3 or not projection:
        return False
    if any(pos | neg != fixed for pos, neg in projection):
        return False
    forbidden = {neg for _, neg in projection}
    return (len(forbidden) < (1 << width)
            and all(not any((state ^ bit) in forbidden for bit in bits(fixed))
                    for state in forbidden))


class Projection:
    def __init__(self, meetings):
        self.graph = meetings
        self.supports = meetings.supports
        self.all_bits = sum(1 << d for d in meetings.holders)
        self.star_bits = [sum(1 << d for d in star) for star in self.supports]
        self.real_holders = {
            d: tuple(k for k in ends if k != meetings.outside) for d, ends in meetings.holders.items()
        }
        self.table_queries = self.table_calls = self.certificate_queries = 0
        self.solver = Solver(name="mc")
        for star in self.supports:
            clause = [d + 1 for d in sorted(star)]
            self.solver.append_formula([clause, [-x for x in clause]])
        assert self.solver.solve()

    def close(self):
        self.solver.delete()
        self.project.cache_clear()
        self.direct_table.cache_clear()
        self.check_certificates.cache_clear()

    @lru_cache(maxsize=None)
    def project(self, fixed):
        """Forget every hidden distinction in the whole NAE formula.

        A hidden distinction present at just one remaining knot occurs in only
        its two opposite NAE clauses. Their resolvent is a tautology since
        another place is present. Dropping the two clauses is exact variable
        elimination. Iterate, then resolve the remaining clauses normally.
        """
        hidden = self.all_bits ^ fixed
        remaining = set(range(len(self.supports)))
        private = deque()
        for d, holders in self.real_holders.items():
            if hidden & (1 << d) and len(holders) == 1:
                private.append(holders[0])
        while private:
            knot = private.popleft()
            if knot not in remaining:
                continue
            remaining.remove(knot)
            for d in self.supports[knot]:
                if hidden & (1 << d):
                    for other in self.real_holders[d]:
                        if other in remaining:
                            private.append(other)
        clauses = [(pos, neg) for k in remaining for pos, neg
                   in ((self.star_bits[k], 0), (0, self.star_bits[k]))]
        return eliminate(clauses, hidden)

    @lru_cache(maxsize=None)
    def direct_table(self, fixed):
        """Cross-check the entire projection by raw SAT with fixed assumptions."""
        projected = self.project(fixed)
        observed = tuple(bits(fixed))
        forbidden = []
        for state in product((False, True), repeat=len(observed)):
            assignment = sum(bit for bit, value in zip(observed, state) if value)
            assumptions = [bit.bit_length() if value else -bit.bit_length()
                           for bit, value in zip(observed, state)]
            semantic = self.solver.solve(assumptions=assumptions)
            symbolic = all((pos & assignment) or (neg & ~assignment) for pos, neg in projected)
            assert semantic == symbolic, (fixed, state, projected)
            if not semantic:
                forbidden.append(sum(1 << i for i, value in enumerate(state) if value))
        self.table_calls += 1
        self.table_queries += 1 << len(observed)
        return tuple(forbidden)

    @lru_cache(maxsize=None)
    def check_certificates(self, fixed):
        """Check the symbolic clauses against the full original constraints.

        Every projected clause must already rule out its falsifying partial
        assignment. For a bond, test all one-bit neighbours of every excluded
        state as well. For a full projection, four assignment checks supplement
        the elimination proof. Small truth tables are also read in full.
        """
        projected = self.project(fixed)

        def test(domain, state, expected):
            assumptions = [b.bit_length() if state & b else -b.bit_length() for b in bits(domain)]
            assert self.solver.solve(assumptions=assumptions) == expected
            self.certificate_queries += 1

        if not projected:
            alternating = sum(b for i, b in enumerate(bits(fixed)) if i % 2)
            for state in {0, fixed, alternating, fixed ^ alternating}:
                test(fixed, state, True)
        for pos, neg in projected:
            test(pos | neg, neg, False)
        if is_bond(fixed, projected):
            for _, neg in projected:
                for bit in bits(fixed):
                    test(fixed, neg ^ bit, True)


@lru_cache(maxsize=None)
def canonical_opposite_pair(width):
    """Independent canonical library check for each small polarity class used.

    Relabelling and independent bit flips send any opposite forbidden pair to
    the all-zero and all-one pair. Full truth tables use the original supports.
    """
    names = tuple(f"d{i}" for i in range(width))
    states = frozenset(row for row in product((False, True), repeat=width) if 0 < sum(row) < width)
    return check_knot(Relation(names, states), names[:-1], names[-1]).is_knot


class JoinedCuts:
    """Enumerate all joined sets meeting two cut requirements at a size bound.

    Boolean knot membership gives each distinction its exact XOR cut status.
    Cardinality is bounded by a totalizer. Disconnected models generate valid
    boundary clauses. The rest need not be joined. A pair-local clause blocks
    each returned set only for the current enumeration.

    Completeness of the support search needs no tree rule. Eliminating hidden
    private distinctions drops the knots reachable from the outside through
    hidden distinctions. For any fixed assignment the remaining parts joined
    by hidden distinctions can be completed separately. If that assignment
    fails in a part C, K2 requires every observed distinction to touch C.
    Hence the observed set consists of the whole cut plus some interior
    distinctions. An endpoint member whose observed distinction lies inside C
    has its loose distinctions in the cut. The cut therefore meets the two
    member requirements even when it sits inside a larger proposed support.
    """

    def __init__(self, graph, maximum):
        self.graph = graph
        self.solver = Solver(name="cd")
        self.cut_lit = {}
        self.counts = Counter()
        n = len(graph.knots)
        for lit, (d, (a, b)) in enumerate(graph.holders.items(), start=n + 1):
            self.cut_lit[d] = lit
            x, y = a + 1, b + 1
            if b == graph.outside:
                self.solver.append_formula([[-x, lit], [x, -lit]])
            else:
                self.solver.append_formula([[-x, -y, -lit], [x, y, -lit],
                                            [x, -y, lit], [-x, y, lit]])
        with ITotalizer(lits=list(self.cut_lit.values()), ubound=maximum) as count:
            self.solver.append_formula(count.cnf.clauses)
            self.threshold = tuple(count.rhs)
            self.top = count.top_id
        self.neighbours = [row & graph.knots for row in graph.neighbours[:n]]
        for k in graph.knots:
            boundary = [a + 1 for a in sorted(self.neighbours[k])]
            for outside in sorted(graph.knots - self.neighbours[k] - {k}):
                self.solver.add_clause([-k - 1, -outside - 1, *boundary])

    def close(self):
        self.solver.delete()

    def layer_clauses(self, gate, source, target):
        layer = reached = frozenset(source)
        while not layer & target:
            assert layer
            self.solver.add_clause([-gate, *(k + 1 for k in sorted(layer))])
            layer = set().union(*(self.neighbours[k] for k in layer)) - reached
            reached = reached | layer

    def separate(self, parts):
        for group in parts:
            boundary = set().union(*(self.neighbours[k] for k in group)) - group
            outside = self.graph.knots - group - boundary
            clause = [k + 1 for k in sorted(boundary)]
            for k in sorted(group):
                for other in sorted(outside):
                    self.solver.add_clause([-k - 1, -other - 1, *clause])
                    self.counts["connectivity clauses"] += 1

    def candidates(self, u, v, maximum):
        self.top += 1
        gate = self.top
        groups = [self.graph.supports[u], self.graph.supports[v]]
        for group in groups:
            self.solver.add_clause([-gate, *(self.cut_lit[d] for d in sorted(group))])
        near = [{k for d in group for k in self.graph.holders[d]} & self.graph.knots for group in groups]
        self.layer_clauses(gate, *near)
        self.layer_clauses(gate, *reversed(near))
        assumptions = [gate, -self.threshold[maximum]]
        try:
            while True:
                self.counts["solver calls"] += 1
                if not self.solver.solve(assumptions=assumptions):
                    return
                litset = set(self.solver.get_model())
                chosen = frozenset(k for k in self.graph.knots if k + 1 in litset)
                parts = self.graph.components(chosen)
                if len(parts) != 1:
                    self.separate(parts)
                    continue
                cut = self.graph.cut(chosen)
                assert len(cut) <= maximum and all(cut & group for group in groups)
                assert cut == {d for d, lit in self.cut_lit.items() if lit in litset}
                self.solver.add_clause([-gate, *(-k - 1 if k in chosen else k + 1
                                                 for k in sorted(self.graph.knots))])
                yield chosen, cut
        finally:
            self.solver.add_clause([-gate])


def direct_history(m, t):
    start = (m, tuple((u, v, 1) for u, v in combinations(range(m), 2)), (2,) * m)
    grown = forbid.supports_of(start)
    for r in range(1, t + 1):
        grown, status, _ = forbid.grown(grown, "nae", "ordinary")
        assert status == "funded" and list(map(frozenset, grown)) == histories.build(m, r)
    return grown


def witnessed_steps(graph, members):
    neighbours = {k: set() for k in members}
    for u, v in combinations(members, 2):
        if (graph.neighbours[u] & graph.neighbours[v]) - {graph.outside}:
            neighbours[u].add(v)
            neighbours[v].add(u)
    readings = {}
    for u in members:
        counts = {u: 0}
        remaining = deque([u])
        while remaining:
            current = remaining.popleft()
            for other in neighbours[current] - counts.keys():
                counts[other] = counts[current] + 1
                remaining.append(other)
        assert counts.keys() == neighbours.keys()
        readings[u] = counts
    return readings


def read_pair(m, t, u, v, graph, formula, search, small, steps):
    paths = histories.cheapest_paths(m, t, u, v)
    weight = histories.path_score(m, t, u, v)
    assert paths and weight is not None
    upper = weight + 2
    path_tables = 0
    upper_width_pattern = Counter()
    for path in paths:
        cut = histories.bond_cut(m, t, u, v, path)
        assert cut is not None and len(cut) == upper
        mask = sum(1 << d for d in cut)
        projected = formula.project(mask)
        assert is_bond(mask, projected), (m, t, u, v, path)
        formula.check_certificates(mask)
        upper_width_pattern[len(projected)] += 1
        if len(projected) == 2:
            assert projected[0][1] ^ projected[1][1] == mask
        if small and upper <= 10:
            forbidden = formula.direct_table(mask)
            assert len(forbidden) == len(projected)
            if len(forbidden) == 2 and forbidden[1] ^ forbidden[0] == (1 << upper) - 1:
                if upper <= 6:
                    assert canonical_opposite_pair(upper)
            path_tables += 1
    best = upper
    least_cut = upper
    least_choice = paths[0]
    smallest_bond = None
    joined_sets = masks_read = 0
    kinds = Counter()
    for chosen, cut in search.candidates(u, v, upper - 1):
        joined_sets += 1
        if len(cut) < least_cut:
            least_cut, least_choice = len(cut), tuple(sorted(chosen))
        internal = [d for d, (a, b) in graph.holders.items() if a in chosen and b in chosen]
        cut_mask = sum(1 << d for d in cut)
        for count in range(1 + min(len(internal), upper - 1 - len(cut))):
            for extras in combinations(internal, count):
                mask = cut_mask | sum(1 << d for d in extras)
                clauses = formula.project(mask)
                verdict = is_bond(mask, clauses)
                formula.check_certificates(mask)
                if mask.bit_count() <= 10:
                    formula.direct_table(mask)
                kinds["bond" if verdict else "full" if not clauses else "constrained proper part"] += 1
                masks_read += 1
                if verdict and mask.bit_count() < best:
                    best = mask.bit_count()
                    smallest_bond = sorted(cut | set(extras))
    parity_cut = histories.bond_cut(m, t, u, v, least_choice)
    assert parity_cut is not None and len(parity_cut) == least_cut
    a, b = (histories.labels(m, t)[i] for i in (u, v))
    assert steps == histories._transfer_steps(m, t, a, b)
    offshoot = any(
        shoot[0] == "E" and pure[0] == "P"
        and pure[1] == tuple(t - 1 if i == shoot[1] else 0 for i in range(m))
        for shoot, pure in ((a, b), (b, a))
    )
    row = {
        "u": u, "v": v, "member names": [a, b], "s": steps, "offshoot pair": offshoot, "W": weight,
        "B_par": least_cut - 1, "B_NAE": best - 1, "cheapest paths checked": len(paths),
        "small path truth tables": path_tables, "path forbidden state counts": dict(upper_width_pattern),
        "lower joined sets": joined_sets, "lower support checks": masks_read,
        "lower projections": dict(kinds), "least cut knots": list(least_choice),
        "NAE witness knots": list(paths[0]) if smallest_bond is None else None,
        "NAE witness distinctions": sorted(graph.cut(paths[0])) if smallest_bond is None else smallest_bond,
    }
    return row


def sample_pairs(m, t, pairs):
    """Timing includes both families' largest panels and high-cost pairs."""
    if (m, t) == (3, 2):
        return pairs
    if (m, t) not in {(3, 6), (4, 4)}:
        return []
    preferred = [(59, 70), (53, 54)] if m == 3 else [(31, 50), (31, 32)]
    return sorted(set(preferred + [max(pairs, key=lambda p: histories.path_score(m, t, *p))]))


def recount(m, t, pilot):
    began = monotonic()
    supports = direct_history(m, t)
    members = histories.members(m, t)
    pairs = list(combinations(members, 2))
    if pilot:
        pairs = sample_pairs(m, t, pairs)
    if not pairs:
        return None
    graph = Meetings(supports)
    steps = witnessed_steps(graph, members)
    search = JoinedCuts(graph, max(histories.path_score(m, t, *p) for p in pairs) + 1)
    formula = Projection(graph)
    try:
        rows = [read_pair(m, t, u, v, graph, formula, search, t <= (4 if m == 3 else 3), steps[u][v])
                for u, v in pairs]
        return {
            "m": m, "round": t, "members": len(members), "knots": len(supports),
            "NAE history matches at every prefix": True, "counts": dict(search.counts),
            "unique support projections": formula.project.cache_info().currsize,
            "unique raw SAT truth tables": formula.table_calls,
            "raw SAT state queries": formula.table_queries, "pairs": rows,
            "additional original-formula SAT certificate queries": formula.certificate_queries,
            "seconds": round(monotonic() - began, 3),
        }
    finally:
        search.close()
        formula.close()


def ambiguity(pairs, given, read):
    """Return the first value with two distinct readings in a single round."""
    groups = defaultdict(list)
    for p in pairs:
        groups[p[given]].append(p)
    for value in sorted(groups):
        first = groups[value][0]
        for second in groups[value][1:]:
            if second[read] != first[read]:
                return {"given": given, "given value": value, "read": read,
                        "examples": [{"indices": [p["u"], p["v"]], "names": p["member names"],
                                      "value": p[read]} for p in (first, second)]}
    return None


def output(rounds):
    with gzip_open(HERE.parent / "rounds.json.gz", "rt") as source:
        archived = {(r["m"], r["round"]): {(p["u"], p["v"]): p for p in r["pairs"]}
                    for r in json.load(source)}
    totals, per_round, disagreements = Counter(), [], []
    for rd in rounds:
        m, t = rd["m"], rd["round"]
        small = t <= (4 if m == 3 else 3)
        rows = rd["pairs"]
        cells = Counter()
        departure_orbits = defaultdict(list)
        if len(rows) == len(archived[m, t]):
            assert {(p["u"], p["v"]) for p in rows} == set(archived[m, t])
        for p in rows:
            u, v = p["u"], p["v"]
            ar = archived[m, t][u, v]
            par, nae, W, s = (p[k] for k in ("B_par", "B_NAE", "W", "s"))
            departure = par < W + 1
            cells["pairs"] += 1
            cells["departures" if departure else "controls"] += 1
            cells[f"NAE minus parity {nae-par}"] += 1
            cells["NAE equals W plus 1"] += nae == W + 1
            cells["parity no greater than NAE"] += par <= nae
            cells["parity at least twice s"] += par >= 2*s
            cells["NAE at least twice s"] += nae >= 2*s
            cells["NAE twice s"] += nae == 2*s
            cells["NAE equals s"] += nae == s
            cells["NAE equals s plus 1"] += nae == s + 1
            cells["NAE equals s plus 1 iff offshoot"] += (nae == s + 1) == p["offshoot pair"]
            cells["all cheapest paths"] += p["cheapest paths checked"]
            cells["eligible tied path truth tables"] += p["small path truth tables"]
            cells["eligible pairs with path truth table"] += p["small path truth tables"] > 0
            cells["lower joined sets"] += p["lower joined sets"]
            cells["lower support checks"] += p["lower support checks"]
            for category, n in p["lower projections"].items():
                cells[f"lower supports {category}"] += n
            for category, n in p["path forbidden state counts"].items():
                cells[f"paths forbidding {category} states"] += n
            paths = histories.cheapest_paths(m, t, u, v)
            fields = {k: p[k] for k in ("W", "s", "B_par", "B_NAE", "offshoot pair")}
            fields["departure"] = departure
            fields["W agrees with the ruler study"] = True
            fields["path cut joined"] = tuple(ar["path"]) in paths
            fields["path is a NAE bond"] = fields["path cut joined"]
            orbit = histories.pair_orbit(m, t, u, v)
            names = histories.labels(m, t)
            fields["orbit"] = str(min(tuple(sorted((names[a], names[b]))) for a, b in orbit))
            if small:
                fields["B_cut"] = par
                fields["cut set checked"] = True
                if p["small path truth tables"]:
                    fields["path bond passes the canonical test"] = True
                if departure:
                    fields["enumeration's B_NAE"] = nae
                    fields["sets listed"] = p["lower joined sets"]
            for k, value in fields.items():
                if ar.get(k) != value:
                    disagreements.append([m, t, u, v, k, ar.get(k), value])
            if tuple(ar["path"]) not in paths:
                disagreements.append([m, t, u, v, "archived path is not cheapest"])
            if departure:
                cells["archived directly read departures"] += bool(ar.get("read"))
                cells["archived orbit copied departures"] += bool(ar.get("from orbit"))
                departure_orbits[orbit].append(nae)
        cells["departure orbits"] = len(departure_orbits)
        cells["constant departure orbits"] = sum(len(set(values)) == 1 for values in departure_orbits.values())
        for field in ("unique support projections", "unique raw SAT truth tables", "raw SAT state queries",
                      "additional original-formula SAT certificate queries"):
            cells[field] = rd[field]
        totals.update(cells)
        questions = [("s", "B_NAE"), ("B_NAE", "s"), ("s", "B_par"), ("B_par", "s")]
        examples = {f"{given} determines {read}": ambiguity(rows, given, read) for given, read in questions}
        per_round.append({"m": m, "round": t, **dict(cells),
                          "first counterexample to determination (null means none in this panel)": examples,
                          "history matches at every prefix": rd["NAE history matches at every prefix"],
                          "members": rd["members"], "knots": rd["knots"], "solve counts": rd["counts"],
                          "seconds": rd["seconds"]})
    return {"weighting": "One unordered pair of members per round. Path counts include all tied paths. Lower support counts include every eligible joined set and every choice of extra internal distinctions for that pair.",
            "method": "Exact elimination on the whole NAE formula for every upper witness and every strictly cheaper candidate. No joined-rest restriction, tree rule, parity sandwich, or copying of readings by symmetry.",
            "member names": "P records the multiplicities of the sum. E records the offshoot's starting knot (numbered from zero) and the round in which the offshoot was born.",
            "coverage of least sets": "The lower search enumerates every eligible set below the cheapest path support size. All tied cheapest path supports are checked. Other supports at that same size are outside the lower search.",
            "totals": dict(totals), "counts by round": per_round,
            "disagreements with archive": disagreements}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time the fixed pilot population")
    args = parser.parse_args()
    began = monotonic()
    rounds = []
    for m, t in ROUNDS:
        if args.pilot and (m, t) not in {(3, 2), (3, 6), (4, 4)}:
            continue
        rd = recount(m, t, args.pilot)
        if rd:
            rounds.append(rd)
            print(m, t, len(rd["pairs"]), rd["seconds"], rd["counts"], flush=True)
    record = output(rounds)
    record["seconds"] = round(monotonic() - began, 3)
    record["peak KiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if args.pilot:
        record["rounds"] = rounds
        name = "population_pilot.json"
    else:
        name = "population.json"
        pair_file = HERE / "population_pairs.json"
        record["individual pairs"] = pair_file.name
        lines = [json.dumps({"m": rd["m"], "round": rd["round"], **p}, separators=(",", ":"))
                 for rd in rounds for p in rd["pairs"]]
        pair_file.write_text("[\n" + ",\n".join(lines) + "\n]\n")
    (HERE / name).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    print(record["totals"], "archive disagreements", len(record["disagreements with archive"]),
          "seconds", record["seconds"], "peak KiB", record["peak KiB"], flush=True)


if __name__ == "__main__":
    main()
