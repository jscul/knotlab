"""Test the full binding on actual makers at the registered reused stages."""

import argparse
import json
import sys
from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from random import Random

from pysat.solvers import Solver


REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(REPO / "research" / "CANDIDATE-BINDINGS-20261211-001"))
from extra import Trace, formulas, read_knots, selected
from knotlab.knots import check_knot
from knotlab.relations import Relation


def stage_plan(start, t):
    trace = Trace(cyclic=start == 5).line(t.bit_length(), off_branch=True)
    e, j, x = selected(t)
    y = trace.birth[x].inputs[1]
    p, q = (f"P{e}", t, j), (f"Q{e}", t, j)
    adv_y = trace.advance(y)
    adv_x = trace.advance(x)
    adv_x_again = trace.advance(adv_x)
    deferred = ("A", 2, 8)
    prefix = tuple(sorted((row for row in trace.raw if max(row) < trace.name(x) - 1), key=max))
    prefix += trace.birth[deferred].knots
    saved = prefix + trace.birth[x].knots
    y_rows, p_rows, q_rows = (trace.birth[tag].knots for tag in (adv_y, p, q))
    x_rows, x2_rows = (trace.birth[tag].knots for tag in (adv_x, adv_x_again))
    stages = {
        "pre_x_finish": saved[:-1], "saved": saved,
        "y_claim": saved + y_rows[:1], "y_finish": saved + y_rows,
        "p_claim": saved + p_rows[:1], "p_finish": saved + p_rows,
        "q_claim": saved + p_rows + q_rows[:1], "q_finish": saved + p_rows + q_rows,
        "x_first_claim": saved + x_rows[:1], "x_first_finish": saved + x_rows,
        "x_second_claim": saved + x_rows + x2_rows[:1], "x_second_finish": saved + x_rows + x2_rows,
        "q_pending_x_claim": saved + p_rows + q_rows[:1] + x_rows[:1],
        "q_pending_x_finish": saved + p_rows + q_rows[:1] + x_rows,
    }

    def earlier(limit):
        shown = [trace.a, trace.name(("H", 1, 0))]
        for n in range(limit.bit_length() - 1):
            i = 1 << n
            s, k, xt = selected(i)
            shown.append(trace.name(xt))
            shown.extend(trace.name((f"R{s}", i + d, k // i * (i - d))) for d in (1, 2) if d < i)
        return tuple([*shown, trace.name(("H", limit, 0))])

    lists = (earlier(t // 2), earlier(t))
    focal = dict(x=x, y=y, deferred=deferred, adv_y=adv_y, p=p, q=q, adv_x=adv_x, adv_x_again=adv_x_again)
    return trace, lists, stages, focal


def legal_prefixes(stages, start):
    checked = set()
    for history in stages.values():
        known = set(history[0][:2])
        for i, row in enumerate(history):
            x, y, fresh = row
            assert {x, y} <= known and fresh not in known
            known.add(fresh)
            if i and history[:i + 1] not in checked:
                reader = read_knots(history[:i], seed_count=start)
                assert reader.error is None and frozenset((x, y)) in reader.pairs, (start, i, row)
                checked.add(history[:i + 1])
    return len(checked)


def raw_makers(rows):
    """Decode introductions as unordered triples. No stream role is read here."""
    knots = {frozenset(row) for row in rows}
    assert len(knots) == len(rows)
    pair_counts = Counter(frozenset(pair) for row in knots for pair in combinations(row, 2))
    common, = (pair for pair, count in pair_counts.items() if count > 1)
    thirds = {name for row in knots if common <= row for name in row - common}
    later = [row for row in knots if not common <= row]
    a, = {name for row in later for name in row & common}
    pure = [row for row in later if a not in row]
    finish = {}
    incident = defaultdict(list)
    for row in later:
        if a in row:
            x, y = row - {a}
            assert x not in finish and y not in finish
            finish[x], finish[y] = y, x
    for i, row in enumerate(pure):
        for name in row:
            incident[name].append(i)
    known = set(thirds)
    pending = {}
    completed = {}
    done = set()
    ready = deque(index for index, row in enumerate(pure) if len(row & known) >= 2)
    while ready:
        k = ready.popleft()
        if k in done:
            continue
        row = pure[k]
        old = row & known
        assert len(old) == 2
        d, = row - old
        assert incident[d] == [k]
        done.add(k)
        if d not in finish:
            pending[d] = old
            continue
        r = finish[d]
        assert r not in known and r not in pending
        completed[r] = old
        known.add(r)
        for successor in incident[r]:
            if successor not in done and len(pure[successor] & known) >= 2:
                ready.append(successor)
    assert len(done) == len(pure) and 2 * len(completed) == len(finish)
    return common, thirds, a, completed, pending


def word_literals(names, word):
    return [n if bit == "1" else -n for n, bit in zip(names, word, strict=True)]


def words_of(width):
    for bits in product("01", repeat=width):
        yield "".join(bits)


def excluded_pair(width):
    return ("0" + "1" * (width - 2) + "0", "1" + "0" * (width - 2) + "1")


def direct_dependency(inputs, makers):
    c, u = inputs
    return c in makers.get(u, ()) or u in makers.get(c, ())


def prior_missing_words(history, lists):
    with Solver(name="glucose4", bootstrap_with=formulas(history)) as sat:
        out = [tuple(word for word in words_of(len(names)) if not sat.solve(assumptions=word_literals(names, word)))
               for names in lists]
    for names, (first, second) in zip(lists, out, strict=True):
        assert len(first) == len(second) == len(names) and all(a != b for a, b in zip(first, second, strict=True))
    return out


def recover_requirements(lists, missing, common, thirds, finishing, makers):
    """Inputs are only the old projections and the unmarked physical makers."""
    old = set().union(*map(set, lists))
    a, = common & old
    assert a == finishing and all(a in names for names in lists)
    outputs = []
    for names, (first, second) in zip(lists, missing, strict=True):
        chosen = []
        for word in (first, second):
            value = word[names.index(a)]
            h, = [n for n, bit in zip(names, word, strict=True) if n != a and bit == value]
            chosen.append(h)
        assert len(set(chosen)) == 1
        outputs.append(chosen[0])
    assert len(set(outputs)) == 2
    selected_names = set()
    for name in old - {a, *outputs}:
        assert name in makers
        inputs = makers[name]
        if not inputs <= thirds and not direct_dependency(inputs, makers):
            selected_names.add(name)
    initial, = thirds & set().union(*(makers[n] for n in selected_names))
    return a, tuple(outputs), initial, selected_names


@lru_cache(maxsize=None)
def knotlab(words):
    width = len(words[0])
    variables = tuple(f"p{i}" for i in range(width))
    relation = Relation(variables, frozenset(tuple(bit == "1" for bit in word) for word in words))
    result = check_knot(relation, variables[:-1], variables[-1])
    assert result.is_knot and result.minimum_width == width
    assert all(len({w[:i] + w[i + 1:] for w in words}) == 2**(width - 1) for i in range(width))
    return {"K1": result.binding, "K2": result.loss_on_erasure, "K3": result.coexistence, "width": width}


def binding(sat, names):
    if len(set(names)) != len(names):
        return {"result": "repeated name"}
    missing = excluded_pair(len(names))
    admitted_at_exclusions = [word for word in missing if sat.solve(assumptions=word_literals(names, word))]
    if admitted_at_exclusions:
        return {"result": "specified word admitted", "admitted_at_exclusions": admitted_at_exclusions}
    keep = []
    absent = []
    for word in words_of(len(names)):
        if word in missing:
            continue
        if sat.solve(assumptions=word_literals(names, word)):
            keep.append(word)
        else:
            absent.append(word)
    if absent:
        return {"result": "additional missing words", "extra_missing_words": absent}
    return {"result": "match", "word_count": len(keep), "missing": missing, "knotlab": knotlab(tuple(keep))}


def ancestors(name, makers):
    found = set()
    todo = list(makers.get(name, ()))
    while todo:
        parent = todo.pop()
        if parent not in found:
            found.add(parent)
            todo.extend(makers.get(parent, ()))
    return found


def score(names, actual):
    if not names:
        return "empty match" if actual else "correct absence"
    if len(names) > 1:
        return "ambiguous"
    return "right" if set(names) == actual else "wrong"


def source_witness(history, common, a, thirds, makers, observed):
    b, = common - {a}
    names = {name for row in history for name in row}
    private = names - common - thirds - set(makers)
    high = {b, *private}

    def holds(ones):
        return all(0 < sum(n in ones for n in row) < 3 for row in history)

    assert holds(high)
    signals = {name for queries in observed.values() for query in queries.values()
               if query["result"] == "match" for name in query["names"]}
    assert signals <= {a, *thirds, *makers}
    assert all(holds(high ^ {name}) for name in signals)
    return sorted(signals)


def scan_stage(history, lists, missing, start, t, details):
    common, thirds, finishing, makers, pending = raw_makers(history)
    a, old_outputs, initial, previous = recover_requirements(lists, missing, common, thirds, finishing, makers)
    old = set().union(*map(set, lists))
    candidates = set(makers) - old
    chosen = {}
    observed = {}
    tally = Counter()
    with Solver(name="glucose4", bootstrap_with=formulas(history)) as sat:
        for c in sorted(candidates):
            attempts = {}
            for w in sorted(makers[c]):
                names = (a, initial, *sorted(previous), w, c)
                test = binding(sat, names)
                tally[test["result"]] += 1
                if test["result"] == "match":
                    chosen.setdefault(c, []).append(w)
                if c in details or test["result"] == "match":
                    test["names"] = names
                    attempts[w] = test
            if attempts:
                observed[c] = attempts

    # Ground truth is read only after evaluating the evidence test.
    reader = read_knots(history, seed_count=start)
    assert reader.error is None and len(reader.assignments) == 1
    decoded = reader.assignments[0]
    assert decoded.a == a and set(decoded.producers) == set(makers) and set(decoded.unfinished) == set(pending)
    assert all(set(p.inputs) == makers[c] for c, p in decoded.producers.items())
    assert all(set(p.inputs) == pending[d] for d, p in decoded.unfinished.items())
    h = old_outputs[-1]
    assert ("H", t + 1, 0) not in set(decoded.signals.values()) | {p.target for p in decoded.unfinished.values()}
    actual = {n for n in candidates if frozenset((h, n)) in reader.pairs}
    full = set(chosen)
    direct_alone = {c for c in candidates if not direct_dependency(makers[c], makers)}
    filters = {"whole_binding": full,
               "whole_and_independent_immediate_inputs": full & direct_alone,
               "whole_and_no_matching_immediate_input": {c for c in full if not makers[c] & full},
               "whole_and_no_matching_ancestor": {c for c in full if not ancestors(c, makers) & full},
               "direct_independence_alone": direct_alone}
    flipped_names = source_witness(history, common, a, thirds, makers, observed)
    return {"earlier_requirements": {"a": a, "initial": initial, "earlier_products": sorted(previous),
                                     "earlier_outputs": old_outputs},
            "complete_candidates": sorted(candidates), "pending_private_names": sorted(pending),
            "candidate_input_checks": sum(tally.values()), "input_results": dict(tally),
            "whole_witnesses": chosen, "focal_and_successful_tests": observed,
            "actual_eligible": sorted(actual),
            "individually_flippable_at_common_solution": flipped_names,
            "filters": {label: {"survivors": sorted(names), "score": score(names, actual)} for label, names in filters.items()}}


def permuted(stages, lists, seed):
    names = sorted({name for history in stages.values() for row in history for name in row})
    moved = names.copy()
    rng = Random(seed)
    rng.shuffle(moved)
    ren = dict(zip(names, moved, strict=True))
    alternate = {}
    for label, history in stages.items():
        rows = [tuple(ren[name] for name in row[::-1]) for row in history]
        rng.shuffle(rows)
        alternate[label] = rows
    return ren, alternate, [tuple(ren[name] for name in old[::-1]) for old in lists]


def compare_actual_words(first, second, renaming):
    assert set(second) == {renaming[n] for n in first}
    word_fields = {"admitted_at_exclusions", "extra_missing_words", "missing"}
    for name, tests in first.items():
        changed = second[renaming[name]]
        assert set(changed) == {renaming[n] for n in tests}
        for w, before in tests.items():
            after = changed[renaming[w]]
            old_names = tuple(renaming[n] for n in before["names"])
            assert Counter(old_names) == Counter(after["names"])
            assert {k: v for k, v in before.items() if k not in word_fields | {"names"}} == {
                k: v for k, v in after.items() if k not in word_fields | {"names"}}
            column = [old_names.index(n) for n in after["names"]]
            for key in word_fields & before.keys():
                transported = sorted("".join(word[j] for j in column) for word in before[key])
                assert transported == sorted(after[key])


def run(start, t):
    trace, lists, stages, focal = stage_plan(start, t)
    verified = legal_prefixes(stages, start)
    missing = prior_missing_words(stages["pre_x_finish"], lists)
    ren, other, other_lists = permuted(stages, lists, 744 + start + t)
    other_missing = prior_missing_words(other["pre_x_finish"], other_lists)
    roles = {label: {"name": trace.name(tag), "tag": tag, "actual_writes": trace.birth[tag].knots}
             for label, tag in focal.items()}
    details = {entry["name"] for entry in roles.values()}
    expected_products = {trace.name(selected(1 << n)[2]) for n in range(t.bit_length() - 1)}
    data = {}
    for label, history in stages.items():
        first = scan_stage(history, lists, missing, start, t, details)
        second = scan_stage(other[label], other_lists, other_missing, start, t, {ren[n] for n in details})
        recover = first["earlier_requirements"]
        assert recover["a"] == trace.a and recover["initial"] == trace.name(("A", 1, 5))
        assert set(recover["earlier_products"]) == expected_products
        assert recover["earlier_outputs"] == (trace.name(("H", t // 2, 0)), trace.name(("H", t, 0)))
        x = roles["x"]["name"]
        assert first["actual_eligible"] == ([] if label == "pre_x_finish" else [x])
        assert second["earlier_requirements"] == {"a": ren[recover["a"]], "initial": ren[recover["initial"]],
                                                  "earlier_products": sorted(ren[n] for n in recover["earlier_products"]),
                                                  "earlier_outputs": tuple(ren[n] for n in recover["earlier_outputs"])}
        for key in ("complete_candidates", "actual_eligible", "pending_private_names",
                    "individually_flippable_at_common_solution"):
            assert second[key] == sorted(ren[n] for n in first[key])
        assert second["input_results"] == first["input_results"]
        assert second["whole_witnesses"] == {ren[c]: sorted(ren[w] for w in names)
                                             for c, names in first["whole_witnesses"].items()}
        compare_actual_words(first["focal_and_successful_tests"], second["focal_and_successful_tests"], ren)
        for key, outcome in first["filters"].items():
            assert second["filters"][key] == {"survivors": sorted(ren[n] for n in outcome["survivors"]),
                                               "score": outcome["score"]}
        data[label] = {"physical_knots": len(history), **first, "renaming_checked": True}
    return {"T": t, "start": start, "prior_lists": lists, "prior_missing_words": missing, "focal": roles,
            "checked_noninitial_writes": verified, "stages": data}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--T", type=int, nargs="+", choices=(4, 8, 16), default=(4, 8, 16))
    parser.add_argument("--starts", type=int, nargs="+", choices=(5, 6), default=(5, 6))
    args = parser.parse_args()
    print(json.dumps([run(start, t) for t, start in product(args.T, args.starts)], indent=2))
