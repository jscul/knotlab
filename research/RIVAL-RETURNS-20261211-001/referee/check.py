"""Read the substitution and its controls directly on the literal knots."""

import argparse
import hashlib
import json
import os
import pathlib
import subprocess
import sys
from functools import cache
from itertools import product

from pysat.solvers import Solver

ROOT = pathlib.Path(__file__).resolve().parents[3]
SOURCE = ROOT / "research" / "PRODUCT-HELPER-20261211-001"
sys.path[:0] = [str(SOURCE / "referee"), str(SOURCE / "finite")]
from reader import read_knots  # noqa: E402
from replay import Trace, selected, shifted  # noqa: E402


def model(rows):
    return Solver(name="minisat22", bootstrap_with=[tuple(sign * v for v in row)
                                                    for row in rows for sign in (1, -1)])


def literals(names, bits):
    return [v if bit else -v for v, bit in zip(names, bits, strict=True)]


def possible(solver, names, bits):
    return solver.solve(assumptions=literals(names, bits))


def all_words(width):
    return set(product((0, 1), repeat=width))


def text_words(words):
    return sorted("".join(map(str, word)) for word in words)


def digest(words):
    return hashlib.sha256("\n".join(text_words(words)).encode("ascii")).hexdigest()


def prefix(trace, end):
    end_name = trace.name(end)
    return {knot for knot in trace.raw if max(knot) <= end_name}


def interior(p, i):
    e, j, _ = selected(p)
    return (f"R{e}", p + i, j - i * (j // p))


def powers(t):
    return [1 << k for k in range(t.bit_length())]


def guide_v(t):
    return ("V", t, selected(t)[1])


def hidden_list(trace, t, restart=None):
    if restart is None:
        premises = [("H", 1, 0), ("A", 1, 5), *(guide_v(p) for p in (1, 2, 4))]
        start = 1
    else:
        premises = [("H", 4, 0), guide_v(4), restart]
        start = 4
    premises.extend(interior(p, i) for p in powers(t) if start <= p < t for i in range(1, min(p, 3)))
    blocks = (*premises, ("H", t + 1, 0), interior(t, 1), ("H", t + 2, 0))
    names = tuple(map(trace.name, blocks))
    assert len(set(names)) == len(names)
    return names


def projected_conditions(word, a, require_first):
    values = [bit ^ a for bit in word]
    *s, u, d, w = values
    return (not require_first or not all(s) or u) and (not (u and d) or w)


def read_signed(raw, a_name, names, require_first):
    words = all_words(len(names))
    with model(raw) as solver:
        by_a = [{word for word in words if possible(solver, (a_name, *names), (a, *word))} for a in (0, 1)]
    assert by_a == [{word for word in words if projected_conditions(word, a, require_first)} for a in (0, 1)], names
    allowed = by_a[0] | by_a[1]
    absent = words - allowed
    if require_first:
        first = (0,) * (len(names) - 3) + (1, 1, 0)
        assert absent == {first, tuple(1 - bit for bit in first)}
        check_knot(len(names), tuple(text_words(absent)))
    else:
        assert not absent
    return {"names": names, "width": len(names), "allowed": len(allowed), "allowed_at_a_0_a_1": list(map(len, by_a)),
            "sha256_at_a_0_a_1": list(map(digest, by_a)), "missing": text_words(absent),
            "canonical_checked": require_first}, absent


@cache
def check_knot(width, missing):
    variables = [f"v{i}" for i in range(width)]
    cnf = ";".join(" ".join(v if b == "0" else "~" + v for v, b in zip(variables, row, strict=True))
                   for row in missing)
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools"))
    result = json.loads(subprocess.check_output([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
                                                "--loops", *variables[:-1], "--contact", variables[-1], "--json"],
                                               env=env, cwd=ROOT))
    assert result["is_knot"] and result["minimum_width"] == width and len(result["allowed"]) == 2 ** width - 2
    assert set(result["allowed"]) == set(text_words(all_words(width))) - set(missing)


def replacement(row, old, new):
    assert old in row and new not in row
    return tuple(new if v == old else v for v in row)


def redirected(trace):
    x = selected(4)[2]
    v, y = trace.birth[x].inputs
    y_before = trace.birth[y].inputs[0]
    v_before = trace.birth[v].inputs[0]
    w1 = shifted(x)
    x_claim = trace.birth[x].knots[0]
    w1_claim = trace.birth[w1].knots[0]
    y_name, yp_name, v_name, vp_name = map(trace.name, (y, y_before, v, v_before))
    x_rival = replacement(x_claim, y_name, yp_name)
    w1_rival = replacement(w1_claim, y_name, yp_name)
    maps = {"A": {}, "B": {x_claim: x_rival}, "C": {x_claim: x_rival, w1_claim: w1_rival},
            "V_predecessor": {x_claim: replacement(x_claim, v_name, vp_name)}}
    return (x, v, y, y_before, v_before, w1), maps


def copies(rows, maps):
    result = {copy: {mapping.get(row, row) for row in rows} for copy, mapping in maps.items()}
    assert all(len(raw) == len(rows) and all(len(set(knot)) == 3 for knot in raw) for raw in result.values())
    return result


def score(trace, core, x, v, y, y_before, v_before, w1):
    orig = sorted(trace.raw, key=max)
    x_claim = trace.birth[x].knots[0]
    before_x = orig[:orig.index(x_claim)]
    read = read_knots(before_x, seed_count=core)
    assert len(read.assignments) == 1
    x_pair = frozenset(map(trace.name, (v, y)))
    y_rival = frozenset(map(trace.name, (v, y_before)))
    v_rival = frozenset(map(trace.name, (v_before, y)))
    assert x_pair in read.pairs and {y_rival, v_rival}.isdisjoint(read.pairs)
    checks = (x, ("H", 5, 0), ("Q0", 4, 20), w1)
    for target in checks:
        for knot in trace.birth[target].knots:
            assert frozenset(knot[:2]) in read_knots(orig[:orig.index(knot)], seed_count=core).pairs
    w1_claim = trace.birth[w1].knots[0]
    before_w1 = read_knots(orig[:orig.index(w1_claim)], seed_count=core)
    w1_rival = frozenset(map(trace.name, (x, y_before)))
    assert len(before_w1.assignments) == 1 and w1_rival not in before_w1.pairs
    return {"actual_X4_pair": sorted(x_pair), "refused_arrival_replacement": sorted(y_rival),
            "refused_V_replacement": sorted(v_rival), "actual_X4_advance_pair": sorted(w1_claim[:2]),
            "refused_advance_replacement_on_original_prefix": sorted(w1_rival),
            "actual_X4_H5_Q4_and_first_X4_advance_writes_checked": True}


def cuts(trace, t, y, y_before):
    groups = {}
    for p in powers(t):
        e, j, x = selected(p)
        blocks = {"X": x, "H_use": ("H", p + 1, 0), "Q_use": (f"Q{e}", p, j)}
        groups.update({f"{kind}_{p}": trace.birth[block].knots for kind, block in blocks.items()})
    groups["Y_at_4"] = trace.birth[y].knots
    groups["Y_predecessor_at_4"] = trace.birth[y_before].knots
    return groups


def score_omissions(raw, mapping, groups, a_name, names, missing, copy, t):
    result = {}
    for label, two_knots in groups.items():
        predicted_release = not label.startswith("Q_use")
        if label == "Y_at_4":
            predicted_release = copy == "A" or (copy == "B" and t > 4)
        observed = []
        for original in two_knots:
            row = mapping.get(original, original)
            assert row in raw
            with model(raw - {row}) as solver:
                available_a = [[a for a in (0, 1) if possible(solver, (a_name, *names), (a, *word))]
                               for word in sorted(missing)]
            assert all(bool(choices) == predicted_release for choices in available_a), (copy, t, label, available_a)
            assert available_a[1] == sorted(1 - a for a in available_a[0])
            observed.append({"omitted_knot": row, "a_values_for_each_old_missing_word": available_a})
        result[label] = {"all_words_released": predicted_release, "per_knot": observed}
    return result


def small_readings(trace, v, y, y_before, w1, maps):
    out = trace.name(w1)
    raw = prefix(trace, w1)
    result = {}
    for copy, rows in copies(raw, maps).items():
        if copy == "V_predecessor":
            continue
        views = {}
        for label, observed in (("Y", y), ("predecessor", y_before)):
            names = (trace.a, trace.name(v), trace.name(observed), out)
            with model(rows) as solver:
                forbidden = {word for word in all_words(4) if not possible(solver, names, word)}
            predicted = {(0, 1, 1, 0), (1, 0, 0, 1)} if (copy, label) in (("A", "Y"), ("C", "predecessor")) else set()
            assert forbidden == predicted
            if forbidden:
                check_knot(4, tuple(text_words(forbidden)))
            views[label] = {"names": names, "allowed": 16 - len(forbidden), "missing": text_words(forbidden)}
        result[copy] = views
    return result


def run(core, targets):
    trace = Trace(cyclic=core == 5).line(max(targets).bit_length() + 1)
    (x, v, y, y_before, v_before, w1), maps = redirected(trace)
    verdict = score(trace, core, x, v, y, y_before, v_before, w1)
    for mapping in maps.values():
        for old, new in mapping.items():
            earlier = {n for knot in trace.raw if max(knot) < old[-1] for n in knot}
            assert new[-1] == old[-1] and set(new[:2]) <= earlier
    result = {"core": core, "literal_names": dict(zip(("X4", "V4", "Y4", "Y4_predecessor", "V4_predecessor", "first_X4_advance"),
                                                       map(trace.name, (x, v, y, y_before, v_before, w1)), strict=True)),
              "eligibility_on_original_prefixes": verdict,
              "substitutions": {copy: sorted(mapping.items()) for copy, mapping in maps.items()},
              "small_readings": small_readings(trace, v, y, y_before, w1, maps), "targets": {}}
    for t in targets:
        raw = prefix(trace, ("H", t + 2, 0))
        names = hidden_list(trace, t)
        assert len(names) == 2 * (t.bit_length() - 1) + 5
        groups = cuts(trace, t, y, y_before)
        tables = {}
        for copy, rows in copies(raw, maps).items():
            assert set(maps[copy]) <= raw or (copy == "C" and t == 4)
            info, missing = read_signed(rows, trace.a, names, require_first=(copy != "V_predecessor"))
            tables[copy] = {"knots_in_copy": len(rows), "substitutions_present": len(maps[copy].keys() & raw),
                            "hidden_reading": info}
            if copy == "V_predecessor":
                continue
            tables[copy]["omissions"] = score_omissions(rows, maps[copy], groups, trace.a, names, missing, copy, t)
            if t > 4:
                restarted = {}
                for label, observed in (("Y", y), ("predecessor", y_before)):
                    other_names = hidden_list(trace, t, restart=observed)
                    required = (copy, label) in (("A", "Y"), ("C", "predecessor"))
                    restarted[label], _ = read_signed(rows, trace.a, other_names, require_first=required)
                tables[copy]["restarted"] = restarted
        assert tables["A"]["hidden_reading"] == tables["B"]["hidden_reading"] == tables["C"]["hidden_reading"]
        result["targets"][t] = tables
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    cores = (5,) if args.pilot else (5, 6)
    targets = (4,) if args.pilot else (4, 8, 16)
    print(json.dumps([run(core, targets) for core in cores], sort_keys=True, separators=(",", ":")))
