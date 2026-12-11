"""Challenge each exclusion on actual written uses, including two ways to make Q."""
import argparse
from collections import defaultdict
from itertools import permutations
import json
from pathlib import Path
from random import Random
from runpy import run_path

from pysat.solvers import Solver

earlier = Path(__file__).resolve().parents[1] / "WHOLE-CHOICE-20261211-001"
fixture = run_path(str(earlier / "repeat/check.py"))
base, binding = fixture["BASE"], fixture["BINDING"]


def read(rows):
    """No current or previous readings. All inputs are unordered knots."""
    _, seeds, a, makers, waiting = base.raw_makers(rows)

    def inputs(z):
        return makers.get(z, frozenset())

    def directly_related(left, right):
        return left in inputs(right) or right in inputs(left)

    def linked(z):
        return z in makers and directly_related(*makers[z])

    # Record all orientations that pass every check except one.
    accepted = set()
    near_misses = defaultdict(set)
    claims = list(makers.values()) + list(waiting.values())
    for pair in claims:
        for h, x in permutations(pair):
            if h not in makers or x not in makers:
                continue
            nonlinked = [v for v in inputs(h) if v in makers and not linked(v)]
            if not nonlinked or not all(map(linked, inputs(x))):
                continue
            guards = {
                "neither_direct": not directly_related(h, x),
                "unmarked": not (linked(h) or linked(x)),
                "completed_input": any(inputs(z) - seeds for z in nonlinked),
            }
            failed = [key for key, ok in guards.items() if not ok]
            if not failed:
                accepted.add((h, x))
            if len(failed) == 1:
                near_misses[failed[0]].add((h, x))

    # The common finishing name, two original readings, and the current set.
    starts = []
    for h, x in accepted:
        for u, v in permutations(inputs(h)):
            if len(inputs(u) & seeds) == 2 and len(inputs(v) & seeds) == 1:
                starts.append((h, x, u, v))
    (h2, x2, h1, x1), = starts
    initial, = inputs(x1) & seeds
    h3, = [r for r in makers if inputs(r) == {h2, x2}]
    (h4, r3), = [(r, next(iter(inputs(r) - {h3}))) for r in makers if h3 in inputs(r)]
    lists = [[a, h1, x1, h2], [a, h1, x1, x2, r3, h4]]
    requirements = {initial, x1} | {x for _, x in accepted}
    return {"marked_pairs": sorted(accepted), "extra_pairs": {k: sorted(v) for k, v in near_misses.items()},
            "requirements": sorted(requirements), "lists": lists}


def literal(rows):
    result = read(rows)
    with Solver(name="glucose4", bootstrap_with=base.formulas(rows)) as sat:
        result["missing"] = [binding.check_all_words(sat, names) for names in result["lists"]]
    return result


def verify_writes(rows, core, known):
    # The reference law is for scoring only. Earlier shared stages need just one check.
    for i in range(1, len(rows)):
        k = rows[i]
        key = tuple(rows[:i + 1])
        if key in known:
            continue
        assert k[2] not in set().union(*rows[:i])
        assert frozenset(k[:2]) in base.read_knots(rows[:i], seed_count=core).pairs
        known.add(key)


def history(core, via_meeting, known):
    tr = base.Trace(cyclic=core == 5).line(4, off_branch=True)
    # Q at the guide uses P for its first advance.
    tr.advance(("Q1", 8, 56))
    # Same target, two alternative makers away from the guide.
    b = tr.walk(("B", 2, 8), ("B", 4, 26))
    p = tr.walk(("P0", 4, 20), ("P0", 4, 26))
    q = ("Q0", 4, 26)
    tr.walk(("Q0", 4, 20), ("Q0", 4, 25))
    if via_meeting:
        assert tr.meet(b, p) == q
    else:
        tr.advance(("Q0", 4, 25))
    tr.advance(q)
    rows = sorted(tr.raw, key=max)
    verify_writes(rows, core, known)
    name = tr.name
    expected = [(name(("H", t, 0)), name(base.selected(t)[2])) for t in (2, 4, 8)]
    expected_sources = {name(("A", 1, 5)), name(base.selected(1)[2]), *(x for h, x in expected)}
    cases = {}
    for label, stage in (("claim", rows[:-1]), ("finish", rows)):
        shuffled = [tuple(reversed(row)) for row in stage]
        Random(217).shuffle(shuffled)
        result = literal(shuffled)
        assert result["marked_pairs"] == sorted(expected)
        assert result["requirements"] == sorted(expected_sources)
        assert result["lists"] == [list(fixture["earlier"](tr, t)) for t in (2, 4)]
        rival = result["extra_pairs"]
        assert (name(("P0", 4, 20)), name(("B", 4, 20))) in rival["completed_input"]
        assert (name(("Q1", 8, 56)), name(("P1", 8, 56))) in rival["neither_direct"]
        assert (name(("H", 7, 0)), name(("R0", 7, 5))) in rival["unmarked"]
        cases[label] = result
    assert cases["claim"] == cases["finish"]

    # No effect from the pending claim on old words. Its physical presence changes S.
    index = rows.index(tr.birth[("H", 9, 0)].knots[0])
    before, during = (literal(rows[:n]) for n in (index, index + 1))
    assert set(during["requirements"]) - set(before["requirements"]) == {expected[-1][1]}
    assert during["missing"] == before["missing"] == cases["finish"]["missing"]
    return dict(core=core, via_meeting=via_meeting, knots=len(rows),
                off_guide_inputs=tr.birth[q].knots[0][:2], off_guide_helper=rows[-2][1],
                before=before["requirements"], pending=during["requirements"], final=cases["finish"])


def main(pilot):
    out = []
    for core in ((5,) if pilot else (5, 6)):
        known = set()
        observations = [history(core, mode, known) for mode in ((True,) if pilot else (True, False))]
        if not pilot:
            assert observations[0]["final"]["requirements"] == observations[1]["final"]["requirements"]
            assert observations[0]["off_guide_helper"] != observations[1]["off_guide_helper"]
        out.append(dict(distinct_writes_checked=len(known), histories=observations))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    main(parser.parse_args().pilot)
