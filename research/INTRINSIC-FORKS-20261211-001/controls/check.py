"""Exact physical controls for delayed intrinsic decisions."""

import argparse
from collections import defaultdict
from functools import lru_cache
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
from subprocess import run
import sys
from time import monotonic

from pysat.solvers import Solver

from recognizer import Record

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "FORKING-READINGS-20261211-001/controls"))
from literal import E8, SEED, WEIGHTS, bound, fresh, loose, proof_clauses, read, signed, trial


class Tape:
    def __init__(self):
        self.roster = [SEED]
        self.dd = E8()
        self.root = self.dd.physical_knot(SEED)

    def paste(self, pair):
        assert len(set(pair)) == 2 and set(pair) <= set(loose(self.roster))
        new = fresh(self.roster, pair)
        projected = trial(self.dd, self.root, new)
        self.roster.append(new)
        visible = loose(self.roster)
        assert bound(self.dd, projected, visible)
        if len(self.roster) <= 9:
            assert projected == read(self.dd, self.roster, visible)
        compact = E8()
        self.root = self.dd.copy_to(projected, compact)
        self.dd = compact
        return new

    def from_each(self, a, b):
        available = set(loose(self.roster))
        return self.paste(tuple(next(n for n in row if n in available) for row in (a, b)))

    def twice(self, row):
        available = set(loose(self.roster))
        return self.paste(tuple(n for n in row if n in available)[:2])


def corners(dd, hole, x, y, diag):
    @lru_cache(maxsize=None)
    def search(left, right):
        while dd.nodes[left][0] in (x, y):
            v, low, high = dd.nodes[left]
            left = high if v == y and diag else low
        while dd.nodes[right][0] in (x, y):
            v, low, high = dd.nodes[right]
            right = high if v == x or not diag else low
        if 0 in (left, right):
            return False
        if left == right == 1:
            return True
        v, a, b = dd.nodes[left]
        w, c, d = dd.nodes[right]
        if v < w:
            c = d = right
        if w < v:
            a = b = left
        return search(a, c) or search(b, d)
    found = search(hole, hole)
    search.cache_clear()
    return found


def actual_pair_exhaustion(tape, root):
    available = set(loose(tape.roster))
    waiting = sorted(set(root) & available)
    assert len(waiting) == 2
    hole = tape.dd.negate(tape.root)
    checked = []
    for first in waiting:
        offers = []
        for second in sorted(available - {first}):
            if any(corners(tape.dd, hole, first, second, diag) for diag in (0, 1)):
                offers.append(second)
        assert offers == list(sorted(set(waiting) - {first}))
        checked.append((first, len(available) - 1, offers[0]))
        competitor = min(available - set(waiting))
        assert trial(tape.dd, tape.root, fresh(tape.roster, (first, competitor))) == 1
    return {"residual_pair": waiting, "all_proposed_matches_at_either_end": checked}


def compare_child_orders(before, children, root):
    known = {frozenset(): chronological_projection(before)}
    legal = 0
    first = None
    for order in permutations(range(len(children))):
        past = tuple(before)
        used = frozenset()
        for i in order:
            assert set(children[i][:2]) <= set(loose(past))
            old, old_root = known[used]
            dd = E8()
            actual = trial(dd, old.copy_to(old_root, dd), children[i])
            used = used | {i}
            past = (*past, children[i])
            if used not in known:
                names = loose(past)
                assert bound(dd, actual, names)
                compact = E8()
                known[used] = (compact, dd.copy_to(actual, compact))
            else:
                same, same_root = known[used]
                assert actual == same.copy_to(same_root, dd)
        observer = Record(past)
        named = observer.named(observer.read(observer.index(root)))
        assert named == (first if first is not None else named)
        first = named
        legal += 1
    return {"independent_schedules": legal, "literal_prefix_subsets": len(known)}


def chronological_projection(roster):
    dd = E8()
    root = dd.physical_knot(roster[0])
    history = [roster[0]]
    appeared = set(roster[0])
    for row in roster[1:]:
        inputs = tuple(n for n in row if n in appeared)
        assert len(inputs) == 2 and set(inputs) <= set(loose(history))
        oriented = (*inputs, *(n for n in row if n not in appeared))
        appeared.update(row)
        history.append(oriented)
        root = trial(dd, root, oriented)
        assert bound(dd, root, loose(history))
        compact = E8()
        root = dd.copy_to(root, compact)
        dd = compact
    return dd, root


def direct_read(dd, roster, shown):
    """Eliminate the weakest-scope hidden name next, using unmarked actual constraints."""
    factors = [(set(row), dd.physical_knot(row)) for row in roster]
    remaining = set().union(*(ns for ns, _ in factors)) - set(shown)
    while remaining:
        scored = []
        for n in remaining:
            involved = [i for i, (terms, _) in enumerate(factors) if n in terms]
            joined = set().union(*(factors[i][0] for i in involved))
            scored.append((len(joined), len(involved), n, involved))
        _, _, name, involved = min(scored)
        remaining.remove(name)
        if involved:
            root = dd.hide(dd.all(factors[i][1] for i in involved), name)
            if root == 0:
                return 0
            factors = [part for i, part in enumerate(factors) if i not in involved]
            if root != 1:
                scope = {dd.nodes[k][0] for k in dd.reachable(root)}
                factors.append((scope, root))
    return dd.all(root for _, root in factors)


def canonical_slice(roster, shown, hole):
    marked = tuple(shown[:3])
    fixed = signed(shown[3:], hole[3:])
    labels = [f"v{n}" for n in marked]
    allowed, bad = [], []
    with Solver(name="cadical153", bootstrap_with=proof_clauses(roster)) as solver:
        for row in product((0, 1), repeat=3):
            if solver.solve(assumptions=fixed + signed(marked, row)):
                allowed.append("".join(map(str, row)))
            else:
                bad.append(" ".join(("~" if bit else "") + n for n, bit in zip(labels, row)))
    cmd = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(bad), "--loops", *labels[:2],
           "--contact", labels[2], "--json"]
    answer = json.loads(run(cmd, capture_output=True, text=True, check=True).stdout)
    assert set(answer["allowed"]) == set(allowed)
    assert all(answer[k] for k in ("binding", "loss_on_erasure", "coexistence"))
    return {"three_named_letters": marked, "allowed": allowed, "K1_K2_K3": [True, True, True]}


def physical_controls(before, after, root):
    graph = Record(before)
    decided = graph.read(graph.index(root))
    assert len(decided["levels"]) == 1
    required = decided["selected"]
    sub = tuple(before[i] for i in sorted(required))
    shown = loose(sub)
    dd = E8()
    intrinsic = direct_read(dd, before, shown)
    assert len(shown) == 6 * len(required) + 2
    assert intrinsic == direct_read(dd, sub, shown) == direct_read(dd, after, shown) and bound(dd, intrinsic, shown)
    sample = dd.example(dd.negate(intrinsic), shown)
    with Solver(name="cadical153", bootstrap_with=proof_clauses(after)) as solver:
        pins = signed(shown, sample)
        assert not solver.solve(assumptions=pins)
        assert all(solver.solve(assumptions=pins[:i] + [-pins[i]] + pins[i + 1:]) for i in range(len(pins)))
    for i in required:
        assert direct_read(E8(), after[:i] + after[i + 1:], shown) == 1
    split_count = 0
    new_label = max(n for r in after for n in r) + 1
    for _, child, _, _, _ in decided["levels"][0]:
        for old in before[child][:2]:
            changed = tuple(new_label if n == old else n for n in after[child])
            assert direct_read(E8(), (*after[:child], changed, *after[child + 1:]), shown) == 1
            split_count += 1
    all_names = {n for k in after for n in k}
    assert all(sum(n == v for n in row) in WEIGHTS for v in all_names for row in after)
    return {"included_holders": len(required), "measured_names": shown, "allowed_words": dd.count(intrinsic, shown),
            "individual_omissions": len(required), "input_splits": split_count,
            "individual_zero_flips": len(all_names), "canonical_conditional_slice": canonical_slice(after, shown, sample)}


def snapshots(roster, root, rename_trials):
    graph = Record(roster)
    actual = graph.named(graph.read(graph.index(root)))
    rng = Random(418)
    names = sorted({n for row in roster for n in row})
    for _ in range(rename_trials):
        moved = dict(zip(names, rng.sample(range(100, 90001), len(names))))
        inverse = {v: k for k, v in moved.items()}
        permuted = [tuple(moved[n] for n in row) for row in roster]
        rng.shuffle(permuted)
        other = Record(permuted)
        choice = other.read(other.index(tuple(moved[n] for n in root)))
        assert other.named(choice, inverse) == actual
    return actual


def shallow_side_control(older, root, options):
    tape = Tape()
    tape.roster = list(older)
    tape.dd, tape.root = chronological_projection(older)
    for other in options:
        tape.from_each(root, other)
    observed = snapshots(tape.roster, root, 2)
    assert observed["status"] == "incomplete side" and not observed["levels"]
    return {"status": observed["status"], "legal_roster": tape.roster, "ranked_first_side_is_stop": options[-1]}


def positive(full):
    tape = Tape()
    main = [SEED]
    for _ in range(6):
        main.append(tape.twice(main[-1]))
    root = tape.from_each(main[0], main[1])
    y1 = tape.from_each(main[2], main[3])
    z = tape.from_each(main[4], main[5])
    y2 = tape.from_each(z, main[4])
    y3 = tape.from_each(z, main[6])
    y4 = tape.twice(y3)
    older = tuple(tape.roster)
    prep = Record(older)
    options = [y1, y2, y3, y4]
    assert [prep.type(prep.index(row))[0] for row in options] == [3, 4, 5, 6]
    assert prep.unfold(prep.index(y2)) == prep.unfold(prep.index(y3))
    assert prep.type(prep.index(y2)) != prep.type(prep.index(y3))
    stage = []
    for want in reversed(options):
        stage.append(tape.from_each(root, want))
        item = snapshots(tape.roster, root, 1)
        assert len(item["levels"]) == (1 if len(stage) == 4 else 0)
        assert item["status"] == "pending"
    accept = tuple(tape.roster)
    first = snapshots(accept, root, 4)
    graph = Record(accept)
    selected = graph.read(graph.index(root))["levels"][0]
    assert {graph.holders[child] for _, child, _, _, _ in selected} == {frozenset(r) for r in stage[2:]}
    order_controls = compare_child_orders(older, stage if full else stage[:2], root)
    exhaustion = actual_pair_exhaustion(tape, root) if full else None
    shallow_side = shallow_side_control(older, root, (y4, y3, y2, main[2])) if full else None

    tape.twice(main[0])
    added_stop = Record(tape.roster)
    assert len(added_stop.stops) == len(graph.stops) + 1
    for k in accept:
        assert graph.type(graph.index(k)) == added_stop.type(added_stop.index(k))
    assert snapshots(tape.roster, root, 2) == first
    last_pair = tuple(n for n in root if n in loose(tape.roster))
    assert len(last_pair) == 2
    tape.paste(last_pair)
    grown = tuple(tape.roster)
    assert snapshots(grown, root, 4) == first
    assert not set(root) & set(loose(grown))
    other_seed = None
    if full:
        changed = (*tuple(reversed(main)), *accept[len(main):])
        candidate_dd, candidate = chronological_projection(changed)
        original_dd, original = chronological_projection(accept)
        assert candidate == original_dd.copy_to(original, candidate_dd)
        assert snapshots(changed, root, 2) == first
        other_seed = changed[0]
    return {"partial_roster_before_fourth_child": accept[:-1], "roster_at_acceptance": accept, "continued_roster": grown,
            "root": root, "side_type_sizes_in_rank_order": [3, 4, 5, 6], "proposed_children_in_birth_order": stage,
            "recognition": first, "other_c_stop_did_not_change_old_types": True,
            "legal_order_change": order_controls, "alternative_seed_with_all_prefixes_legal": other_seed,
            "four_use_exhaustion": exhaustion, "incomplete_side_after_four_single_children": shallow_side,
            "physical_binding": physical_controls(accept, grown, root) if full else None}


def automorphism_maps(roster, sides, children):
    slots = defaultdict(list)
    for n in {n for row in roster for n in row}:
        holders = tuple(i for i, row in enumerate(roster) if n in row)
        slots[holders].append(n)
    for rearranged in permutations(range(3)):
        change = {sides[i]: sides[j] for i, j in enumerate(rearranged)} | {children[i]: children[j] for i, j in enumerate(rearranged)}
        mapped = {}
        for owners, names in slots.items():
            target = tuple(sorted(change.get(i, i) for i in owners))
            assert len(slots[target]) == len(names)
            mapped.update(zip(sorted(names), sorted(slots[target])))
        for i, row in enumerate(roster):
            assert {mapped[n] for n in row} == set(roster[change.get(i, i)])
        yield (rearranged, mapped)


def tied():
    tape = Tape()
    b = tape.twice(SEED)
    upstream = tape.twice(b)
    p, q = tape.twice(upstream), tape.twice(upstream)
    root = tape.from_each(SEED, b)
    sides = [tape.from_each(p, q) for _ in range(4)]
    children = [tape.from_each(root, s) for s in sides[:3]]
    partial = tuple(tape.roster)
    state = Record(partial)
    assert not state.read(state.index(root))["levels"]
    src, outputs = [state.index(s) for s in sides[:3]], [state.index(c) for c in children]
    assert len({state.type(i) for i in src}) == 1
    assert all(set(state.parents[i]) <= state.stops for i in src)
    automorphisms = list(automorphism_maps(partial, src, outputs))
    preserves = []
    for row in product((0, 1), repeat=3):
        chosen = {i for i, bit in enumerate(row) if bit}
        if len(chosen) <= 2 and all({perm[i] for i in chosen} == chosen for perm, _ in automorphisms):
            preserves.append(sorted(chosen))
    assert preserves == [[]]
    tape.from_each(root, sides[-1])
    a = snapshots(tape.roster, root, 3)
    assert a["status"] == "type tie" and not a["levels"]
    complete = tuple(tape.roster)
    tape.twice(root)
    assert snapshots(tape.roster, root, 2) == a
    return {"partial_roster": partial, "three_incomparable_repeated_parents": sides[:3], "their_symmetric_children": children,
            "six_autos": [p for p, _ in automorphisms], "invariant_selections_of_size_at_most_two": preserves,
            "complete_roster_with_tie": complete, "unchanged_after_extension": tape.roster, "tie": a["status"]}


def execute(pilot):
    t0 = monotonic()
    a, b = positive(not pilot), tied()
    rss = next(line.split()[1] for line in Path("/proc/self/status").read_text().splitlines() if line.startswith("VmHWM:"))
    return {"positive": a, "tie": b, "seconds": round(monotonic() - t0, 6), "peak_kib": int(rss)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(execute(parser.parse_args().pilot), separators=(",", ":")))


if __name__ == "__main__":
    main()
