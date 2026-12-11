"""Compare the old relation and every eligible one-name augmentation on literal knots."""

import argparse
import json
import sys
from collections import defaultdict
from itertools import combinations, count, product
from pathlib import Path

from pysat.solvers import Solver


PREDECESSOR = Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001" / "referee"
sys.path.insert(0, str(PREDECESSOR))
from replay import Trace, selected


def powers_through(t):
    return [1 << n for n in range(t.bit_length())]


def observed_blocks(t):
    supply = [("H", 1, 0), ("A", 1, 5), ("V", 1, 5), ("V", 2, 14)]
    if t >= 4:
        supply.append(("V", 4, 20))
    for p in powers_through(t)[:-1]:
        e, j, _ = selected(p)
        supply.extend((f"R{e}", p + k, j - (5 + 2 * e) * k) for k in range(1, min(2, p - 1) + 1))
    e, j, _ = selected(t)
    return (*supply, ("H", t + 1, 0), (f"R{e}", t + 1, j - (5 + 2 * e)), ("H", t + 2, 0))


def forbidden(names):
    length = len(names) - 3
    return ("0" * length + "110", "1" * length + "001")


def assumptions(names, word):
    assert len(names) == len(word)
    return [n if bit == "1" else -n for n, bit in zip(names, word)]


def clauses(knots, mapping=None, guards=None):
    for knot in knots:
        mapped = knot if mapping is None else tuple(mapping[name] for name in knot)
        gate = [-guards[knot]] if guards is not None and knot in guards else []
        for sign in (-1, 1):
            yield [*gate, *(sign * v for v in mapped)]


def intact_projection(solver, names, expected):
    outside = []
    for bits in product("01", repeat=len(names)):
        word = "".join(bits)
        if not solver.solve(assumptions=assumptions(names, word)):
            outside.append(word)
    assert tuple(outside) == expected, (names, outside, expected)


def phases(solver, a, names, words, fixed):
    """For each excluded word, report which values of the live a now admit it."""
    result = tuple(tuple(value for value in (0, 1)
                         if solver.solve(assumptions=[*fixed, a if value else -a, *assumptions(names, word)]))
                   for word in words)
    assert result[1] == tuple(sorted(1 - value for value in result[0])), result
    return result


def roles(trace):
    info = {trace.a: {"kind": "shared", "role": "a"}, trace.b: {"kind": "shared", "role": "b"}}
    if trace.e is not None:
        info[trace.e] = {"kind": "seed helper", "role": "E"}
    for tag, name in trace.names.items():
        birth = trace.birth.get(tag)
        info[name] = {"kind": "signal", "tag": tag, "producer": "seed" if birth is None else birth.mode}
        if birth is not None:
            info[birth.knots[0][2]] = {"kind": "private", "tag": tag, "producer": birth.mode}
    assert set(info) == set(range(1, trace.next_name))
    return info


def omissions(trace, t):
    for p in powers_through(t):
        e, j, x = selected(p)
        for label, tag in (("product", x), ("H use", ("H", p + 1, 0)), ("Q control", (f"Q{e}", p, j))):
            for index, knot in enumerate(trace.birth[tag].knots, start=1):
                yield p, label, tag, index, knot


def compare(t, start):
    trace = Trace(cyclic=start == 5).line(t.bit_length() + 1, off_branch=True)
    old_blocks, late_blocks = observed_blocks(t), observed_blocks(2 * t)
    old = tuple(trace.name(tag) for tag in old_blocks)
    late = tuple(trace.name(tag) for tag in late_blocks)
    old_words, late_words = forbidden(old), forbidden(late)
    cutoff = old[-1]
    assert cutoff == trace.name(("H", t + 2, 0))
    assert max(old) == cutoff and max(late) > cutoff
    prefix = {knot for knot in trace.raw if max(knot) <= cutoff}
    assert len(prefix) == cutoff - 2
    extra = sorted(set(range(1, cutoff + 1)) - set(old))
    assert trace.a in extra and trace.b in extra and (start == 5 or trace.e in extra)
    role = roles(trace)
    n = trace.next_name - 1
    fresh = count(2 * n + 1)
    cases = list(omissions(trace, t))
    assert all(knot in prefix for *_, knot in cases)
    gates = {knot: next(fresh) for *_, knot in cases}
    assert len(gates) == len(cases)
    selectors = {name: next(fresh) for name in range(1, cutoff + 1)}
    copied = {name: n + name for name in selectors}
    assert set(copied.values()).isdisjoint(range(1, n + 1))
    old_interface = [selectors[name] for name in old]
    tail_subsets = [tail for length in range(4) for tail in combinations(old[-3:], length)]

    with Solver(name="cadical153", bootstrap_with=list(clauses(prefix))) as intact_old:
        intact_projection(intact_old, old, old_words)
    with Solver(name="cadical153", bootstrap_with=list(clauses(trace.raw))) as intact_late:
        intact_projection(intact_late, late, late_words)

    original = [*gates.values()]
    absent = ((), ())
    details = []
    # Separate raw observations from repairs. The latter always conjoin one
    # intact prefix on a second set of names, sharing exactly the interface.
    with Solver(name="cadical153", bootstrap_with=list(clauses(trace.raw, guards=gates))) as raw, \
         Solver(name="cadical153", bootstrap_with=list(clauses(trace.raw, guards=gates))) as repair:
        repair.append_formula(list(clauses(prefix, mapping=copied)))
        for name, select in selectors.items():
            other = copied[name]
            repair.add_clause([-select, -name, other])
            repair.add_clause([-select, name, -other])
        # Turning the omitted row back on returns the original physical system.
        assert phases(raw, trace.a, old, old_words, original) == absent
        restored_write = phases(raw, trace.a, late, late_words, original)
        assert restored_write == absent

        for p, label, target, index, knot in cases:
            damaged = [gate if k != knot else -gate for k, gate in gates.items()]
            raw_old = phases(raw, trace.a, old, old_words, damaged)
            raw_late = phases(raw, trace.a, late, late_words, damaged)
            released = label != "Q control"
            assert all(bool(group) == released for group in (*raw_old, *raw_late))
            anchored = [*damaged, *old_interface]
            assert phases(repair, trace.a, old, old_words, anchored) == absent
            base = phases(repair, trace.a, late, late_words, anchored)
            groups = defaultdict(list)
            for name in extra:
                # Every unused selector may be false, so only this equality
                # and the shared old names restrict the repaired reading.
                mask = phases(repair, trace.a, late, late_words, [*anchored, selectors[name]])
                assert all(set(after) <= set(before) for after, before in zip(mask, base))
                groups[mask].append(name)
            success = groups.get(absent, []) if released else []
            erasures = {}
            successful_tails = {}
            for name in success:
                erasures[name] = {omitted: phases(repair, trace.a, late, late_words,
                                                [*damaged, selectors[name],
                                                 *(selectors[v] for v in old if v != omitted)])
                                  for omitted in old}
                if set(knot) <= set(old) | {name}:
                    with Solver(name="cadical153", bootstrap_with=list(clauses(prefix))) as intact_old:
                        intact_projection(intact_old, knot, ("000", "111"))
                    erasures[name]["matching_omitted_triple_alone"] = phases(
                        repair, trace.a, late, late_words, [*damaged, *(selectors[n] for n in knot)])
                    assert erasures[name]["matching_omitted_triple_alone"] == absent
                if label == "H use":
                    # The preceding single erasures show that any sufficient
                    # proper part must keep S. Exhaust all subsets of U,D,W.
                    assert all(erasures[name][s] != absent for s in old[:-3])
                    tested = [(tail, phases(repair, trace.a, late, late_words,
                                            [*damaged, selectors[name],
                                             *(selectors[v] for v in (*old[:-3], *tail))]))
                              for tail in tail_subsets]
                    successful_tails[name] = [tail for tail, mask in tested if mask == absent]
            result = {"p": p, "kind": label, "target": target, "knot_number": index, "knot": knot,
                      "raw_old_live_a": raw_old, "raw_late_live_a": raw_late,
                      "with_old_live_a": base, "restoring_write_live_a": restored_write,
                      "extras_changing_old_result": [
                          {"late_live_a": mask, "extra_names": names}
                          for mask, names in sorted(groups.items()) if mask != base],
                      "strict_successful_extras": success,
                      "one_name_erasures_from_successful_augmented_reading": erasures,
                      "sufficient_tail_subsets_with_all_S_and_extra": successful_tails}
            details.append(result)

    return {"T": t, "initial_knots": start, "late_knots": len(trace.raw), "late_total_names": n,
            "cutoff_W_name_inclusive": cutoff, "prefix_knots": len(prefix),
            "old": [{"name": name, "tag": tag} for tag, name in zip(old_blocks, old)],
            "late": [{"name": name, "tag": tag} for tag, name in zip(late_blocks, late)],
            "old_missing_words": old_words, "late_missing_words": late_words,
            "intact_projection_words_tested": (1 << len(old)) + (1 << len(late)),
            "eligible_extras": {name: role[name] for name in extra},
            "omissions": details}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--T", nargs="+", type=int, choices=(2, 4, 8), default=[2, 4, 8])
    parser.add_argument("--starts", nargs="+", type=int, choices=(5, 6), default=[5, 6])
    args = parser.parse_args()
    print(json.dumps([compare(t, n) for t, n in product(args.T, args.starts)], indent=2))
