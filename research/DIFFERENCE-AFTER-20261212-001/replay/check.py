"""Independent matched physical replay for the two-report preference."""

import argparse
import importlib.util
import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path

import networkx as nx


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PRIOR = load("unannounced_physical_replay", RESEARCH / "UNANNOUNCED-BIRTH-20261212-001/replay/check.py")
PHYS = PRIOR.PRIOR


class Inside(PHYS.Incidence):
    """The unique six-name row is retained as a six in the symmetry test."""

    def __init__(self, rows):
        self.rows = sorted(tuple(sorted(r)) for r in rows)
        self.size = len(self.rows)
        assert sorted(map(len, self.rows)) == [6] + [8] * (self.size - 1)
        assert all(len(r) == len(set(r)) for r in self.rows)
        owners = defaultdict(list)
        for i, row in enumerate(self.rows):
            for n in row:
                owners[n].append(i)
        self.pools = defaultdict(list)
        self.visible = {}
        for n, where in sorted(owners.items()):
            assert len(where) in (1, 2)
            self.pools[tuple(where)].append(n)
            if len(where) == 1:
                self.visible[n] = where[0]
        self.adj = tuple(tuple(len(self.pools.get(tuple(sorted((i, j))), ())) if i != j else 0
                               for j in range(self.size)) for i in range(self.size))
        self.graph = nx.Graph()
        self.graph.add_nodes_from((i, {"loose": len(self.pools.get((i,), ())), "arity": len(self.rows[i])})
                                  for i in range(self.size))
        self.graph.add_edges_from((i, j, {"multiplicity": self.adj[i][j]}) for i, j in combinations(range(self.size), 2)
                                  if self.adj[i][j])
        self.original = set(map(frozenset, self.rows))


class Matched:
    def __init__(self, tapes, Q):
        self.tapes = tapes
        self.Q = tuple(Q)

    @classmethod
    def start(cls):
        arms, (_, group) = PHYS.union_initial()
        for t in arms:
            PHYS.raw_agreement(t)
        return cls(tuple(PRIOR.Tape.copy_of(t) for t in arms), group)

    @property
    def rows(self):
        a, b = [t.roster[7:] for t in self.tapes]
        assert a == b
        return (self.Q, *a)

    @property
    def inner_live(self):
        count = Counter(n for row in self.rows for n in row)
        return {n for n, k in count.items() if k == 1}

    def live(self, holder):
        return tuple(sorted(set(self.rows[holder]) & self.inner_live))

    def copy(self):
        return Matched(tuple(t.copy() for t in self.tapes), self.Q)

    def options(self, u, v):
        return set(combinations(self.live(u), 2)) if u == v else {
            tuple(sorted(pair)) for pair in product(self.live(u), self.live(v))}

    def write(self, pair, label):
        assert set(pair) <= self.inner_live
        a, b = [t.write(pair, label) for t in self.tapes]
        assert a == b and self.tapes[0].live == self.tapes[1].live
        return len(self.rows) - 1

    def trial(self, pair):
        assert set(pair) <= self.inner_live
        return [t.trial(pair) for t in self.tapes]

    def offers(self, pair):
        return [PRIOR.legal_pair(t, pair) for t in self.tapes]


def comp_key(groups):
    return tuple(sorted(tuple(sorted(g)) for g in groups))


class Audit:
    def __init__(self, reader):
        self.read = reader.read
        self.stats = Counter()

    def decision(self, matched, sites=(), comparisons=()):
        sites = tuple(sites)
        options = set().union(*(matched.options(*p) for p in sites))
        expected = {"offers": options, "comparisons": {comp_key(c) for c in comparisons}}
        data = [tuple(reversed(row)) for row in reversed(matched.rows)]
        result = self.read(data)
        assert result == expected, (len(matched.rows), sites, expected, result)
        self.stats["reader_snapshots"] += 1
        rng = random.Random(63171 + self.stats["reader_snapshots"])
        names = sorted({n for row in data for n in row})
        codec = dict(zip(names, rng.sample(range(50000, 65000), len(names))))
        shuffled = [[codec[n] for n in row] for row in data]
        rng.shuffle(shuffled)
        for row in shuffled:
            rng.shuffle(row)
        renamed = self.read(shuffled)
        assert renamed["offers"] == {tuple(sorted(codec[n] for n in p)) for p in options}
        assert renamed["comparisons"] == {comp_key(tuple(tuple(codec[n] for n in group) for group in c))
                                          for c in comparisons}
        self.stats["independent_reader_recodings"] += 1
        for a, b in sites:
            same_holders = matched.options(a, b)
            assert matched.offers(min(same_holders)) == [True, True]
            # All names in one such pool occur exactly once in both physical
            # systems. Their permutations extend by fixing the exteriors.
            assert all((set(p) <= set(matched.live(a)) if a == b else
                        len(set(p) & set(matched.live(a))) == len(set(p) & set(matched.live(b))) == 1)
                       for p in same_holders)
            self.stats["concrete_names_covered_by_transport"] += len(same_holders)
        return options

    def report(self, matched, w, v):
        a, b = matched.live(w), matched.live(v)
        assert w + 1 == v == len(matched.rows) - 1 and len(a) == len(b) == 6
        assert [matched.offers(pair) for pair in product(a, b)] == [[False, True]] * 36
        assert matched.trial((a[0], b[0])) == [[False, True, True], [True, True, True]]
        self.stats["cross_pairs_tested_in_both_histories"] += 36
        return a, b


def parity_reading(matched, carrier):
    g = matched.live(carrier)
    assert len(g) == 6
    data = []
    for tape, expected in zip(matched.tapes, ((0,), (0, 1))):
        d = PHYS.Diagram()
        physical = tape.dd.copy_to(tape.allowed, d)
        missing = d.negate(physical)
        parities = tuple(p for p in (0, 1) if d.both(missing, d.parity(g, p)))
        assert parities == expected
        assert all(PHYS.WRITER.fixed(d, physical, dict(zip(g, w))) for w in product((0, 1), repeat=6))
        data.append(parities)
    return {"carrier": g, "missing_parities": data, "full_physical_projection": [64, 64]}


def take(matched, a, b, label, trace):
    pair = min(matched.options(a, b))
    trace.append(pair)
    return matched.write(pair, label)


def ordinary_prefixes(audit):
    matched = Matched.start()
    slots = ((0, 0), (0, 1), (0, 1), (0, 0))
    records, choices = [], []
    for a, b in slots:
        records.append(matched.copy())
        upcoming = audit.decision(matched, [(a, b)])
        choices.append(upcoming)
        matched.write(min(upcoming), "ordinary write")
    records.append(matched)
    return records, choices


def compare_graphs(a, b):
    return nx.is_isomorphic(a.graph, b.graph, node_match=lambda x, y: x == y, edge_match=lambda x, y: x == y)


def interruption_classes(at, later, choice, slot):
    internal = Inside(at.rows)
    group = internal.automorphisms()
    chrono = {frozenset(row): i for i, row in enumerate(at.rows)}
    observed_to_chrono = [chrono[frozenset(row)] for row in internal.rows]
    cases = []
    for owners, concrete in internal.patterns(group):
        sample = min(concrete)
        verdicts = at.trial(sample)
        expected = [v[0] for v in verdicts]
        assert all(v[1:] == [True, True] for v in verdicts)
        assert all(at.offers(p) == expected for p in concrete)
        mimic = sample in choice
        assert concrete <= choice or not concrete & choice
        # A structural map on internal names extends by fixing all exterior
        # names, since the six-place root is the uniquely distinguished row.
        assert all(m[observed_to_chrono.index(0)] == observed_to_chrono.index(0) for m in group)
        if all(expected):
            new = PHYS.fresh_from(at.tapes[0].last, 0)
            assert compare_graphs(Inside((*at.rows, (*sample, *new))), Inside(later.rows)) == mimic
            for pair in concrete:
                renaming = internal.map_pair(sample, pair, group) | dict(zip(new, new))
                assert frozenset(renaming[n] for n in (*sample, *new)) == frozenset((*pair, *new))
        hosts = tuple(sorted(observed_to_chrono[i] for i in internal.owner_pair(sample)))
        cases.append({"slot": slot + 1, "representative_pair": sample, "suppliers": hosts,
                      "jointly_legal": all(expected), "trial_K1_K2_K3": verdicts,
                      "ordinary_mimic": mimic, "concrete_pairs": len(concrete), "distinct_supplier_pairs": len(owners)})
    assert sum(c["ordinary_mimic"] for c in cases) == 1
    n = len(at.inner_live)
    assert sum(c["concrete_pairs"] for c in cases) == n * (n - 1) // 2
    return cases


def lineage(rows):
    first, above = {}, []
    for i, row in enumerate(rows):
        parents = [first[n] for n in row if n in first]
        assert len(parents) == (2 if i else 0)
        above.append(set(parents) | set().union(*(above[a] for a in parents)))
        for n in row:
            first.setdefault(n, i)
    return above


def known_orders(at, root):
    """Match the Q4-double and Q3-double descriptions with fixed physical names."""
    assert len(at.rows) == 4
    outcomes = []
    for order in permutations(at.rows[1:]):
        before = set(root.inner_live)
        for row in order:
            if not set(row[:2]) <= before:
                break
            before = (before - set(row[:2])) | set(row[2:])
        else:
            for seed, final in zip(root.tapes, at.tapes):
                d, ans = PRIOR.RECOVERY.reordered_trial(seed, order)
                assert ans == final.dd.copy_to(final.allowed, d)
            outcomes.append([list(row[:2]) for row in order])
    assert len(outcomes) == 3
    return outcomes


def renewal(at, P, audit, ending, trace):
    # If the previous report already provided its next offer, that offer is
    # checked once at the reporting boundary rather than read twice.
    if ending == 0:
        audit.decision(at, [(P, P)])
    U = take(at, P, P, "renewing double", trace)
    audit.decision(at, [(P, U)])
    T = take(at, P, U, "first renewing cross", trace)
    audit.decision(at, [(P, T)])
    W = take(at, P, T, "second renewing cross", trace)
    audit.decision(at, [(P, P)])
    V = take(at, P, P, "renewing last pair", trace)
    comparison = audit.report(at, W, V)
    audit.decision(at, [(V, V)] if ending == 0 else (), [comparison])
    return W, V, {"internal_birth_count": len(at.rows) - 1, "compared_births": [W, V],
                  "compared_groups": comparison, "crosses_in_two_histories": [0, 36]}


def two_reports(at, P, trace, audit, H, hidden):
    conditions = [parity_reading(at, P)]
    W, V, first = renewal(at, P, audit, 0, trace)
    conditions.append(parity_reading(at, V))
    W2, V2, second = renewal(at, V, audit, 1, trace)
    conditions.append(parity_reading(at, V2))
    ancestors = lineage(at.rows)
    taken_after_first = at.rows[V + 1][:2]
    assert set(taken_after_first) <= set(at.rows[V][2:])
    assert len({W, V, W2, V2}) == 4 and V in ancestors[W2] and V in ancestors[V2]
    # Every compatible extra birth is among the first four allowed slots.
    # The strict inequalities cover even more placements than the compatible ones.
    assert W > 4 and V2 <= 15 and (H is None or W > H)
    return {"inputs_after_interruption_or_ordinary_prefix": trace, "first": first, "second": second,
            "actual_H_birth_if_present": H, "further_births": V2 - (H or 0),
            "all_first_four_extra_positions_older_than_both_reports": True,
            "first_report_names_used_to_begin_second_renewal": taken_after_first,
            "both_final_groups_descend_from_first_report_output": V,
            "unmarked_order_witnesses": hidden, "parity_at_each_carrier": conditions}


def off_prefix(at, root, case, audit):
    slot = case["slot"]
    H = len(at.rows) - 1
    assert slot == H
    pair = case["suppliers"]
    if pair == (0, 0) and slot == 2:
        audit.decision(at, [(0, 1), (0, H)])
        results = []
        for used in (1, H):
            branch = at.copy()
            trace = []
            take(branch, 0, used, "make one root cross after two doubles", trace)
            other = H if used == 1 else 1
            results.append(two_reports(branch, other, trace, audit, H, known_orders(branch, root)))
        return results
    if pair == (0, 0) and slot == 3:
        return [two_reports(at, H, [], audit, H, known_orders(at, root))]
    trace = []
    while len(at.live(0)) > 2:
        audit.decision(at, [(0, 1)])
        take(at, 0, 1, "remaining ordinary root cross", trace)
    assert len(at.live(0)) == 2
    audit.decision(at, [(0, 0)])
    P = take(at, 0, 0, "spend the root pair", trace)
    return [two_reports(at, P, trace, audit, H, None)]


def study(pilot):
    selector = load("local_difference_preference", HERE.parent / "selection/read.py")
    audit = Audit(selector)
    ordinary, next_choices = ordinary_prefixes(audit)
    initial = parity_reading(ordinary[0], 0)
    census = [c for i, at in enumerate(ordinary[:-1]) for c in interruption_classes(at, ordinary[i + 1], next_choices[i], i)]
    legal = [c for c in census if c["jointly_legal"]]
    old_comparison = (ordinary[-1].live(3), ordinary[-1].live(4))
    assert [ordinary[-1].offers(pair) for pair in product(*old_comparison)] == [[False, True]] * 36
    assert ordinary[-1].trial((old_comparison[0][0], old_comparison[1][0])) == [[False, True, True], [True, True, True]]
    clean = two_reports(ordinary[-1], 4, [], audit, None, None)
    assert clean["second"]["internal_birth_count"] == 12
    clean["same_named_history_for_all_four_mimics"] = [
        {"extra_birth_interpretation": h, "further_births": clean["second"]["internal_birth_count"] - h,
         "both_reports_later": clean["first"]["compared_births"][0] > h} for h in range(1, 5)]
    assert all(c["both_reports_later"] for c in clean["same_named_history_for_all_four_mimics"])
    cases = [c for c in legal if not c["ordinary_mimic"]]
    if pilot:
        chosen = {(2, (0, 0)), (3, (0, 0)), (4, (2, 3))}
        subset = [c for c in cases if (c["slot"], c["suppliers"]) in chosen]
        assert len(subset) >= 2
        cases = subset
    others = []
    for c in cases:
        at = ordinary[c["slot"] - 1].copy()
        assert at.write(c["representative_pair"], "interruption") == c["slot"]
        others.append({"case": c, "branches": off_prefix(at, ordinary[0], c, audit)})
    return {"pilot": pilot, "original_D_parity": initial, "interruption_classes": census,
            "ordinary_four_writes_comparison_withheld": {"groups": old_comparison, "across_offers": [0, 36],
                                                          "may_include_extra_output_itself": True},
            "untouched_and_mimic_history": clean, "replayed_off_prefix_cases": others, "audit_counts": dict(audit.stats)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(study(args.pilot), indent=2))
