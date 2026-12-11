"""Read whole bindings on the literal physical knots, independent of typed offers."""

import argparse
import json
import pathlib
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations, permutations, product

from pysat.solvers import Solver

OLD = pathlib.Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001"
sys.path[:0] = [str(OLD / "referee"), str(OLD / "finite")]
from reader import read_knots  # noqa: E402
from replay import Trace, selected  # noqa: E402


def reading(raw, core):
    result = read_knots(raw, seed_count=core)
    assert len(result.assignments) == 1, result.error
    return result


def recover(raw, core):
    rows = {frozenset(knot) for knot in raw}
    pairs = Counter(frozenset(pair) for row in rows for pair in combinations(row, 2))
    hub, = (pair for pair, count in pairs.items() if count > 1)
    start = {row for row in rows if hub <= row}
    orig = {v for row in start for v in row - hub}
    assert len(orig) == core
    a, = {v for row in rows - start for v in row & hub}

    # Peel introductions without deducing any action or using the order of writes.
    incident = defaultdict(set)
    for row in rows:
        for v in row:
            incident[v].add(row)
    unpeeled = incident.keys() - hub - orig
    pending = {v for v in unpeeled if len(incident[v]) == 1}
    introduction = {}
    while pending:
        v = pending.pop()
        row, = incident[v]
        introduction[v] = row
        unpeeled.remove(v)
        for u in row:
            incident[u].remove(row)
            if u in unpeeled and len(incident[u]) == 1:
                pending.add(u)
    assert not unpeeled
    makers = {}
    claimed = set()
    for output, row in introduction.items():
        if a in row:
            private, = row - {a, output}
            claim = introduction[private]
            assert claim.isdisjoint(hub)
            makers[output] = claim - {private}
            claimed.add(private)
    unfinished = introduction.keys() - makers.keys() - claimed
    assert all(introduction[priv].isdisjoint(hub) for priv in unfinished)
    return a, orig, makers, unfinished


def clauses(raw):
    return [tuple(sign * v for v in row) for row in raw for sign in (1, -1)]


def word(names, bits):
    return [v if b else -v for v, b in zip(names, bits, strict=True)]


def missing(solver, names):
    return {bits for bits in product((0, 1), repeat=len(names))
            if not solver.solve(assumptions=word(names, bits))}


def missing_binding(width):
    middle = width - 2
    return {(0,) + (1,) * middle + (0,), (1,) + (0,) * middle + (1,)}


def literal_binding(solver, a, requirements, w, c):
    names = (a, *requirements, w, c)
    if len(set(names)) != len(names):
        return False
    # The first two queries reject a readable forbidden word, or an extra
    # forbidden word in which the purported extra input is missing.
    required = [-a, *requirements]
    if solver.solve(assumptions=[*required, w, -c]):
        return False
    if not solver.solve(assumptions=[*required, -w, -c]):
        return False
    return missing(solver, names) == missing_binding(len(names))


def earlier(trace, t):
    names = [trace.a, trace.name(("H", 1, 0))]
    for p in (1 << k for k in range(t.bit_length() - 1)):
        e, j, x = selected(p)
        names.append(trace.name(x))
        names.extend(trace.name((f"R{e}", p + delta, j - delta * (j // p)))
                     for delta in (1, 2) if delta < p)
    return frozenset((*names, trace.name(("H", t, 0))))


def direct(c, makers):
    p, q = makers[c]
    return p in makers.get(q, ()) or q in makers.get(p, ())


def recover_requirements(solver, a, orig, makers, lists):
    endpoints = []
    for roster in sorted(lists, key=len):
        names = sorted(roster)
        excluded = missing(solver, names)
        assert len(excluded) == 2
        one, other = tuple(excluded)
        assert one == tuple(1 - b for b in other)
        h, = (v for v, bit in zip(names, one, strict=True) if v != a and bit == one[names.index(a)])
        endpoints.append(h)
    old = set.union(*(set(roster) for roster in lists))
    prior = {v for v in old - {a, *endpoints} if not makers[v] <= orig and not direct(v, makers)}
    initial, = orig & set.union(*(set(makers[v]) for v in prior))
    return sorted(prior | {initial}), endpoints, initial, old


def ancestors(c, makers):
    visited = set()
    todo = set(makers[c])
    while todo:
        p = todo.pop()
        visited.add(p)
        todo.update(set(makers.get(p, ())) - visited)
    return visited


def comparison(raw, core, lists, expected, *, memo=None, check_lists=False):
    a, orig, makers, pending = recover(raw, core)
    old = set.union(*(set(s) for s in lists))
    candidates = sorted(makers.keys() - old)
    requirements, h = expected
    with Solver(name="minisat22", bootstrap_with=clauses(raw)) as solver:
        if check_lists:
            got, endpoints, initial, recovered_old = recover_requirements(solver, a, orig, makers, lists)
            assert got == requirements and endpoints[-1] == h and recovered_old == old
            assert initial in orig
            requirements, h = got, endpoints[-1]

        # The cache is only shared down a branch of fresh writes. All old
        # assignments extend, so an unchanged named projection has the same answer.
        if memo is None:
            memo = {}

        def binding(w, c):
            pair = (w, c)
            if pair not in memo:
                memo[pair] = literal_binding(solver, a, requirements, w, c)
            return memo[pair]

        maker_matches = {c: [w for w in sorted(makers[c]) if binding(w, c)] for c in candidates}
        maker_matches = {c: tested for c, tested in maker_matches.items() if tested}
        edges = [[w, c] for w, c in permutations(candidates, 2) if binding(w, c)]

    seen = set(maker_matches)
    matched = {c for _, c in edges}
    direct_only = [c for c in candidates if not direct(c, makers)]
    actual = {p for pair in reading(raw, core).pairs if h in pair for p in pair - {h}}
    return {"knots": len(raw), "completed_outside_old": len(candidates), "pending_claims": sorted(pending),
            "a": a, "offered_partners": sorted(actual), "maker_matches": maker_matches,
            "maker_then_direct": sorted(seen & set(direct_only)), "direct_only": direct_only,
            "maker_then_no_earlier_match": sorted(c for c in seen if not (seen & ancestors(c, makers))),
            "maker_then_no_matched_immediate_input": sorted(c for c in seen if not (seen & makers[c])),
            "ordered_pairs_tested": len(candidates) * (len(candidates) - 1),
            "ordered_edges": edges, "ordered_matches": sorted(matched),
            "ordered_kept": sorted(matched - {c for w, c in edges if w in matched})}, makers


def add(raw, knot, core):
    assert frozenset(knot[:2]) in reading(raw, core).pairs, knot
    assert all(knot[-1] not in row for row in raw)
    raw.append(knot)
    reading(raw, core)


def ledger(trace, raw):
    present = set(raw)
    return {trace.name(block): frozenset(birth.knots[0][:2]) for block, birth in trace.birth.items()
            if birth.knots[1] in present}


def blind(trace, raw, lists, h, core):
    a, seeds, parents, _ = recover(raw, core)
    h1 = trace.name(("H", 1, 0))
    h3 = trace.name(("H", 3, 0))
    x1, x2 = (trace.name(selected(p)[2]) for p in (1, 2))
    assert parents[h1] <= seeds and len(parents[h1]) == 2
    assert frozenset((h, h3)) not in reading(raw, core).pairs
    assert h3 in parents and all(h3 not in roster for roster in lists)
    words = []
    with Solver(name="minisat22", bootstrap_with=clauses(raw)) as solver:
        for source, witness in permutations(sorted(parents[h1])):
            names = [a, source, x1, x2, witness, h3]
            excluded = missing(solver, names)
            assert excluded == missing_binding(len(names))
            words.append({"names": names, "allowed": (1 << len(names)) - len(excluded),
                          "excluded": sorted("".join(map(str, bits)) for bits in excluded)})
    return {"H3": h3, "H4": h, "initial_inputs_of_H1": sorted(parents[h1]), "H3_refused": True,
            "H3_is_completed_outside_old": True, "source_witness_swaps": words}


def rejected_advance(raw, a, requirements, maker, c):
    failures = {}
    with Solver(name="minisat22", bootstrap_with=clauses(raw)) as solver:
        for w in sorted(maker):
            names = (a, *requirements, w, c)
            excluded = missing(solver, names)
            too_many = sorted(excluded - missing_binding(len(names)))
            with_w_false = (0,) + (1,) * len(requirements) + (0, 0)
            assert with_w_false in too_many
            failures[w] = {"names": names, "absent_words": len(excluded),
                           "additional_exclusion": "".join(map(str, with_w_false))}
    return failures


def rename(raw, core, lists, expected, original):
    names = sorted({v for row in raw for v in row})
    moved = names[:]
    random.Random(46858).shuffle(moved)
    mapping = dict(zip(names, moved, strict=True))
    back = dict(zip(moved, names, strict=True))
    result, _ = comparison([tuple(mapping[u] for u in reversed(row)) for row in reversed(raw)], core,
                           [{mapping[u] for u in roster} for roster in reversed(lists)],
                           (sorted(mapping[v] for v in expected[0]), mapping[expected[1]]), check_lists=True)
    for key in ("direct_only", "maker_then_direct", "maker_then_no_earlier_match",
                "maker_then_no_matched_immediate_input", "ordered_kept", "offered_partners"):
        assert sorted(back[v] for v in result[key]) == original[key]
    assert sorted([back[w], back[c]] for w, c in result["ordered_edges"]) == original["ordered_edges"]
    assert {back[c]: sorted(back[w] for w in ws) for c, ws in result["maker_matches"].items()} == original["maker_matches"]


def run(core, t):
    tr = Trace(cyclic=core == 5).line(t.bit_length(), off_branch=True)
    e, j, x = selected(t)
    v, y = tr.birth[x].inputs
    ynext = tr.advance(y)
    xnext = tr.advance(x)
    xnext2 = tr.advance(xnext)
    p, q = ((f"{kind}{e}", t, j) for kind in ("P", "Q"))
    deferred = ("A", 2, 8)
    h = tr.name(("H", t, 0))
    requirements = sorted([tr.name(("A", 1, 5)), *(tr.name(selected(1 << k)[2]) for k in range(t.bit_length() - 1))])
    old = [earlier(tr, u) for u in (t // 2, t)]
    expected = requirements, h
    names = {tag: tr.name(tag) for tag in (x, v, y, ynext, xnext, xnext2, p, q, deferred)}
    before = sorted((row for row in tr.raw if max(row) < tr.birth[x].knots[0][-1]), key=max)
    for row in tr.birth[deferred].knots:
        add(before, row, core)

    snapshots = {}
    raw_snapshots = {}

    def inspect(label, raw, memo, *, has_x=True, check_old=False):
        result, makers = comparison(raw, core, old, expected, memo=memo, check_lists=check_old)
        assert makers == ledger(tr, raw)
        wanted = [names[x]] if has_x else []
        assert result["offered_partners"] == wanted
        assert result["ordered_kept"] == wanted
        assert result["maker_then_direct"] == wanted
        assert result["maker_then_no_earlier_match"] == wanted
        assert result["maker_then_no_matched_immediate_input"] == wanted
        assert names[ynext] not in result["maker_matches"]
        if len(result["ordered_kept"]) == 1:
            # Score before attempting this write, and leave the actual stage untouched.
            fork = raw[:]
            partner, = result["ordered_kept"]
            fresh = max(max(row) for row in fork) + 1
            add(fork, (h, partner, fresh), core)
            after_claim = reading(fork, core)
            assert after_claim.assignments[0].unfinished[fresh].target == ("H", t + 1, 0)
            assert frozenset((h, partner)) not in after_claim.pairs
            result["kept_pair_claimed_on_copy"] = [h, partner, fresh]
        result["candidate_tags_for_review"] = {number: tag for tag, number in names.items()
                                               if number in makers and not any(number in b for b in old)}
        snapshots[label] = result
        raw_snapshots[label] = raw[:]

    def make(label, block, raw, memo, *, has_x=True):
        first, finish = tr.birth[block].knots
        add(raw, first, core)
        inspect(label + "_claim", raw, memo, has_x=has_x)
        assert first[-1] in snapshots[label + "_claim"]["pending_claims"]
        add(raw, finish, core)
        inspect(label + "_finish", raw, memo)

    memo = {}
    inspect("before_X", before, memo, has_x=False, check_old=True)
    make("X", x, before, memo, has_x=False)
    initial_memo = memo.copy()
    saved = before[:]
    after = saved[:]
    make("Y_advance", ynext, after, memo)
    after, memo = saved[:], initial_memo.copy()
    make("X_advance", xnext, after, memo)
    make("X_second_advance", xnext2, after, memo)
    after, memo = saved[:], initial_memo.copy()
    make("P", p, after, memo)
    make("Q", q, after, memo)
    assert names[q] in snapshots["Q_finish"]["direct_only"]
    after = raw_snapshots["Q_claim"][:]
    # Q's finish alone releases an output. Its projections on earlier names are unchanged.
    # Start the additional branch from its pending state using only its visible names.
    visible = {v for row in after for v in row}
    memo = {pair: val for pair, val in memo.items() if set(pair) <= visible}
    make("X_advance_with_Q_pending", xnext, after, memo)
    for stage in ("X_advance_finish", "X_second_advance_finish", "X_advance_with_Q_pending_finish"):
        assert snapshots[stage]["maker_matches"][names[xnext]] == [names[x]]
    assert snapshots["X_second_advance_finish"]["maker_matches"][names[xnext2]] == [names[x]]
    assert snapshots["X_finish"]["maker_matches"] == {names[x]: [names[v]]}
    rename(after, core, old, expected, snapshots["X_advance_with_Q_pending_finish"])

    report = {"core": core, "T": t, "earlier_lists": [sorted(s) for s in old], "requirements": requirements,
              "names": [[list(tag), number] for tag, number in names.items()], "H": h,
              "writes": {number: tr.birth[tag].knots for tag, number in names.items() if tag in tr.birth},
              "snapshots": snapshots, "renamed_pending_Q_X_advance": True,
              "Y_advance_witness_failures": rejected_advance(raw_snapshots["Y_advance_finish"], tr.a, requirements,
                                                             tr.birth[ynext].knots[0][:2], names[ynext])}
    if t == 4:
        report["blind_H3"] = blind(tr, saved, old, h, core)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--max-count", type=int, choices=(4, 8, 16), default=16)
    args = p.parse_args()
    fixtures = [(5, 4)] if args.pilot else [(core, t) for t in (4, 8, 16) if t <= args.max_count for core in (5, 6)]
    print(json.dumps([run(core, t) for core, t in fixtures], sort_keys=True, separators=(",", ":")))
