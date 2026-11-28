"""Verify the closing archive against rebuilt supports. Count copies before and after relabelling."""
from collections import Counter, defaultdict, deque
from functools import cache
import gzip
import json
from itertools import combinations
from pathlib import Path
import sys

from histories import build, members, names, pair_orbit, start_set, start_permutations

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from knotlab.knots import check_knot
from knotlab.relations import Relation


def mask(bits):
    return sum(1 << i for i in bits)


def eliminate(words):
    pivots = {}
    for word in words:
        while word:
            p = word.bit_length() - 1
            if p not in pivots:
                pivots[p] = word
                break
            word ^= pivots[p]
    return list(pivots.values())


class RoundAudit:
    def __init__(self, m, t):
        self.m, self.t = m, t
        self.rows = build(m, t)
        self.out = len(self.rows)
        self.held = list(map(mask, self.rows))
        self.loose = 0
        for row in self.held:
            self.loose ^= row
        self.start = start_set(m, t)
        self.meets = [set() for _ in range(self.out + 1)]
        holders = defaultdict(list)
        for i, row in enumerate(self.rows):
            for d in row:
                holders[d].append(i)
        links = []
        for d, ends in sorted(holders.items()):
            a, b = ends if len(ends) == 2 else (*ends, self.out)
            self.meets[a].add(b)
            self.meets[b].add(a)
            links.append((d, a, b))
        # Spanning tree from the outside. Each non-tree distinction produces
        # one independent allowed flip, including parallel loose distinctions.
        path_to = {self.out: 0}
        todo = deque([self.out])
        adjacency = defaultdict(list)
        for d, a, b in links:
            adjacency[a].append((b, d))
            adjacency[b].append((a, d))
        while todo:
            a = todo.popleft()
            for b, d in adjacency[a]:
                if b not in path_to:
                    path_to[b] = path_to[a] ^ (1 << d)
                    todo.append(b)
        assert len(path_to) == self.out + 1
        self.flips = [word for d, a, b in links if (word := path_to[a] ^ path_to[b] ^ (1 << d))]
        assert len(self.flips) == len(links) - self.out
        assert all((flip & row).bit_count() % 2 == 0 for flip in self.flips for row in self.held)
        self.label = names(m, t)
        index = {label: k for k, label in self.label.items()}
        self.pure = {k for k, q in self.label.items() if q[0] == "P" and sum(x > 0 for x in q[1]) == 1}
        self.cycles = []
        for i in range(m):
            for r in range(1, t - 1):
                def p(a):
                    return ("P", tuple(a * (j == i) for j in range(m)))
                self.cycles.append(frozenset(index[q] for q in (("E", i, r), ("E", i, r+1), p(r), p(r+1))))

    def joined(self, knots):
        if not knots:
            return False
        visited = set()
        todo = [next(iter(knots))]
        while todo:
            k = todo.pop()
            if k not in visited:
                visited.add(k)
                todo.extend((self.meets[k] & knots) - visited)
        return visited == knots

    @cache
    def cut(self, knots):
        word = 0
        for k in knots:
            word ^= self.held[k]
        return word

    def valid(self, knots, u, v, key, distance):
        c = self.cut(knots)
        available = c & self.loose if "loose" in key else c
        return bool(available & self.held[u] and available & self.held[v]
                    and c.bit_count() == distance + 1
                    and (not key.endswith(" S") or self.start.isdisjoint(knots))
                    and self.joined(knots) and self.joined(set(range(self.out + 1)) - knots))

    @cache
    def knot_test(self, cut):
        # An even constraint on the whole cut plus dimension width - 1 makes
        # the projection exactly a parity class. Forgetting any place is free.
        pivots = eliminate(flip & cut for flip in self.flips)
        return cut.bit_count() >= 3 and all(p.bit_count() % 2 == 0 for p in pivots) and len(pivots) == cut.bit_count() - 1

    def canonical_report(self, cut):
        assert self.knot_test(cut)
        span = {0}
        for p in eliminate(flip & cut for flip in self.flips):
            span.update([word ^ p for word in span])
        indices = [i for i in range(cut.bit_length()) if (cut >> i) & 1]
        variables = tuple(str(i) for i in indices)
        relation = Relation(variables, frozenset(tuple(bool(word & (1 << i)) for i in indices) for word in span))
        return check_knot(relation, variables[:-1], variables[-1]).is_knot

    def shape(self, group):
        degrees = [len(self.meets[k] & group) for k in group]
        cycles = sum(degrees)//2 - len(group) + 1
        return cycles, max(degrees, default=0) <= 2 and cycles == 0


@cache
def canonical_width_check(width):
    variables = tuple(map(str, range(width)))
    rows = frozenset(tuple(bool(word & (1 << k)) for k in range(width))
                     for word in range(1 << width) if word.bit_count() % 2 == 0)
    relation = Relation(variables, rows)
    if width <= 8:
        return check_knot(relation,variables[:-1],variables[-1]).is_knot
    return (not relation.is_empty() and not relation.is_full()
            and all(relation.project([v for v in variables if v != dropped]).is_full()
                    for dropped in variables))


def archive():
    with gzip.open(HERE.parent / "rounds.json.gz", "rt") as stream:
        return json.load(stream)


def run():
    counts, by_round, examples, canon = Counter(), {}, {}, []
    gaps = defaultdict(Counter)
    all_readings = ("B", "B S", "B loose", "B loose S")
    for stage in archive():
        m, t = stage["m"], stage["round"]
        audit = RoundAudit(m, t)
        tally = Counter()
        rows = {(p["u"], p["v"]): p for p in stage["pairs"]}
        assert set(rows) == set(combinations(members(m, t), 2)) and len(rows) == len(stage["pairs"])
        for (u, v), row in rows.items():
            pair = (u, v)
            source = pair if row.get("read") else min(pair_orbit(m, t, u, v))
            assert rows[source].get("read")
            perm = next(pi for pi in start_permutations(m, t) if {pi[source[0]], pi[source[1]]} == {u, v})
            invalid = False
            path_shapes = {}
            for key in all_readings:
                if key not in row:
                    continue
                representative = frozenset(rows[source][key + " set"])
                literal = frozenset(row[key + " set"])
                group = frozenset(perm[k] for k in representative)
                assert audit.valid(group, u, v, key, row[key]), (m,t,u,v,key)
                assert audit.knot_test(audit.cut(group))
                tally["set_readings"] += 1
                if row.get("read"):
                    tally["direct_set_readings"] += 1
                raw_available = audit.cut(literal) & (audit.loose if "loose" in key else -1)
                if not audit.valid(literal, u, v, key, row[key]):
                    assert source != pair
                    invalid = True
                    tally["invalid_raw_set_readings"] += 1
                    if "first_invalid_raw_copy" not in examples:
                        examples["first_invalid_raw_copy"] = dict(m=m, t=t, pair=pair, representative=source,
                            key=key, raw=sorted(literal), relabelled=sorted(group),
                            raw_cut_holds_u=bool(raw_available & audit.held[u]),
                            raw_cut_holds_v=bool(raw_available & audit.held[v]))
                if stage["full"]:
                    assert row[key+" plain"] == row[key]
                    tally["plain_comparisons"] += 1
                    if row[key] + 1 <= 14:
                        assert canonical_width_check(row[key]+1)
                        tally["gate_x_eligible_" + ("barred" if key.endswith(" S") else "unbarred")] += 1
                        if key+" cut is a knot" in row:
                            assert row[key+" cut is a knot"]
                            tally["archived_knot_test_records"] += 1
                if row[key]+1 <= 7 and not any((m,t,key)==tuple(a[:3]) for a in canon):
                    assert audit.canonical_report(audit.cut(group))
                    canon.append([m,t,key,u,v,row[key]+1])
                tag = " S" if key.endswith(" S") else ""
                loose = "loose" in key
                target = row["W"+tag] + 1 + (sum(row["places"]) - 4 if loose else 0)
                saving = target - row[key]
                cycles, path = audit.shape(group)
                assert cycles == row[key+" cycles"]
                path_shapes[key] = path
                if key == "B":
                    tally["held_minimiser_is_a_path"] += path
                    tally["held_minimiser_with_start_cycle_count"] += cycles == (3 if m==3 else 6)
                if cycles == 0 and not path:
                    tally["acyclic_branched_sets"] += 1
                if cycles == (3 if m == 3 else 6) and not audit.start <= group and key == "B":
                    tally["held_sets_with_start_cycle_count_without_whole_start"] += 1
                gaps[key]["all pairs in reading"] += 1
                if saving:
                    any_start = bool(audit.start & group)
                    whole_start = audit.start <= group
                    chain = any(c <= group for c in audit.cycles)
                    gaps[key]["departures"] += 1
                    if chain:
                        tally[key+" departures whose witness contains a chain cycle"] += 1
                    gaps[key]["holds any of S"] += any_start
                    gaps[key]["holds all of S"] += whole_start
                    gaps[key]["holds a chain cycle"] += chain
                    gaps[key]["holds neither any of S nor a chain cycle at m=3"] += not (any_start or (m==3 and chain))
                    gaps[key]["holds neither all of S nor a chain cycle at m=3"] += not (whole_start or (m==3 and chain))
            tally["pairs"] += 1
            tally["orbit_copies"] += source != pair
            tally["raw_pairs_with_invalid_set"] += invalid
            if "B loose" in row:
                charge = sum(row["places"])-4
                tally["both_unbarred_values_attain_path_bound"] += (row["B"] == row["W"]+1
                    and row["B loose"] == row["W"]+1+charge)
                tally["endpoint_charge_exact_unbarred"] += row["B loose"]-row["B"] == charge
            for tag in ("", " S"):
                if path_shapes.get("B"+tag) and path_shapes.get("B loose"+tag):
                    tally["both_paths" + tag] += 1
                    tally["endpoint_charge_mismatch" + tag] += (
                        row["B loose"+tag]-row["B"+tag] != sum(row["places"])-4)
        by_round[f"{m},{t}"] = dict(tally)
        counts.update(tally)
        audit.cut.cache_clear()
        audit.knot_test.cache_clear()
    result = dict(totals=counts, rounds=by_round, mechanisms_on_transported_archived_minimisers=gaps,
                  examples=examples, canonical_knot_reports=canon)
    (HERE / "certificates.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({**dict(counts),"mechanisms":gaps,"examples":examples},indent=1))


if __name__ == "__main__":
    run()
