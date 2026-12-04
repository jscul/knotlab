"""Read saved height-three layers without running the growth or thinning programs."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import random
import resource
from time import perf_counter

import numpy as np
from pysat.solvers import MinisatGH


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
STUDY = HERE.parent.name
PREDECESSOR = "PAIR-GROW-20261203-001"
PILOT_ROWS = {
    ("h3_plain_F5_k0_7.json", 0),
    ("h3_plain_S6_none_6.json", 1),
    ("h3_plainplus_P6_k0_13.json", 0),
    ("h3_h2_P6_r0_pair_s_full_R20_13_r0_pair_s_k0_R20_52.json", 1),
}


def division(knots, width):
    """Verify the tripartite distinct triples used by the gate and state census."""
    if len(set(knots)) != len(knots):
        raise ValueError("The list repeats a knot")
    for knot in knots:
        if tuple(x // width for x in knot) != (0, 1, 2):
            raise ValueError(f"Expected one distinction per group in {knot}")


def nae(triple):
    return [list(triple), [-entry for entry in triple]]


def formula(knots, height, selectable=False):
    """Make NAE clauses and the truth tables of the successive majority readings."""
    bottom = list(range(1, 3 ** (height + 1) + 1))
    levels = {height: bottom}
    variable = len(bottom)
    clauses = []
    for layer in range(height - 1, -1, -1):
        preceding = levels[layer + 1]
        level = []
        for start in range(0, len(preceding), 3):
            block = preceding[start:start + 3]
            variable += 1
            level.append(variable)
            for word in product((False, True), repeat=3):
                clause = [-lit if bit else lit for lit, bit in zip(block, word)]
                clause.append(variable if sum(word) >= 2 else -variable)
                clauses.append(clause)
        levels[layer] = level
    selectors = []
    for knot in knots:
        pair = nae([bottom[i] for i in knot])
        if selectable:
            variable += 1
            selectors.append(variable)
            pair = [[-variable, *clause] for clause in pair]
        clauses.extend(pair)
    return clauses, levels, selectors


def deletion_assumptions(selectors):
    return [selectors[:i] + selectors[i + 1:] for i in range(len(selectors))]


def need_set(solver, positives, selectors, omissions):
    """Complement symmetry makes the all-zero reading sufficient for binding."""
    equal = [-lit for lit in positives]
    if solver.solve(assumptions=equal + selectors):
        return None
    if not selectors:
        return []
    core = set(solver.get_core())
    needs = []
    for index, selector in enumerate(selectors):
        if selector not in core:
            continue
        if solver.solve(assumptions=equal + omissions[index]):
            needs.append(index)
        else:
            # This smaller set also suffices without the omitted knot.
            core.intersection_update(solver.get_core())
    return needs


def cover_binds(knots, height, next_layer):
    clauses, levels, _ = formula(knots, height)
    with MinisatGH(bootstrap_with=clauses) as solver:
        top_bound = need_set(solver, levels[0], [], []) is not None
        lower_readings = [need_set(solver, [levels[1][i] for i in knot], [], []) is not None
                          for knot in next_layer]
    return {"top_bound": top_bound, "layer_1_crossings_bound": sum(lower_readings)}


def extra_knot(knots, width):
    """Return a missing knot forced by a tripartite NAE stage, or None.

    Opposite constants in two groups certify pair freedom and every word of a
    triple using at most two groups. They also certify every mixed word of a
    three-group triple. Only 000 and its complement can be missing there.
    Witness masks are only a shortcut. Every word they miss is checked exactly.
    """
    division(knots, width)
    listed = set(knots)
    held = sorted({i for knot in knots for i in knot})
    groups = [[i for i in held if i // width == group] for group in range(3)]
    clauses = [clause for knot in knots for clause in nae([i + 1 for i in knot])]
    zeros = [0] * (3 * width)
    rng = random.Random(19)
    with MinisatGH(bootstrap_with=clauses) as solver:
        for i in range(128):
            solver.set_phases([index + 1 if rng.getrandbits(1) else -index - 1 for index in held])
            if not solver.solve():
                raise ValueError("Two groups with opposite constants must allow a state")
            model = solver.get_model()
            for index in held:
                zeros[index] |= 1 << (2 * i + int(model[index] > 0))
        for triple in product(*groups):
            a, b, c = triple
            if triple in listed or (zeros[a] & zeros[b] & zeros[c]):
                continue
            if not solver.solve(assumptions=[-index - 1 for index in triple]):
                return triple
    return None


def upper_states(knots, width=9):
    """List all upper states with distinction zero fixed to zero.

    For each word on the first two groups, agreeing values impose a single
    opposite value on the third group. Scan just the words obeying those values.
    Complementing gives a bijection to the other half of the states.
    """
    division(knots, width)
    prefixes = np.arange(0, 1 << (2 * width), 2, dtype=np.uint32)
    require_one = np.zeros(len(prefixes), dtype=np.uint16)
    require_zero = require_one.copy()
    for a, b, c in knots:
        left = (prefixes & (1 << a)) != 0
        right = (prefixes & (1 << b)) != 0
        bit = 1 << (c - 2 * width)
        require_one[~(left | right)] |= bit
        require_zero[left & right] |= bit
    free_word = (1 << width) - 1
    pieces = []
    for word in range(1 << width):
        fits = ((require_one & (free_word ^ word)) == 0) & ((require_zero & word) == 0)
        pieces.append(prefixes[fits] | (word << (2 * width)))
    return np.concatenate(pieces)


def realization(knots, upper, states, height=3):
    """Count exact losses, first constructing all constant lifts that work."""
    blocks = {tuple(i // 3 for i in knot) for knot in knots}
    off = sorted(blocks - set(upper))
    failed_constant = np.zeros(len(states), dtype=bool)
    for a, b, c in off:
        differs = ((states >> a) ^ (states >> b)) | ((states >> a) ^ (states >> c))
        failed_constant |= (differs & 1) == 0
    candidates = states[failed_constant]
    lost = 0
    if len(candidates):
        clauses, levels, _ = formula(knots, height)
        width = 3 ** (height - 1)
        group_mask = (1 << width) - 1
        readings = levels[height - 1]
        literals = [[[lit if (word >> i) & 1 else -lit
                      for i, lit in enumerate(readings[group * width:(group + 1) * width])]
                     for word in range(1 << width)] for group in range(3)]
        with MinisatGH(bootstrap_with=clauses) as solver:
            for bits in candidates.tolist():
                assumptions = (literals[0][bits & group_mask]
                               + literals[1][(bits >> width) & group_mask]
                               + literals[2][bits >> (2 * width)])
                lost += not solver.solve(assumptions=assumptions)
    return {"upper_states": 2 * len(states), "realized": 2 * (len(states) - lost), "lost": 2 * lost,
            "all_constant_lifts_valid": not len(candidates), "failed_constant_lifts": 2 * len(candidates),
            "lift_sat_queries_for_complement_representatives": len(candidates)}


def read_thinning(knots, layers, states, inherited):
    extra = extra_knot(knots, 27)
    clauses, levels, selectors = formula(knots, 3, selectable=True)
    omissions = deletion_assumptions(selectors)
    with MinisatGH(bootstrap_with=clauses) as solver:
        top_needs = need_set(solver, levels[0], selectors, omissions)
        crossings = {}
        for layer, triples in layers.items():
            crossings[layer] = []
            for triple in triples:
                needs = need_set(solver, [levels[int(layer)][i] for i in triple], selectors, omissions)
                crossings[layer].append({"crossing": triple, "bound": needs is not None, "needs": needs})
        forced = [i for i, knot in enumerate(knots)
                  if not solver.solve(assumptions=[-x - 1 for x in knot] + omissions[i])]
    if extra is None:
        # Deletion preserves all existing witnesses and adds no new constraint.
        # Its gate can fail only if the removed knot's word 000 remains impossible.
        gate_failures = forced
    else:
        gate_failures = [i for i in range(len(knots)) if extra_knot(knots[:i] + knots[i + 1:], 27) is not None]
    needed_for_crossing = {i for row in crossings["2"] for i in row["needs"] or []}
    kinds = Counter()
    top = set(top_needs or [])
    fail = set(gate_failures)
    for i in range(len(knots)):
        kind = "needed at the top" if i in top else "spare at the top"
        if i in needed_for_crossing:
            kind += ", needed for a crossing"
        if i in fail:
            kind += ", dropping it fails the gate"
        kinds[kind] += 1
    bound = {level: sum(row["bound"] for row in rows) for level, rows in crossings.items()}
    fully_bound = top_needs is not None and all(bound[level] == len(layers[level]) for level in layers)
    inherited_binding = inherited["top_bound"] and inherited["layer_1_crossings_bound"] == len(layers["1"])
    upper = layers["2"]
    upper_knots = set(upper)
    off = [i for i, knot in enumerate(knots) if tuple(x // 3 for x in knot) not in upper_knots]
    lift = realization(knots, upper, states)
    readings = {"knots": len(knots), "strict": bool(fully_bound and len(top) == len(knots)),
                "top bound": top_needs is not None, "knots needed at the top": len(top) if top_needs is not None else None,
                "crossings bound": bound, "gate": extra is None, "off the crossings": len(off),
                "states of the layer above lost": lift["lost"]}
    return {"knots": knots, "top_needs": top_needs, "crossings": crossings,
            "forced_by_other_knots": forced, "gate_failures_on_removal": gate_failures,
            "gate_failure_witness": extra, "off_crossing_indices": off, "kinds": dict(kinds),
            "strict_up_to_forced_knots": bool(fully_bound and inherited_binding and len(top | set(forced)) == len(knots)),
            "realization": lift, "readings": readings}


def compare(new, old):
    return {key: {"stored": stored, "replayed": new.get(key)} for key, stored in old.items()
            if new.get(key) != stored}


def self_check():
    toy = [(0, 3, 6), (1, 4, 7)]
    brute = set()
    for bits in range(0, 1 << 9, 2):
        if all(len({(bits >> i) & 1 for i in knot}) == 2 for knot in toy):
            brute.add(bits)
    if set(upper_states(toy, width=3)) != brute or extra_knot(toy, 3) is not None:
        raise AssertionError("Independent nine-distinction state and gate checks disagree")
    direct_majorities = {}
    for bits in brute:
        majority = tuple(sum((bits >> i) & 1 for i in range(start, start + 3)) >= 2
                         for start in (0, 3, 6))
        direct_majorities[majority] = True
    if cover_binds(toy, 1, [])["top_bound"] != ((False, False, False) not in direct_majorities):
        raise AssertionError("Direct and encoded majority readings disagree")


def list_inputs():
    for study in (STUDY, PREDECESSOR):
        for file in sorted((RESEARCH / study / "out").glob("h3_*.json")):
            data = json.loads(file.read_text())
            yield study, file, data


def stop_record(row):
    remaining = [unit for unit in row["units"] if not unit["done"]]
    stopped = remaining[0] if remaining else None
    return {"run": row["run"], "finished": row["finished"], "has_thinning": "thinned list" in row,
            "stopped_unit": stopped and stopped["unit"], "stopped_unit_size": stopped and stopped["crossings"],
            "stopped_unit_attempts": stopped and stopped["attempts"]}


def run(pilot):
    self_check()
    result = {"inputs": [], "rows": [], "checks": {"small_state_gate_majority_control": True}}
    proofs = {}
    for study, file, data in list_inputs():
        layers = {level: [tuple(knot) for knot in knots] for level, knots in data["layers"].items()}
        rows = [row for row in data["rows"] if "thinned list" in row
                and (not pilot or (file.name, row["run"]) in PILOT_ROWS)]
        if pilot and not rows:
            continue
        upper_key = (tuple(sorted(layers["1"])), tuple(sorted(layers["2"])))
        if upper_key not in proofs:
            proofs[upper_key] = (upper_states(layers["2"]), cover_binds(layers["2"], 2, layers["1"]))
        states, inherited = proofs[upper_key]
        result["inputs"].append({"study": study, "file": file.name, "argv": data["argv"],
                                 "upper_state_count": 2 * len(states), "upper_binding": inherited,
                                 "stops_from_saved_units": [stop_record(row) for row in data["rows"]]})
        for source in rows:
            start = perf_counter()
            knots = [tuple(knot) for knot in source["thinned list"]]
            row = read_thinning(knots, layers, states, inherited)
            row.update({"file": file.name, "study": study, "run": source["run"],
                        "wall_seconds": round(perf_counter() - start, 3)})
            row["stored_differences"] = compare(row["readings"], source["thinned"])
            if "kinds" in source and row["kinds"] != source["kinds"]:
                row["stored_differences"]["kinds"] = {"stored": source["kinds"], "replayed": row["kinds"]}
            result["rows"].append(row)
            print(file.name, source["run"], row["wall_seconds"], row["realization"]["lost"],
                  row["stored_differences"], flush=True)
    return result


def compact_row(row):
    return {key: row[key] for key in ("file", "run", "wall_seconds", "realization", "stored_differences")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time four selected saved layers without writing")
    parser.add_argument("--pilot-timing", type=json.loads, help="record the measured pilot and full-run estimate")
    args = parser.parse_args()
    if not args.pilot and not args.pilot_timing:
        parser.error("the full replay requires its pilot timing and estimate")
    start = perf_counter()
    result = run(args.pilot)
    measured = {"wall_seconds": round(perf_counter() - start, 3),
                "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if args.pilot:
        print(json.dumps({"measured": measured, "rows": [compact_row(row) for row in result["rows"]]}))
        return
    result["resource_use"] = {"pilot": args.pilot_timing, "measured": measured, "address_space_cap_mib": 3400,
                              "processes": 1, "omp_num_threads": 1}
    result["scope"] = "All thinned lists in the study and predecessor height-three files. Failed growth stops are read from saved unit records. Growth, thinning and missing runs were not rerun."
    result["conventions"] = {"indices": "Zero based within each row's knots list",
                             "null_need_set": "The corresponding reading is unbound",
                             "states": "Full counts including both members of each complement pair"}
    (HERE / "replay.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
