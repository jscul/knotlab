"""Read the small not-all-equal patterns through their complete allowed states.

Run from the repository root with .venv/bin/python -B. Large archived candidates
are used only for their recorded four-member sets and changes in the meeting pattern.
"""

from collections import Counter, defaultdict, deque
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from knotlab.knots import check_knot
from knotlab.relations import Relation
from pysat.solvers import Solver


def around(center, order):
    return [(center, x, order[(i + 1) % len(order)]) for i, x in enumerate(order)]


seven = around(8, [4, 5, 10, 13, 14, 18, 12])
five = around(0, [1, 2, 3, 4, 5])
eight = around(0, list(range(1, 9)))
CONTROLS = {
    "cycle of seven and three additional knots": seven + [(3, 4, 5), (12, 18, 25), (13, 14, 15)],
    "cycle of five and two successive additional knots": five + [(1, 2, 6), (1, 6, 7)],
    "cycle of five and two additional knots on disjoint pairs": five + [(1, 2, 6), (4, 5, 9)],
    "cycle of four with all its co-knotted distinctions closed":
        around(0, [1, 2, 3, 4]) + [(1, 2, 5), (1, 4, 8), (1, 5, 6), (1, 6, 8),
                                    (2, 3, 15), (3, 4, 8), (3, 8, 18), (3, 15, 18),
                                    (6, 8, 10), (8, 10, 24), (8, 18, 24)],
    "cycle of eight and four additional knots on disjoint pairs":
        eight + [(1, 2, 9), (3, 4, 10), (5, 6, 11), (7, 8, 12)],
}


class TruthTable:
    """A bit for each complete assignment, including assignments that violate the law."""

    def __init__(self, knots):
        self.knots = tuple(sorted(tuple(sorted(t)) for t in knots))
        self.labels = tuple(sorted({x for t in self.knots for x in t}))
        total = 1 << len(self.labels)
        self.all_rows = (1 << total) - 1
        self.columns = {}
        self.rules = {}
        for i, x in enumerate(self.labels):
            block = 1 << i
            ones = ((1 << block) - 1) << block
            length = 2 * block
            while length < total:
                ones |= ones << length
                length *= 2
            self.columns[x] = (self.all_rows ^ ones, ones)
        self.states = self.all_rows
        for t in self.knots:
            a, b, c = (self.columns[x] for x in t)
            violation = (a[0] & b[0] & c[0]) | (a[1] & b[1] & c[1])
            self.rules[t] = self.all_rows ^ violation
            self.states &= self.rules[t]
        assert self.states

    def extensions(self, visible, bits):
        rows = self.all_rows
        for x, value in zip(visible, bits, strict=True):
            rows &= self.columns[x][value]
        return rows

    def projection(self, visible):
        return [values for values in product((0, 1), repeat=len(visible))
                if self.states & self.extensions(visible, values)]

    def free(self, visible):
        groups = [self.states]
        for x in visible:
            zero, one = self.columns[x]
            split = []
            for group in groups:
                a, b = group & zero, group & one
                if not a or not b:
                    return False
                split.extend((a, b))
            groups = split
        return True

    def bonds(self):
        # A nonfree immediate subset rules out K2 and every larger superset.
        # All other subsets actually have their projections read.
        free = {()}
        bonds = []
        for width in range(1, len(self.labels) + 1):
            for members in combinations(self.labels, width):
                if not all(part in free for part in combinations(members, width - 1)):
                    continue
                if self.free(members):
                    free.add(members)
                else:
                    bonds.append(members)
        return bonds

    def certificate(self, visible):
        allowed = self.projection(visible)
        names = tuple(map(str, visible))
        report = check_knot(Relation(names, frozenset(allowed)), names[:-1], names[-1])
        return {
            "distinctions in pattern order": visible,
            "projected states allowed": len(allowed),
            "excluded patterns": ["".join(map(str, row)) for row in product((0, 1), repeat=len(visible))
                                  if row not in allowed],
            "allowed after forgetting each in order": [
                len({row[:i] + row[i + 1:] for row in allowed}) for i in range(len(visible))],
            "canonical K1 K2 K3": [report.binding, report.loss_on_erasure, report.coexistence],
        }


def graph(pairs):
    neighbours = defaultdict(set)
    for x, y in pairs:
        neighbours[x].add(y)
        neighbours[y].add(x)
    return neighbours


def walk(neighbours, first):
    steps = {first: 0}
    todo = deque([first])
    while todo:
        x = todo.popleft()
        for y in neighbours[x]:
            if y not in steps:
                steps[y] = 1 + steps[x]
                todo.append(y)
    return steps


def co_knotted(knots):
    return graph(p for t in knots for p in combinations(t, 2))


def closed_counts(knots):
    at = defaultdict(list)
    for t in knots:
        for x in t:
            at[x].append(tuple(y for y in t if y != x))
    closed = {}
    for x, pairs in at.items():
        others = graph(pairs)
        if all(len(n) == 2 for n in others.values()) and len(walk(others, next(iter(others)))) == len(others):
            closed[x] = len(pairs)
    return closed


def legal_addition(knots, proposed):
    if len(set(proposed)) < 3 or proposed in knots:
        return False
    counts = Counter(p for t in knots for p in combinations(t, 2))
    sizes = [counts[p] for p in combinations(proposed, 2)]
    if 1 not in sizes or max(sizes) >= 2:
        return False
    for x in proposed:
        pairs = [tuple(y for y in t if y != x) for t in (*knots, proposed) if x in t]
        neighbours = graph(pairs)
        if max(map(len, neighbours.values())) > 2 or len(walk(neighbours, next(iter(neighbours)))) != len(neighbours):
            return False
    return True


def pair_summary(table, bonds):
    neighbours = co_knotted(table.knots)
    by_pair = defaultdict(list)
    for members in bonds:
        for pair in combinations(members, 2):
            by_pair[pair].append(members)
    by_steps = {}
    for a in table.labels:
        steps = walk(neighbours, a)
        for b in table.labels:
            if a >= b:
                continue
            d = steps[b]
            row = by_steps.setdefault(d, {"pairs": 0, "short": 0, "equal": 0, "excess": 0,
                                          "unbonded": 0, "shortcuts": [], "first excess or unbonded": None})
            row["pairs"] += 1
            found = by_pair[a, b]
            least = len(found[0]) - 1 if found else None
            if least is None:
                category = "unbonded"
            elif least < d + 1:
                category = "short"
            elif least == d + 1:
                category = "equal"
            else:
                category = "excess"
            row[category] += 1
            if category == "short":
                row["shortcuts"].append({"pair": (a, b), "bond distance": least,
                                         "all least bonds": [s for s in found if len(s) == least + 1]})
            if category in ("excess", "unbonded") and row["first excess or unbonded"] is None:
                row["first excess or unbonded"] = {"pair": (a, b), "bond distance": least,
                                                    "least bond": found[0] if found else None}
    return by_steps


def analyse_control(knots):
    table = TruthTable(knots)
    bonds = table.bonds()
    faithful = sorted(t for t in bonds if len(t) <= 3) == list(table.knots)
    four_sets = list(combinations(table.labels, 4))
    by_triples = {q for q in four_sets if not table.free(q) and not any(
        t in table.rules for t in combinations(q, 3))}
    by_K = {b for b in bonds if len(b) == 4}
    pair_counts = pair_summary(table, bonds)
    for row in pair_counts.values():
        for shortcut in row["shortcuts"]:
            shortcut["first least bond certificate"] = table.certificate(shortcut["all least bonds"][0])
    return {
        "knots": table.knots, "distinctions": len(table.labels),
        "complete assignments": 1 << len(table.labels), "allowed states": table.states.bit_count(),
        "faithful": faithful, "closed distinction and its knot count": closed_counts(table.knots),
        "bonds by size": dict(Counter(map(len, bonds))), "all pairs by steps": pair_counts,
        "four-set test using declared triples": {
            "sets examined": len(four_sets), "bonds under K1-K3": len(by_K),
            "disagreements": sorted(by_triples.symmetric_difference(by_K))},
    }


def ten_knot_certificate(knots):
    table = TruthTable(knots)
    visible = (3, 15, 8, 10, 25)
    c = table.certificate(visible)
    bonds = table.bonds()
    containing_pair = [s for s in bonds if {3, 15} <= set(s)]
    c["candidate sets through the pair by size through five"] = {
        k: sum(1 for q in combinations(table.labels, k) if {3, 15} <= set(q)) for k in (2, 3, 4, 5)}
    c["all bonds through the pair by size"] = dict(Counter(map(len, containing_pair)))
    c["all least bonds through the pair"] = [s for s in containing_pair if len(s) == len(containing_pair[0])]
    c["a shortest sequence of co-knotted distinctions"] = [3, 4, 8, 13, 15]
    neighbours = co_knotted(table.knots)
    assert walk(neighbours, 3)[15] == 4 and all(
        y in neighbours[x] for x, y in zip(c["a shortest sequence of co-knotted distinctions"],
                                          c["a shortest sequence of co-knotted distinctions"][1:]))

    # Enumerate all subsets, disregarding deletion order, for each excluded pattern.
    subset_rows = [table.all_rows]
    for t in table.knots:
        subset_rows += [rows & table.rules[t] for rows in subset_rows]
    cores = {}
    for pattern in c["excluded patterns"]:
        fixed = table.extensions(visible, map(int, pattern))
        minimal = []
        for mask, rows in enumerate(subset_rows):
            if rows & fixed:
                continue
            indices = [i for i in range(len(table.knots)) if mask & (1 << i)]
            if all(subset_rows[mask ^ (1 << i)] & fixed for i in indices):
                minimal.append([table.knots[i] for i in indices])
        cores[pattern] = minimal
    c["all minimal cores for each excluded pattern"] = cores

    meeting_pairs = Counter(p for t in table.knots for p in combinations(t, 2))
    selvage = graph(p for p, n in meeting_pairs.items() if n == 1)
    assert all(len(n) == 2 for n in selvage.values()) and len(walk(selvage, 3)) == len(selvage)
    links = {}
    for x in table.labels:
        others = graph(tuple(y for y in t if y != x) for t in table.knots if x in t)
        degrees = sorted(map(len, others.values()))
        assert len(walk(others, next(iter(others)))) == len(others)
        if degrees == [2] * len(degrees):
            kind = "cycle"
        else:
            assert degrees == [1, 1] + [2] * (len(degrees) - 2)
            kind = "path"
        links[x] = [kind, sum(degrees) // 2]
    cliques3 = [t for t in combinations(table.labels, 3) if all(p in meeting_pairs for p in combinations(t, 2))]
    cliques4 = [t for t in combinations(table.labels, 4) if all(p in meeting_pairs for p in combinations(t, 2))]
    remaining = list(table.knots)
    removals = []
    for x in (3, 15, 25):
        (only,) = [t for t in remaining if x in t]
        remaining.remove(only)
        removals.append({"distinction in just one knot": x, "knot removed": only})
    assert all(8 in t for t in remaining) and len(remaining) == 7
    c["membership in the lower-bound class"] = {
        "distinctions, co-knotted pairs, knots": [len(table.labels), len(meeting_pairs), len(table.knots)],
        "Euler count": len(table.labels) - len(meeting_pairs) + len(table.knots),
        "number of connected selvage cycles": 1, "selvage distinctions": sorted(selvage),
        "knots around each distinction in order or cycle": links,
        "pairwise co-knotted triples missing from the knots": sorted(set(cliques3) - set(table.knots)),
        "pairwise co-knotted sets of four": cliques4,
        "knots at each pair by count": dict(Counter(meeting_pairs.values())),
        "removals preserving contractibility": removals,
        "remaining seven knots have common distinction": 8,
        "class certificate": ("Each removal retracts onto the pair opposite its one-knot distinction. "
                              "The remainder is a cone. Every clique is filled. All distinction links "
                              "are paths or one cycle of seven, and pair links are discrete. This is a "
                              "finite example in the literature's systolic class."),
    }
    assert set(cliques3) == set(table.knots) and not cliques4
    return c


def previous_projection(knots, members):
    clauses = []
    for t in knots:
        clause = [x + 1 for x in t]
        clauses.extend([clause, [-x for x in clause]])
    with Solver(bootstrap_with=clauses) as solver:
        return sum(solver.solve(assumptions=[x + 1 if bit else -x - 1 for x, bit in zip(members, bits)])
                   for bits in product((0, 1), repeat=len(members)))


def all_next_knots(knots):
    table = TruthTable(knots)
    bonds = table.bonds()
    neighbours = co_knotted(table.knots)
    pair_witnesses = []
    for a, b in combinations(table.labels, 2):
        bond = next((q for q in bonds if a in q and b in q), None)
        pair_witnesses.append({"pair": (a, b), "steps apart": walk(neighbours, a)[b],
                               "least bond": bond, "bond distance": len(bond) - 1 if bond else None})
    fresh = max(table.labels) + 1
    counts = Counter(p for t in table.knots for p in combinations(t, 2))
    pairs = sorted(p for p, n in counts.items() if n == 1)
    offers = [tuple(sorted((*p, z))) for p in pairs for z in (*table.labels, fresh)]
    legal = []
    for t in sorted(set(offers)):
        if not legal_addition(table.knots, t):
            continue
        candidate = TruthTable((*table.knots, t))
        bonds = candidate.bonds()
        faithful = {b for b in bonds if len(b) <= 3} == set(candidate.knots)
        row = {"knot": t, "allowed states": candidate.states.bit_count(), "faithful": faithful}
        if faithful:
            readings = pair_summary(candidate, bonds)
            short = readings.get(3, {}).get("shortcuts", [])
            row["three-step shortcuts"] = [s["pair"] for s in short]
            row["first witnessing bond"] = candidate.certificate(short[0]["all least bonds"][0]) if short else None
        else:
            row["unlisted bonds of at most three members"] = sorted(
                set(b for b in bonds if len(b) <= 3) - set(candidate.knots))
        legal.append(row)
    return {
        "base": analyse_control(knots), "a least bond for every pair": pair_witnesses,
        "pairs on which to offer a knot": pairs, "fresh distinction": fresh,
        "offers including repeated offers": len(offers), "distinct sorted offers including degeneracies": len(set(offers)),
        "distinct offers with three different distinctions": sum(len(set(t)) == 3 for t in set(offers)),
        "distinct legal proposals": legal, "admitted": [r["knot"] for r in legal if r["faithful"] and not r["three-step shortcuts"]],
    }


def controls_on_the_hand_arguments():
    # A nonfaithful pattern's undeclared ternary bond invalidates a syntax-only reading.
    outside = TruthTable([(0, 1, 2), (0, 1, 3), (2, 3, 4)])
    # Adding a declared triple inside a previous four-bond destroys K2.
    before = TruthTable(five + [(1, 2, 6), (1, 6, 7)])
    new = (2, 3, 6)
    members = (2, 3, 5, 6)
    after = TruthTable((*before.knots, new))
    submitted = []
    six_prefixes = []
    for t in around(0, list(range(1, 7))):
        t = tuple(sorted(t))
        legal = not submitted or legal_addition(submitted, t)
        submitted.append(t)
        prefix = TruthTable(submitted)
        closed = closed_counts(prefix.knots)
        incident = Counter(x for knot in submitted for x in knot)
        open_maximum = max(d for x, d in incident.items() if x not in closed)
        faithful = set(b for b in prefix.bonds() if len(b) <= 3) == set(prefix.knots)
        assert legal and faithful and open_maximum <= 5 and all(n == 6 for n in closed.values())
        six_prefixes.append({"added": t, "faithful": faithful, "largest count on the selvage": open_maximum,
                             "closed distinctions and counts": closed})
    return {
        "faithfulness matters in hand item one": {
            "knots": outside.knots, "unlisted triple": outside.certificate((0, 1, 4)),
            "steps apart for 0 and 4": walk(co_knotted(outside.knots), 0)[4]},
        "hand item three, erasure under an added knot": {
            "before": before.knots, "proposal": new, "legal": legal_addition(before.knots, new),
            "faithful before and after": [set(b for b in table.bonds() if len(b) <= 3) == set(table.knots)
                                          for table in (before, after)],
            "before relation": before.certificate(members), "after relation": after.certificate(members),
            "scope": ("This establishes failure of unconditional bond persistence. It does not instantiate "
                      "a four-to-three change of the selected pair. For a faithful candidate, an old "
                      "four-bond remains a bond exactly when the new knot is not contained in it.")},
        "hand item five, indirect exclusion of large closings": {
            "alternative rule": ("Refuse closings below six and any proposal that would leave a distinction on the "
                                 "selvage incident to six or more knots. From a single knot the open counts stay "
                                 "at most five. A proposed closure increases such a count by one, so a closure "
                                 "above six never needs a direct refusal. All possible closed counts are six."),
            "one legal faithful growth of a cycle of six under this alternative": six_prefixes,
            "scope": "This is a counterexample to the general logical necessity of direct refusal, outside the measured ruler."}}


def extra_knots_on_one_cycle():
    # One possible reading of the pre-freeze hand examples: choose distinct original
    # pairs of the cycle; on each chosen pair put one knot with its own new distinction.
    records = {}
    for n in (7, 8):
        cache = {}
        count = {k: Counter() for k in range(6)}
        for k in range(6):
            for held in combinations(range(n), k):
                key = min(tuple(sorted((shift + sign * i) % n for i in held))
                          for shift in range(n) for sign in (-1, 1))
                if key not in cache:
                    knots = around(0, list(range(1, n + 1))) + [
                        (i + 1, (i + 1) % n + 1, n + i + 1) for i in key]
                    table = TruthTable(knots)
                    bonds = table.bonds()
                    by_steps = pair_summary(table, bonds)
                    cache[key] = (set(b for b in bonds if len(b) <= 3) == set(table.knots),
                                  {d: (r["short"], r["excess"], r["unbonded"]) for d, r in by_steps.items()})
                faithful, readings = cache[key]
                shorts, excesses, unbonded = map(sum, zip(*readings.values()))
                count[k].update({"placements": 1, "faithful": int(faithful),
                                 "placements with every pair at steps plus one": int(shorts + excesses + unbonded == 0),
                                 "placements with a four-step shortcut": int(readings.get(4, (0,))[0] > 0),
                                 "four-step shortcuts": readings.get(4, (0,))[0], "shortcuts at other steps": shorts - readings.get(4, (0,))[0],
                                 "pairs with excess": excesses, "unbonded pairs": unbonded})
        records[n] = {"placements up to rotations and reversals": len(cache), "by number of additional knots": count}
    return {
        "class and weighting": ("One vote per subset of at most five original co-knotted pairs on the given cycle. "
                                "Each chosen pair gets one knot with its own fresh distinction. The truth table is "
                                "reused only for rotations and reversals. The unlisted pre-freeze placements need "
                                "not coincide with this explicit class."), "cycles": records}


def older_archive_witnesses():
    census = (HERE.parents[2] / "artifacts/GROW-COUNT-20261111-001A" /
              "GROW-COUNT-20261111-001A-E001_count_from_growth/census.json")
    with census.open() as f:
        matches = [r for r in json.load(f)["runs"] if r["rule"] == "disc" and r["law"].upper() == "NAE"
                   and r["bias"] == 0.3 and r["seed"] == 3]
    (base,) = matches
    full = sorted(tuple(sorted(t)) for t in base["T"])
    neighbours = co_knotted(full)
    closed = closed_counts(full)
    witness_knots = next(iter(CONTROLS.values()))
    witness_ring = [4, 5, 10, 13, 14, 18, 12]
    embeddings = {}
    for center, n in closed.items():
        if n != 7:
            continue
        at = graph(tuple(x for x in t if x != center) for t in full if center in t)
        order = [min(at), min(at[min(at)])]
        while len(order) < n:
            (x,) = at[order[-1]] - {order[-2]}
            order.append(x)
        for i in range(n):
            for sign in (-1, 1):
                moved = [order[(i + k * sign) % n] for k in range(n)]
                tips = []
                for j in (0, 3, 5):
                    u, v = moved[j], moved[(j + 1) % n]
                    tips.append([x for t in full if u in t and v in t for x in t if x != center and x not in moved])
                if any(len(options) != 1 for options in tips):
                    continue
                ends = [options[0] for options in tips]
                if len(set(ends)) != 3:
                    continue
                mapping = {8: center, **dict(zip(witness_ring, moved)), **dict(zip((3, 15, 25), ends))}
                image = sorted(tuple(sorted(mapping[x] for x in t)) for t in witness_knots)
                induced = [t for t in full if set(t).issubset(mapping.values())]
                if image != induced:
                    continue
                pair = tuple(sorted(mapping[x] for x in (3, 15)))
                members = tuple(sorted(mapping[x] for x in (3, 15, 8, 10, 25)))
                embeddings[(pair, members)] = image

    records = []
    for (pair, members), knots in sorted(embeddings.items()):
        # Read every pattern by satisfiability in the full 78-distinction base.
        def allowed(rules, bits):
            fixed = [x + 1 if b else -(x + 1) for x, b in zip(members, bits)]
            clauses = [list(sign * (x + 1) for x in t) for t in rules for sign in (1, -1)]
            with Solver(bootstrap_with=clauses) as solver:
                return solver.solve(assumptions=fixed)

        patterns = list(product((0, 1), repeat=len(members)))
        rows = frozenset(p for p in patterns if allowed(full, p))
        absent = [p for p in patterns if p not in rows]
        erasures = [len({p[:i] + p[i + 1:] for p in rows}) for i in range(len(members))]
        names = tuple(map(str, members))
        is_bond = check_knot(Relation(names, rows), names[:-1], names[-1]).is_knot
        # Rebuild the first excluded pattern's archived ascending-deletion core.
        core = full.copy()
        for t in full:
            trial = [q for q in core if q != t]
            if not allowed(trial, absent[0]):
                core = trial
        at = Counter(x for t in core for x in t)
        records.append({"pair": pair, "steps apart": walk(neighbours, pair[0])[pair[1]],
                        "distinctions in pattern order": members, "induced ten knots": knots,
                        "full-base projected states allowed": len(rows), "all erasure counts": erasures,
                        "canonical bond": is_bond, "excluded patterns": ["".join(map(str, p)) for p in absent],
                        "first-pattern ascending-deletion core": core,
                        "core lies in the ten knots": set(core).issubset(knots),
                        "closed distinctions used by the core and their ambient counts":
                            {x: d for x, d in closed.items() if at[x] >= 2}})
    return {"scope": ("All induced copies of the specified ten knots around a cycle of seven in the older archive's "
                      "disc-rule growth at bias 0.3, seed 3. Other four-step shortcuts on this full base were not enumerated."),
            "full-base distinctions and knots": [len(neighbours), len(full)], "witnesses": records}


def archive_evidence():
    with gzip.open(STUDY / "results.json.gz", "rt") as f:
        results = json.load(f)
    steps_before = Counter()
    first_sizes = Counter()
    previous_counts = Counter()
    refused_large_counts = Counter()
    recorded_core_with_proposal = 0
    four_to_three = []
    indirect = []
    matched_four = 0
    nine = None
    for run in results:
        kept, free = run["kept ruler"], run["free growth"]
        if len(kept["T"]) == 4 and kept["T"] == free["T"]:
            matched_four += 1
        if (run["bias"], run["seed"]) == (0.9, 9):
            assert len(kept["T"]) == 9 and kept["unused distinction labels"] == 0
            nine = all_next_knots(kept["T"])
        for mode in ("kept ruler", "free growth"):
            reading = run[mode + " read"]
            if reading:
                first_sizes.update(len(q["bond"]) for q in reading["by steps"]["4"]["shortcuts"])
        direct_above_six = closings = 0
        for e, c in zip(kept["ruler refusals"], run["refusal cores"], strict=True):
            t, with_knot, f = e["knot"], e["candidate"], e["shortcut"]
            assert t in with_knot and f == c["bond"]
            before = [k for k in with_knot if k != t]
            neighbours = co_knotted(before)
            d = walk(neighbours, f[0]).get(f[1]) if f[0] in neighbours else None
            if d is None:
                assert f[0] not in neighbours or f[1] not in neighbours
            assert walk(co_knotted(with_knot), f[0])[f[1]] == 3
            steps_before["new distinction" if d is None else str(d)] += 1
            count = previous_projection(before, f)
            previous_counts[count] += 1
            recorded_core_with_proposal += int(t in c["core"])
            old_closed, new_closed = closed_counts(before), closed_counts(with_knot)
            large = [v for x, v in new_closed.items() if x not in old_closed and v > 6]
            refused_large_counts.update(large)
            direct_above_six += len(large)
            closings += int(bool(new_closed.keys() - old_closed.keys()))
            if d == 4:
                four_to_three.append((len(before), run["bias"], run["seed"], before, t, f))
        old = Counter(closed_counts(free["T"]).values())
        kept_counts = Counter(closed_counts(kept["T"]).values())
        if sum(n for d, n in old.items() if d > 6) > sum(n for d, n in kept_counts.items() if d > 6):
            if direct_above_six == 0:
                indirect.append({"bias": run["bias"], "seed": run["seed"], "free counts": old,
                                 "kept counts": kept_counts, "ruler refusals": len(kept["ruler refusals"]),
                                 "direct refusals of closings above six": direct_above_six,
                                 "refusals closing anything": closings})
    _, bias, seed, before, t, members = min(four_to_three)
    previous, candidate = TruthTable(before), TruthTable(before + [t])
    return {
        "matched four-knot endings among forty paired runs": matched_four,
        "nine-knot ending at closing bias 0.9, seed 9": nine,
        "recorded first four-step bonds by size": first_sizes,
        "steps apart for the selected refusal pair before the proposal": steps_before,
        "before-proposal projection sizes for all recorded refusal bonds": previous_counts,
        "recorded refusal cores containing the proposal": recorded_core_with_proposal,
        "directly refused closings above six by count": refused_large_counts,
        "smallest four-to-three refusal checked over complete assignments":
            {"bias": bias, "seed": seed, "before": previous.knots, "proposal": t,
             "complete assignments": 1 << len(previous.labels), "allowed before": previous.states.bit_count(),
             "allowed after": candidate.states.bit_count(), "before relation": previous.certificate(members),
             "after relation": candidate.certificate(members)},
        "fewer final cycles above six with no direct refusal of such closings": indirect,
    }


def main():
    controls = {name: analyse_control(knots) for name, knots in CONTROLS.items()}
    with (STUDY / "summary.json").open() as f:
        recorded = json.load(f)["gate (vi) patterns"]
    prefixes = ("a cycle of seven with three knots", "the short-cause referee's seven knots",
                "a cycle of five with knots on two", "the reviewer's fifteen knots", "a cycle of eight with four knots")
    for result, prefix in zip(controls.values(), prefixes, strict=True):
        (original,) = [r for name, r in recorded.items() if name.startswith(prefix)]
        for d, word in ((3, "three"), (4, "four")):
            ours = [list(q["pair"]) for q in result["all pairs by steps"].get(d, {}).get("shortcuts", [])]
            assert original[word + "-step shortcuts (reader, truth table)"] == [ours, ours]
        assert result["faithful"] and original["faithful"] and not result["four-set test using declared triples"]["disagreements"]
        result["matches both archived pair lists at three and four steps"] = True
    four = list(combinations(range(4), 3))
    prefixes = []
    for k in range(1, 5):
        for subset in combinations(four, k):
            table = TruthTable(subset)
            neighbours = co_knotted(table.knots)
            diameter = max(max(walk(neighbours, x).values()) for x in table.labels)
            assert diameter < 3
            prefixes.append({"knots": subset, "allowed states": table.states.bit_count(), "maximum steps apart": diameter})
    output = {"scope": "Every allowed and excluded complete assignment on the distinctions used by each hand pattern.",
              "weighting": "Each unordered pair once per pattern. Each refusal once, including repeated proposals.",
              "five gates": controls, "ten-knot witness": ten_knot_certificate(next(iter(CONTROLS.values()))),
              "four-knot closed control and every nonempty subset": prefixes,
              "controls for the scope of hand arguments": controls_on_the_hand_arguments(),
              "additional knots on cycles of seven and eight": extra_knots_on_one_cycle(),
              "two ten-knot witnesses on an older archive base": older_archive_witnesses(),
              "hand items on archived candidates": archive_evidence()}
    (HERE / "truth_audit.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
