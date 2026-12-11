"""Solve the private-name assignment and read written choices without lists."""

import argparse
import json
import pathlib
import random
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import combinations

from pysat.solvers import Solver

OLD = pathlib.Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001"
sys.path[:0] = [str(OLD / "referee"), str(OLD / "finite")]
from reader import action_on_pair, read_knots  # noqa: E402
from replay import Trace, selected  # noqa: E402


@dataclass(frozen=True)
class Claim:
    inputs: frozenset
    output: int | None


@dataclass(frozen=True)
class Pattern:
    finishing: int
    anchor_pair: frozenset
    original: frozenset
    claims: dict

    @property
    def makers(self):
        return {claim.output: claim.inputs for claim in self.claims.values() if claim.output is not None}


def require_one(names):
    return [tuple(names), *((-u, -v) for u, v in combinations(names, 2))]


def decode(knots):
    rows = {frozenset(knot) for knot in knots}
    assert len(rows) == len(knots) and all(len(row) == 3 for row in rows)
    multiplicity = Counter(frozenset(pair) for row in rows for pair in combinations(row, 2))
    anchor_pair, = (pair for pair, count in multiplicity.items() if count > 1)
    initial = {row for row in rows if anchor_pair <= row}
    original = frozenset(v for row in initial for v in row - anchor_pair)
    claims = [row for row in rows if row.isdisjoint(anchor_pair)]
    finishes = [row for row in rows - initial if not row.isdisjoint(anchor_pair)]
    finishing, = {v for row in finishes for v in row & anchor_pair}
    all_names = set.union(*(set(row) for row in rows)) - anchor_pair

    # Every Boolean variable means "this name is private". The clauses refer
    # only to current incidences and the pairs in the finishing knots.
    claim_degree = Counter(v for row in claims for v in row)
    finish_degree = Counter(v for row in finishes for v in row - {finishing})
    cnf = [(-v,) for v in all_names if v in original or claim_degree[v] != 1 or finish_degree[v] > 1]
    for row in claims:
        cnf.extend(require_one(row))
    for row in finishes:
        cnf.extend(require_one(row - {finishing}))
    with Solver(name="minisat22", bootstrap_with=cnf) as solver:
        assert solver.solve(), "no simultaneous assignment of private names"
        private = set(solver.get_model()) & all_names
        solver.add_clause([-v if v in private else v for v in all_names])
        assert not solver.solve(), "more than one simultaneous assignment of private names"

    outputs = {}
    for row in finishes:
        d, = row & private
        r, = row - {finishing, d}
        assert d not in outputs
        outputs[d] = r

    by_private = {}
    for row in claims:
        d, = row & private
        assert d not in by_private
        by_private[d] = Claim(row - {d}, outputs.get(d))
    assert len(set(outputs.values())) == len(outputs)
    assert set(by_private) == private
    assert all_names - original - private == set(outputs.values())
    assert all(claim.inputs <= (original | set(outputs.values())) for claim in by_private.values())
    return Pattern(finishing, anchor_pair, original, by_private)


def ancestry_uses(pattern):
    makers = pattern.makers
    reach = {}
    for x in makers:
        ancestors = set()
        todo = set(makers[x])
        while todo:
            v = todo.pop()
            ancestors.add(v)
            todo.update(set(makers.get(v, ())) - ancestors)
        assert x not in ancestors
        reach[x] = ancestors
    result = set()
    for claim in pattern.claims.values():
        a, b = claim.inputs
        for h, x in ((a, b), (b, a)):
            if h in makers and x in makers and h in reach[x] and h not in makers[x]:
                if all(h not in makers.get(p, ()) for p in makers[x]):
                    result.add((h, x))
    return result


def local_uses(pattern):
    makers = pattern.makers
    marked = set()
    for v, inputs in makers.items():
        p, q = inputs
        if p in makers.get(q, ()) or q in makers.get(p, ()):
            marked.add(v)
    result = set()
    for claim in pattern.claims.values():
        a, b = claim.inputs
        for h, x in ((a, b), (b, a)):
            if h not in makers or x not in makers or h in marked or x in marked:
                continue
            if h in makers[x] or x in makers[h] or not makers[x] <= marked:
                continue
            if any(v in makers and v not in marked and (makers[v] & makers.keys()) for v in makers[h]):
                result.add((h, x))
    return result


def requirements(pattern, uses):
    makers = pattern.makers
    start_options = set()
    for h, _ in uses:
        first, other = makers[h]
        for v, w in ((first, other), (other, first)):
            if v in makers and w in makers and makers[v] <= pattern.original:
                source = makers[w] & pattern.original
                if len(source) == 1:
                    initial_a, = source
                    start_options.add((h, w, initial_a))
    assert len(start_options) == 1, ("ambiguous initial requirements", start_options)
    h2, x1, a_seed = next(iter(start_options))
    return {a_seed, x1, *(x for _, x in uses)}, (h2, x1, a_seed)


def planned_history(trace, last, delayed):
    stop = trace.name(("H", last + 1, 0))
    ordinary = sorted((row for row in trace.raw if max(row) <= stop), key=max)
    if not delayed:
        return ordinary
    moves = {}
    omitted = set()
    for p in (1 << n for n in range(2, last.bit_length())):
        e, j, x = selected(p)
        start = trace.birth[("H", p + 1, 0)].knots[0]
        r_step = 5 + 2 * e
        x_step = 9 if x[0] == "B" else 3
        pull = [(f"R{e}", p + s, j - r_step * s) for s in range(1, p + 1)]
        pull.extend((x[0], p + s, j + x_step * s) for s in range(1, p + 1))
        moves[start] = sorted((row for tag in pull for row in trace.birth[tag].knots), key=max)
        assert not (omitted & set(moves[start]))
        omitted.update(moves[start])
    rows = [part for row in ordinary if row not in omitted for part in (*moves.get(row, ()), row)]
    assert len(rows) == len(set(rows)) and set(rows) == (set(ordinary) | omitted)
    return rows


def writer_choices(trace, raw, t):
    present = set(raw)
    wanted = set()
    for p in (1 << n for n in range(1, t.bit_length())):
        h_birth = trace.birth[("H", p + 1, 0)]
        if h_birth.knots[0] in present:
            wanted.add((trace.name(("H", p, 0)), trace.name(selected(p)[2])))
    roots = {trace.name(("A", 1, 5)), trace.name(selected(1)[2]), *(x for _, x in wanted)}
    return wanted, roots


def score_offers(raw, core):
    scored = read_knots(raw, seed_count=core)
    assert not scored.error and len(scored.assignments) == 1
    typed = scored.assignments[0]
    offers = set()
    for pair in scored.pairs:
        action = action_on_pair(*pair, typed)
        if action is None or action.action != "advance" or action.target[0] != "H":
            continue
        source = typed.signals[action.inputs[0]][1]
        if source >= 4 and not source & (source - 1):
            offers.add(action.inputs)
    return offers, typed


def transported(raw, pattern, ancestor, local, start, s):
    names = sorted({v for row in raw for v in row})
    rng = random.Random(202612111406)
    moved = names[:]
    rng.shuffle(moved)
    f = dict(zip(names, moved, strict=True))
    rows = [tuple(f[v] for v in reversed(row)) for row in raw]
    rng.shuffle(rows)
    other = decode(rows)
    assert other.finishing == f[pattern.finishing]
    assert other.anchor_pair == {f[n] for n in pattern.anchor_pair}
    assert other.original == {f[n] for n in pattern.original}
    for private, claim in pattern.claims.items():
        want = Claim(frozenset(f[n] for n in claim.inputs), None if claim.output is None else f[claim.output])
        assert other.claims[f[private]] == want
    assert len(other.claims) == len(pattern.claims)
    for classifier, before in ((ancestry_uses, ancestor), (local_uses, local)):
        renamed = classifier(other)
        assert renamed == {(f[h], f[x]) for h, x in before}
        after_s, after_start = requirements(other, renamed)
        assert after_s == {f[v] for v in s}
        assert after_start == tuple(f[n] for n in start)


def inspect(trace, raw, core, t, pending):
    pattern = decode(raw)
    assert len(pattern.original) == core
    ancestor = ancestry_uses(pattern)
    local = local_uses(pattern)
    actual, actual_s = writer_choices(trace, raw, t)
    assert ancestor == local == actual, (t, pending, ancestor, local, actual)
    roots_one, start_one = requirements(pattern, ancestor)
    roots_two, start_two = requirements(pattern, local)
    assert roots_one == roots_two == actual_s and start_one == start_two
    assert start_one == (trace.name(("H", 2, 0)), trace.name(selected(1)[2]), trace.name(("A", 1, 5)))

    offers, typed = score_offers(raw, core)
    h, x = (trace.name(tag) for tag in (("H", t, 0), selected(t)[2]))
    current = (h, x)
    intended_private = trace.birth[("H", t + 1, 0)].knots[0][-1]
    assert offers == (set() if pending else {current})
    assert set(pattern.makers) == set(typed.producers)
    assert {d for d, c in pattern.claims.items() if c.output is None} == set(typed.unfinished)
    assert pattern.finishing == typed.a and pattern.anchor_pair == {typed.a, typed.b}
    for d, claim in pattern.claims.items():
        physical = typed.unfinished[d] if claim.output is None else typed.producers[claim.output]
        assert frozenset(physical.inputs) == claim.inputs

    only_finished = Pattern(pattern.finishing, pattern.anchor_pair, pattern.original,
                            {d: claim for d, claim in pattern.claims.items() if claim.output is not None})
    finished_ancestry = ancestry_uses(only_finished)
    finished_local = local_uses(only_finished)
    deliberate_loss = {current} if pending else set()
    assert ancestor - deliberate_loss == finished_ancestry == finished_local
    finished_roots, same_start = requirements(only_finished, finished_ancestry)
    assert same_start == start_one and roots_one - finished_roots == ({x} if pending else set())
    if pending:
        assert pattern.claims[intended_private] == Claim(frozenset(current), None)
        assert typed.unfinished[intended_private].target == ("H", t + 1, 0)
    else:
        assert intended_private not in pattern.claims

    transported(raw, pattern, ancestor, local, start_one, roots_one)
    return {"knots": len(raw), "finishing": pattern.finishing, "common_pair": sorted(pattern.anchor_pair),
            "original_thirds": sorted(pattern.original), "unique_simultaneous_assignment": True,
            "completed": sorted(pattern.makers), "renamed_and_shuffled": True,
            "claims": {d: {"inputs": sorted(claim.inputs), "output": claim.output}
                       for d, claim in sorted(pattern.claims.items())},
            "ancestry_uses": sorted(ancestor), "local_uses": sorted(local), "writer_uses": sorted(actual),
            "starting_H2": start_one[0], "starting_X1": start_one[1], "starting_A": start_one[2],
            "recovered_S": sorted(roots_one), "writer_S": sorted(actual_s), "writer_doubling_offers": sorted(offers),
            "intended_pair": current, "intended_private": intended_private, "pending": pending,
            "only_finished_uses": sorted(finished_ancestry), "only_finished_S": sorted(finished_roots),
            "missed_uses_when_pending_ignored": sorted(deliberate_loss)}


def run(core, delayed, checkpoints):
    trace = Trace(cyclic=core == 5).line(max(checkpoints).bit_length() + 1)
    rows = planned_history(trace, max(checkpoints), delayed)
    markers = {trace.birth[("H", t + 1, 0)].knots[0]: t for t in checkpoints}
    results = {}
    known = set(rows[0][:2])
    active = []
    for claim in rows:
        p, q, fresh = claim
        assert {p, q} <= known and fresh not in known
        if claim in markers:
            t = markers[claim]
            results[str(t)] = {"before": inspect(trace, active, core, t, False)}
        active.append(claim)
        known.add(fresh)
        if claim in markers:
            before = results[str(t)]["before"]
            pending = inspect(trace, active, core, t, True)
            assert pending["completed"] == before["completed"]
            assert {d: c for d, c in pending["claims"].items() if d != fresh} == before["claims"]
            assert pending["claims"][fresh] == {"inputs": sorted(claim[:2]), "output": None}
            assert pending["only_finished_S"] == before["recovered_S"]
            results[str(t)]["pending"] = pending
    assert {int(t) for t in results} == set(checkpoints)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    fixtures = [(5, False, (4,))] if args.pilot else [(c, d, (8, 16)) for c in (5, 6) for d in (False, True)]
    result = {str(core) + ("_delayed" if delayed else "_ordinary"): run(core, delayed, stages)
              for core, delayed, stages in fixtures}
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
