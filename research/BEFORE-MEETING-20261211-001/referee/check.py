"""Read hypothetical pairs on the literal physical knots of the four prefixes."""

import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import random
import subprocess
import sys
from itertools import combinations, permutations, product

from pysat.solvers import Solver

RESEARCH = pathlib.Path(__file__).resolve().parents[2]
ROOT = RESEARCH.parent
SOURCE = RESEARCH / "WRITTEN-CHOICES-20261211-001" / "referee" / "check.py"
SPEC = importlib.util.spec_from_file_location("earlier_static_decoder", SOURCE)
DECODER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = DECODER
SPEC.loader.exec_module(DECODER)


def model(rows):
    return Solver(name="minisat22", bootstrap_with=[tuple(sign * v for v in row)
                                                    for row in rows for sign in (-1, 1)])


def reads(solver, names):
    return {bits for bits in product((0, 1), repeat=len(names))
            if solver.solve(assumptions=[v if b else -v for v, b in zip(names, bits, strict=True)])}


def omitted(width, swap=False):
    ends = (0, 1) if swap else (1, 0)
    miss = (0,) + (1,) * (width - 3) + ends
    return {miss, tuple(1 - bit for bit in miss)}


def old_arrows(raw, a, requirements, candidates):
    prefix = [-a, *sorted(requirements)]
    arrows = set()
    with model(raw) as solver:
        for w, c in permutations(sorted(candidates), 2):
            if solver.solve(assumptions=[*prefix, w, -c]):
                continue
            if not solver.solve(assumptions=[*prefix, -w, -c]):
                continue
            names = (a, *sorted(requirements), w, c)
            words = set(product((0, 1), repeat=len(names)))
            if words - reads(solver, names) == omitted(len(names)):
                arrows.add((w, c))
    return arrows


def locate(w, makers):
    remembered = None
    steps = 0
    while w in makers:
        p, q = makers[w]
        links = [(old, new) for old, new in ((p, q), (q, p)) if old in makers.get(new, ())]
        if len(links) != 1:
            return (remembered, steps) if not links and remembered in makers else (None, steps)
        (remembered, w), = links
        steps += 1
        assert steps <= len(makers)
    return (remembered, steps) if remembered in makers else (None, steps)


def mark(v, makers):
    if v not in makers:
        return False
    p, q = makers[v]
    return p in makers.get(q, ()) or q in makers.get(p, ())


def would_pass_local(h, z, makers):
    return (h in makers and z in makers and not mark(h, makers) and not mark(z, makers)
            and h not in makers[z] and z not in makers[h]
            and all(mark(v, makers) for v in makers[z])
            and any(v in makers and not mark(v, makers) and makers[v] & makers.keys() for v in makers[h]))


def added_trial(raw, pattern, requirements, pair, arrows):
    a = pattern.finishing
    old_makers = pattern.makers
    names = {v for row in raw for v in row}
    d, z = max(names) + 1, max(names) + 2
    u, v = sorted(pair)
    proposal = [(u, v, d), (d, a, z)]
    extended = [*raw, *proposal]
    parsed = DECODER.decode(extended)
    assert parsed.makers == {**old_makers, z: frozenset(pair)}
    assert all(parsed.claims[k] == value for k, value in pattern.claims.items())
    base_names = (a, *sorted(requirements))
    width = len(base_names) + 2
    all_words = set(product((0, 1), repeat=width))
    incoming = set(arrows)
    actual_words = {}
    with model(extended) as solver:
        for w in sorted(old_makers.keys() - requirements):
            shown = (*base_names, w, z)
            words = reads(solver, shown)
            actual_words[w] = words
            missing = all_words - words
            if missing == omitted(width):
                incoming.add((w, z))
            if missing == omitted(width, swap=True):
                incoming.add((z, w))

    ends = {c for _, c in incoming}
    survivors = ends - {c for w, c in incoming if w in ends}
    predecessors = sorted(w for w, c in incoming if c == z)
    h = None
    steps = None
    if survivors == {z} and len(predecessors) == 1:
        h, steps = locate(predecessors[0], parsed.makers)
    return {"proposed_inputs": [u, v], "proposed_knots": proposal, "new_product": z,
            "arrows": sorted(incoming), "survivors": sorted(survivors), "witnesses_for_new": predecessors,
            "located_partner": h, "steps_locating_partner": steps,
            "stricter_test_passed": h is not None, "passes_local_test_for_H_use": would_pass_local(h, z, parsed.makers)}, actual_words


def show_words(words):
    return sorted("".join(map(str, bits)) for bits in words)


def digest(words):
    return hashlib.sha256("\n".join(show_words(words)).encode("ascii")).hexdigest()


def knotlab(width, exemplars):
    variables = [f"v{i}" for i in range(width)]
    exclusions = show_words(exemplars)
    cnf = ";".join(" ".join(v if b == "0" else "~" + v for v, b in zip(variables, row, strict=True))
                   for row in exclusions)
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools"))
    result = json.loads(subprocess.check_output([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
                                                "--loops", *variables[:-1], "--contact", variables[-1], "--json"],
                                               env=env, cwd=ROOT))
    assert result["is_knot"] and result["minimum_width"] == width and len(result["allowed"]) == 2 ** width - 2
    assert set(result["allowed"]) == {"".join(s) for s in product("01", repeat=width)} - set(exclusions)
    return {"width": width, "allowed": len(result["allowed"]), "missing": exclusions, "K1_K2_K3": True}


def relabel(raw, pattern, requirements, pair, arrows, exemplar, old_words):
    names = sorted({v for row in raw for v in row})
    moved = names[:]
    rng = random.Random(202612120407)
    rng.shuffle(moved)
    rename = dict(zip(names, moved, strict=True))
    inverse = dict(zip(moved, names, strict=True))
    rows = [tuple(rename[v] for v in reversed(row)) for row in raw]
    rng.shuffle(rows)
    other = DECODER.decode(rows)
    assert other.finishing == rename[pattern.finishing]
    assert other.makers == {rename[c]: frozenset(rename[v] for v in ps) for c, ps in pattern.makers.items()}
    s, _ = DECODER.requirements(other, DECODER.local_uses(other))
    assert s == {rename[v] for v in requirements}
    controls = {(rename[w], rename[c]) for w, c in arrows}
    trial, words = added_trial(rows, other, s, {rename[p] for p in pair}, controls)
    inverse[trial["new_product"]] = exemplar["new_product"]
    assert sorted((inverse[w], inverse[c]) for w, c in trial["arrows"]) == exemplar["arrows"]
    assert [inverse[c] for c in trial["survivors"]] == exemplar["survivors"]
    assert inverse[trial["located_partner"]] == exemplar["located_partner"]
    from_old_order = {name: i for i, name in enumerate(sorted(requirements), 1)}
    translated_order = [from_old_order[inverse[n]] for n in sorted(s)]
    permutation = [0, *translated_order, len(s) + 1, len(s) + 2]
    for w, old in old_words.items():
        assert {tuple(value[i] for i in permutation) for value in old} == words[rename[w]]


def run(core, t):
    tr = DECODER.Trace(cyclic=core == 5).line(t.bit_length())
    _, _, x = DECODER.selected(t)
    v, y = tr.birth[x].inputs
    vp, _ = tr.birth[v].inputs
    yp, _ = tr.birth[y].inputs
    h = tr.name(("H", t, 0))
    private = tr.birth[x].knots[0][-1]
    raw = sorted((row for row in tr.raw if max(row) < private), key=max)
    pattern = DECODER.decode(raw)
    ancestor = DECODER.ancestry_uses(pattern)
    direct = DECODER.local_uses(pattern)
    assert ancestor == direct
    roots, start = DECODER.requirements(pattern, direct)
    assert roots == {tr.name(("A", 1, 5)), *(tr.name(DECODER.selected(1 << n)[2]) for n in range(t.bit_length() - 1))}
    assert pattern.finishing == tr.a and len(pattern.original) == core
    assert tr.name(vp) in pattern.makers[tr.name(v)] and tr.name(yp) in pattern.makers[tr.name(y)]
    tested = {
        "actual": (v, y), "Y_predecessor": (v, yp), "V_predecessor": (vp, y),
        "both_predecessors": (vp, yp), "next_V_advance": (v, vp),
    }

    offered = DECODER.read_knots(raw, seed_count=core)
    assert len(offered.assignments) == 1
    assert set(offered.assignments[0].producers) == set(pattern.makers)
    occupied = {claim.inputs for claim in pattern.claims.values()}
    available = set(pattern.makers)
    pool = {frozenset(pair) for pair in combinations(available, 2)} - occupied
    arrows = old_arrows(raw, pattern.finishing, roots, available - roots)
    assert not arrows

    result = {}
    word_sets = {}
    for label, inputs in tested.items():
        pair = {tr.name(v) for v in inputs}
        assert frozenset(pair) in pool
        info, words = added_trial(raw, pattern, roots, pair, arrows)
        info["actual_offer"] = frozenset(pair) in offered.pairs
        result[label] = info
        word_sets[label] = words
        if label != "next_V_advance":
            witness = tr.name(vp if label in ("V_predecessor", "both_predecessors") else v)
            assert info["located_partner"] == h and info["witnesses_for_new"] == [witness]
            assert info["stricter_test_passed"] and info["passes_local_test_for_H_use"]
            assert info["arrows"] == [(witness, info["new_product"])]
            assert info["actual_offer"] == (label == "actual")
        else:
            assert not info["arrows"] and not info["stricter_test_passed"]
            assert info["actual_offer"]

    fixed_v = word_sets["actual"]
    assert fixed_v == word_sets["Y_predecessor"]
    assert word_sets["actual"] != word_sets["V_predecessor"]
    # With z opposite a, every old assignment extends through both new knots.
    # Every ordering with z in the premise position is a transpose of one checked above.
    width = len(roots) + 3
    shape = set(product((0, 1), repeat=width)) - fixed_v[tr.name(v)]
    assert shape == omitted(width)
    canonical = knotlab(width, shape)

    actual = raw[:]
    for row in tr.birth[x].knots:
        fresh_pair = DECODER.read_knots(actual, seed_count=core)
        assert frozenset(row[:2]) in fresh_pair.pairs
        actual.append(row)
    assert frozenset((h, tr.name(x))) in DECODER.read_knots(actual, seed_count=core).pairs
    assert {frozenset(row) for row in tr.birth[x].knots} == {frozenset(row) for row in result["actual"]["proposed_knots"]}
    relabel(raw, pattern, roots, {tr.name(v), tr.name(yp)}, arrows, result["Y_predecessor"], word_sets["Y_predecessor"])

    return {"core": core, "T": t, "knots": len(raw), "finishing_name": pattern.finishing,
            "recovered_S": sorted(roots), "recovered_start": start, "scored_H": h, "actual_X": tr.name(x),
            "observed_completed": sorted(available - roots), "completed_population": len(available),
            "pairs_before_exclusions": len(available) * (len(available) - 1) // 2,
            "occupied_completed_pairs": len(occupied & {frozenset(p) for p in combinations(available, 2)}),
            "admitted_trials_in_full_population": len(pool), "actual_complete_offer_menu": sorted(map(sorted, offered.pairs)),
            "trial_results": result, "canonical_actual_and_rivals": canonical,
            "old_ordered_pairs_checked": len(available - roots) * (len(available - roots) - 1),
            "fixed_V_equal_named_tables": {w: {"words": len(word_sets_for_w), "sha256": digest(word_sets_for_w)}
                                            for w, word_sets_for_w in fixed_v.items()},
            "fixed_V_equal_for_z_as_end_or_extra_input": True, "actual_both_writes_validated": True,
            "relabel_and_shuffle_preserved_rival_readings": True}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    fixtures = [(5, 4)] if args.pilot else [(core, t) for t in (4, 8) for core in (5, 6)]
    print(json.dumps([run(core, t) for core, t in fixtures], sort_keys=True, separators=(",", ":")))
