"""Replay legal choices and recover their name-pair orbits from physical incidence."""

import argparse
import importlib.util
import json
import random
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
from math import factorial, prod
from pathlib import Path

import networkx as nx
from pysat.solvers import Solver


RESEARCH = Path(__file__).resolve().parents[2]


def load_check(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


WRITER = load_check("earlier_physical_replay", RESEARCH / "MEETINGS-AND-RETURNS-20261212-001/replay/check.py")
from diagram import Diagram, physical_read


class Eight(Diagram):
    def physical_knot(self, names):
        return self.weight(names, WRITER.PHYSICAL)


def union_initial():
    arms = WRITER.initial()
    first, second, _ = WRITER.first_round(arms)
    assert len(arms[0].roster) == len(arms[1].roster) == 7
    return arms, (first, second)


def compact(tape):
    d = Diagram()
    tape.allowed = tape.dd.copy_to(tape.allowed, d)
    tape.dd = d


def raw_agreement(tape):
    d = Eight()
    stored = tape.dd.copy_to(tape.allowed, d)
    raw = physical_read(d, sorted(map(frozenset, tape.roster), key=lambda r: tuple(sorted(r)), reverse=True), tape.live)
    assert stored == raw


class Incidence:
    """The weighted graph and all name pools of an unordered set of knots."""

    def __init__(self, raw):
        self.rows = sorted(tuple(sorted(row)) for row in raw)
        self.size = len(self.rows)
        assert len(set(self.rows)) == self.size and all(len(set(r)) == 8 for r in self.rows)
        owners = defaultdict(list)
        for i, row in enumerate(self.rows):
            for n in row:
                owners[n].append(i)
        self.pools = defaultdict(list)
        self.visible = {}
        for n, who in sorted(owners.items()):
            assert len(who) in (1, 2)
            self.pools[tuple(who)].append(n)
            if len(who) == 1:
                self.visible[n] = who[0]
        self.adj = tuple(tuple(len(self.pools.get(tuple(sorted((i, j))), ())) if i != j else 0
                               for j in range(self.size)) for i in range(self.size))
        self.graph = nx.Graph()
        self.graph.add_nodes_from((i, {"loose": len(self.pools.get((i,), ()))}) for i in range(self.size))
        self.graph.add_edges_from((i, j, {"multiplicity": self.adj[i][j]})
                                  for i, j in combinations(range(self.size), 2) if self.adj[i][j])
        self.original = {frozenset(r) for r in self.rows}

    def owner_pair(self, pair):
        return tuple(sorted(self.visible[n] for n in pair))

    def pattern_pairs(self, i, j):
        if i == j:
            return set(combinations(self.pools.get((i,), ()), 2))
        return {tuple(sorted((a, b))) for a, b in product(self.pools.get((i,), ()), self.pools.get((j,), ()))}

    def automorphisms(self):
        colors = [len(self.pools.get((u,), ())) for u in range(self.size)]
        while True:
            typ = [(c, tuple(sorted((w, colors[v]) for v, w in enumerate(row) if w)))
                   for c, row in zip(colors, self.adj)]
            codes = {x: j for j, x in enumerate(sorted(set(typ)))}
            next_colors = [codes[x] for x in typ]
            if len(set(next_colors)) == len(set(colors)):
                break
            colors = next_colors
        pools = [tuple(v for v, cv in enumerate(next_colors) if cu == cv) for cu in next_colors]
        chosen = {}
        free = set(range(self.size))

        def complete():
            if not free:
                yield tuple(chosen[i] for i in range(self.size))
                return
            candidates = [(tuple(v for v in pool if v in free and
                                 all(self.adj[x][u] == self.adj[v][y] for u, y in chosen.items())), x)
                          for x, pool in enumerate(pools) if x not in chosen]
            choices, x = min(candidates, key=lambda item: (len(item[0]), item[1]))
            for v in choices:
                chosen[x] = v
                free.remove(v)
                yield from complete()
                free.add(v)
                del chosen[x]

        exact = sorted(complete())
        matcher = nx.isomorphism.GraphMatcher(self.graph, self.graph, node_match=lambda x, y: x == y,
                                             edge_match=lambda x, y: x == y)
        independent = {tuple(a[i] for i in range(self.size)) for a in matcher.isomorphisms_iter()}
        assert len(exact) == len(independent) and set(exact) == independent
        return exact

    def lift(self, holders, names=None):
        """Lift a holder bijection, prescribing selected loose name images if given."""
        names = names or {}
        mapping = dict(names)
        for who, old in self.pools.items():
            target = self.pools[tuple(sorted(holders[i] for i in who))]
            prescribed = {mapping[v] for v in old if v in mapping}
            assert prescribed <= set(target) and len(old) == len(target)
            mapping.update(zip((v for v in old if v not in mapping), (v for v in target if v not in prescribed), strict=True))
        assert len(mapping) == len(set(mapping.values())) == sum(map(len, self.pools.values()))
        assert {frozenset(mapping[n] for n in row) for row in self.rows} == self.original
        return mapping

    def map_pair(self, reference, target, symmetries):
        a, b = reference
        for m in symmetries:
            for c, d in (target, target[::-1]):
                if m[self.visible[a]] == self.visible[c] and m[self.visible[b]] == self.visible[d]:
                    return self.lift(m, {a: c, b: d})
        raise AssertionError((reference, target))

    def patterns(self, symmetries):
        sites = sorted(set(self.visible.values()))
        remaining = set(combinations(sites, 2)) | {(i, i) for i in sites if len(self.pools[i,]) >= 2}
        while remaining:
            i, j = min(remaining)
            orbit = {tuple(sorted((a[i], a[j]))) for a in symmetries}
            assert orbit <= remaining
            remaining -= orbit
            yield tuple(sorted(orbit)), set().union(*(self.pattern_pairs(*p) for p in orbit))


def has_offer(d, root, i, j):
    """Search two missing words together without materializing their cofactor intersection."""
    def cofactor_at(r, i_bit, j_bit):
        while d.nodes[r][0] in (i, j):
            n, lo, hi = d.nodes[r]
            r = hi if (i_bit if n == i else j_bit) else lo
        return r

    def check(j_bit):
        @cache
        def look(a, b):
            a = cofactor_at(a, 0, j_bit)
            b = cofactor_at(b, 1, 1 - j_bit)
            if a == 0 or b == 0:
                return False
            if a == b == 1:
                return True
            x, al, ah = d.nodes[a]
            y, bl, bh = d.nodes[b]
            if x < y:
                bl = bh = b
            elif y < x:
                al = ah = a
            return look(al, bl) or look(ah, bh)

        result = look(root, root)
        look.cache_clear()
        return result

    return check(0) or check(1)


def groups_can_meet(tape, F, G):
    missing = tape.dd.negate(tape.allowed)
    counts = [has_offer(tape.dd, missing, *pair) for pair in product(F, G)]
    assert all(v == counts[0] for v in counts)
    return counts[0]


def translated(d, root, mapping, other):
    output = {0: 0, 1: 1}
    for k in d.reachable(root):
        slot, lo, hi = d.nodes[k]
        n, a, b = mapping[slot], output[lo], output[hi]
        if other.nodes[a][0] > n and other.nodes[b][0] > n:
            output[k] = other.node(n, a, b)
        else:
            y = other.node(n, 0, 1)
            output[k] = other.either(other.both(other.negate(y), a), other.both(y, b))
    return output[root]


def equivalent(a, b, mapping):
    assert {mapping[n] for n in a.live} == b.live
    d = Diagram()
    u = translated(a.dd, a.allowed, mapping, d)
    v = b.dd.copy_to(b.allowed, d)
    return u == v


def recoded_orbit(inc, reference, wanted, count, seed):
    rng = random.Random(seed)
    names = sorted({n for row in inc.rows for n in row})
    recoder = dict(zip(names, rng.sample(range(10000, 30000), len(names))))
    recoded = [list(recoder[n] for n in row) for row in inc.rows]
    rng.shuffle(recoded)
    for row in recoded:
        rng.shuffle(row)
    new = Incidence(recoded)
    automorphisms = new.automorphisms()
    assert count == len(automorphisms)
    a, b = new.owner_pair(tuple(recoder[n] for n in reference))
    targets = {tuple(sorted((p[a], p[b]))) for p in automorphisms}
    actual = set().union(*(new.pattern_pairs(*p) for p in targets))
    assert actual == {tuple(sorted(recoder[n] for n in pair)) for pair in wanted}


def trial_verdict(tape, pair):
    d, reading, row = tape.projection(pair)
    return [reading != 1, all(d.hide(reading, n) == 1 for n in (tape.live - set(pair)) | set(row[2:])), reading != 0]


def snapshot(tape, pair, serial):
    unordered = Incidence(tape.roster)
    assert tape.live == set(unordered.visible)
    group = unordered.automorphisms()
    earlier_pair = tuple(sorted(pair))
    missing = tape.dd.negate(tape.allowed)
    legal_count = 0
    checked_pairs = 0
    classes = []
    target = None
    for owners, full in unordered.patterns(group):
        example = min(full)
        offer = has_offer(tape.dd, missing, *example)
        if offer:
            legal_count += len(full)
            classes.append({"example": example, "size": len(full), "possible_owner_pairs": owners})
        if earlier_pair in full:
            assert offer
            target = full
        checked_pairs += len(full)
    assert checked_pairs == len(tape.live) * (len(tape.live) - 1) // 2
    assert target and len(classes) > 1
    # Each concrete pair in the orbit can take the same six fresh names; the
    # old automorphism and six identity images transport the enlarged roster.
    new = tuple(range(tape.last + 1, tape.last + 7))
    base = (*pair, *new)
    for other in target:
        m = unordered.map_pair(earlier_pair, other, group) | dict(zip(new, new))
        assert frozenset(m[n] for n in base) == frozenset((*other, *new))
    recoded_orbit(unordered, earlier_pair, target, len(group), 31047 + serial)
    alternative = next(c["example"] for c in classes if c["example"] not in target)
    assert trial_verdict(tape, pair) == trial_verdict(tape, alternative) == [True, True, True]
    # Abstract legal classes are independent of the numeric names used to
    # select one representative for this finite computation.
    return {"physical_knots": len(tape.roster), "available_names": len(tape.live), "exact_holder_automorphisms": len(group),
            "exact_distinction_automorphisms": len(group) * prod(factorial(len(v)) for v in unordered.pools.values()),
            "partitions_all_available_pairs": checked_pairs, "legal_pairs": legal_count,
            "legal_classes": classes, "target_pair": earlier_pair, "complete_target_orbit": sorted(target),
            "off_orbit_legal_witness": alternative, "individual_pair_symmetry_allows": len(target) == 1,
            "certified_every_transport_of_target": True,
            "renaming_and_knot_shuffle_passed": True, "target_and_off_orbit_trial_K1_K2_K3": [True, True, True]}


def advance(tape, pair, label):
    output = tape.add(pair, label)
    compact(tape)
    return output


def fresh_from(last, i):
    return tuple(range(last + 6 * i + 1, last + 6 * (i + 1) + 1))


def plan(tape, F, G, crosses):
    U = fresh_from(tape.last, 0)
    first, second = ((F[0], G[0]), (F[1], G[1])) if crosses else (F[:2], G[:2])
    return [first, second, (F[2], U[0]), (F[3], U[1]), F[4:]]


def transported_run(source, pairs, mapping):
    first, second = source.copy(), source.copy()
    assert equivalent(first, second, mapping)
    reports = []
    for j, pair in enumerate(pairs):
        alternative = tuple(mapping[n] for n in pair)
        one = advance(first, pair, f"original write {j + 1}")
        two = advance(second, alternative, f"transported write {j + 1}")
        mapping.update(zip(one, two, strict=True))
        assert equivalent(first, second, mapping)
        reports.append({"original_inputs": pair, "transported_inputs": alternative, "same_projected_words_after_transport": True,
                        "available": len(first.live), "missing": first.stages[-1]["missing"]})
    return first, second, reports


def symmetric_output(tape, F, pairs, before):
    U = tuple(tape.roster[-2][2:])
    V = tuple(tape.roster[-1][2:])
    reference = pairs[2]
    target = (F[2], V[0])
    assert reference == (F[2], U[0]) and tuple(sorted(target)) in before["complete_target_orbit"]
    inc = Incidence(tape.roster)
    mapping = inc.map_pair(reference, target, inc.automorphisms())
    assert {mapping[n] for n in U} == set(V) and {mapping[n] for n in V} == set(U)
    one, two, transported = transported_run(tape, pairs[2:], mapping)
    assert {frozenset(mapping[n] for n in row) for row in one.roster} == set(map(frozenset, two.roster))
    return {"original_U": U, "original_V": V, "target_can_use_either": True, "all_remaining_writes": transported}


def physical_history(tape, F, G, first_answer, rounds, arm):
    snapshots = []
    controls = []
    for r in range(rounds + 1):
        crosses = groups_can_meet(tape, F, G)
        assert crosses == (first_answer ^ bool(r % 2))
        schedule = plan(tape, F, G, crosses)
        if r == rounds:
            snapshots.append(snapshot(tape, schedule[0], serial=100 * arm + 5 * r) |
                             {"block": r + 1, "step": 1, "cross_available_at_start": crosses, "last_start": True})
            break
        outputs = []
        for i, pair in enumerate(schedule):
            now = snapshot(tape, pair, serial=100 * arm + 5 * r + i)
            snapshots.append(now | {"block": r + 1, "step": i + 1, "cross_available_at_start": crosses})
            if i == 2 and crosses:
                controls.append({"block": r + 1} | symmetric_output(tape, F, schedule, now))
            outputs.append(advance(tape, pair, f"block {r + 1}, write {i + 1}"))
        F, G = outputs[3], outputs[4]
    return {"snapshots": snapshots, "physical_prefixes": tape.stages, "final_roster": tape.roster,
            "crossed_first_two_births_output_exchanges": controls}


def negative_permutation(tape, F, A):
    m = dict(zip(tape.live, tape.live)) | {F[0]: A[0], A[0]: F[0]}
    d = Diagram()
    one = tape.dd.copy_to(tape.allowed, d)
    two = translated(tape.dd, tape.allowed, m, d)
    assert one != two
    witness = d.either(d.both(one, d.negate(two)), d.both(d.negate(one), two))
    names = sorted(tape.live)
    pins = dict(zip(names, map(int, d.example(witness, names))))
    result = [d.evaluate(one, pins), d.evaluate(two, pins)]
    assert result[0] != result[1]
    clauses = [[(-n if bit else n) for n, bit in zip(row, w)] for row in tape.roster for w in WRITER.FORBIDDEN]
    with Solver(name="cadical153", bootstrap_with=clauses) as sat:
        raw = [sat.solve(assumptions=[n if pins[r[n]] else -n for n in names]) for r in (dict(zip(names, names)), m)]
    assert result == raw
    return {"single_transposition": [F[0], A[0]], "witness_name_order": names,
            "witness_word": "".join(str(pins[n]) for n in names), "possible_before_after": result,
            "witness_rechecked_by_literal_SAT": True}


def effective_obstruction(tape, F, G, start):
    A = tape.roster[3][2:]
    assert A == tuple(range(21, 27))
    m = {n: n for n in tape.live} | dict(zip(F, A, strict=True)) | dict(zip(A, F, strict=True))
    t = tuple(sorted((m[F[0]], m[F[1]])))
    assert t not in start["complete_target_orbit"]
    assert equivalent(tape, tape, m)
    pairs = plan(tape, F, G, False)
    assert trial_verdict(tape, pairs[0]) == trial_verdict(tape, t) == [True, True, True]
    first, second, transported = transported_run(tape, pairs, m.copy())
    newest = fresh_from(tape.last, 3), fresh_from(tape.last, 4)
    assert groups_can_meet(first, *newest) and groups_can_meet(second, *newest)
    graph_a, graph_b = Incidence(first.roster).graph, Incidence(second.roster).graph
    same = nx.is_isomorphic(graph_a, graph_b, node_match=lambda x, y: x == y, edge_match=lambda x, y: x == y)
    return {"six_name_group_swap": [F, A], "exact_effective_relation_preserved": True,
            "required_pair": pairs[0], "off_orbit_image": t, "both_physical_trials_K1_K2_K3": [True, True, True],
            "five_transported_writes": transported, "next_groups_can_meet_after_both": True,
            "same_physical_roster_up_to_renaming_after_five": same, "wrong_permutation_control": negative_permutation(tape, F, A)}


def off_orbit_control(tape, F, G, start):
    assert groups_can_meet(tape, F, G)
    assert tuple(sorted(F[:2])) not in start["complete_target_orbit"]
    branch = tape.copy()
    outputs = [advance(branch, pair, f"independent within-group control {i + 1}")
               for i, pair in enumerate(plan(tape, F, G, False))]
    assert groups_can_meet(branch, outputs[3], outputs[4])
    return {"physical_within_group_alternative": F[:2], "legally_off_target_orbit": True,
            "after_five_writes_cross_available": True, "all_physical_prefixes": branch.stages,
            "roster": branch.roster}


def compare_physical_starts(reports):
    """Look for a clash across the two tapes at every jointly tested size."""
    n, y = reports["NO"], reports["YES"]
    outcome = []
    for left, right in zip(n["snapshots"], y["snapshots"], strict=True):
        size = left["physical_knots"]
        assert size == right["physical_knots"]
        a, b = Incidence(n["final_roster"][:size]), Incidence(y["final_roster"][:size])
        matcher = nx.isomorphism.GraphMatcher(a.graph, b.graph, node_match=lambda x, y: x == y,
                                             edge_match=lambda x, y: x == y)
        old_target = a.owner_pair(left["target_pair"])
        right_orbit = {b.owner_pair(names) for names in right["complete_target_orbit"]}
        outcomes = [tuple(sorted(m[x] for x in old_target)) in right_orbit for m in matcher.isomorphisms_iter()]
        outcome.append({"physical_knots": size, "number_of_isomorphisms_between_tapes": len(outcomes),
                        "each_isomorphism_carries_the_target_orbit": all(outcomes) if outcomes else None})
    return outcome


def check(rounds):
    arms, (F, G) = union_initial()
    for t in arms:
        raw_agreement(t)
        compact(t)
    reports = {name: physical_history(t.copy(), F, G, bool(arm), rounds, arm)
               for arm, (name, t) in enumerate(zip(("NO", "YES"), arms))}
    result = {"starts_independently_reprojected_from_unordered_rosters": True,
              "reference_histories": reports,
              "cross_tape_physical_isomorphism_controls": compare_physical_starts(reports),
              "effective_relation_obstruction": effective_obstruction(arms[0], F, G, reports["NO"]["snapshots"][0]),
              "legal_off_orbit_within_group_control": off_orbit_control(arms[1], F, G, reports["YES"]["snapshots"][0])}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(check(1 if args.pilot else 3), indent=2))
