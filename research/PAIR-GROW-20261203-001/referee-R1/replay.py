"""Check the saved height-three growth lists using their stated relations."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Minicard


OUT = Path(__file__).resolve().parents[1] / "out"
FIRST_COVER = tuple(
    (i, 3 + i, 6 + j) for i in range(3) for j in (i, (i + 1) % 3)
)
THREE_BITS = tuple(product((0, 1), repeat=3))
BLOCK_OFFSETS = tuple(product(range(3), repeat=3))


def knots_from(values):
    return tuple(tuple(triple) for triple in values)


def nae(triple):
    literals = list(triple)
    return [literals, [-v for v in literals]]


def equal_zero(triple):
    return [-x - 1 for x in triple]


def parents(knot):
    return tuple(x // 3 for x in knot)


def validate_groups(knots, width):
    assert len(knots) == len(set(knots))
    assert all(tuple(x // width for x in t) == (0, 1, 2) and t[0] >= 0 for t in knots)


def gate(knots, width):
    """Decide the whole-stage gate by witnesses and exact SAT queries.

    Opposite constants in two groups leave the third group free. This
    witnesses every singleton, pair, and word on a triple using at most two
    groups. Group constants witness every nonconstant word on a triple using
    all three groups, and also give an allowed state. For a triple using all
    groups and having an unheld pair, put 0 on the triple and on the whole
    group outside that pair. Put 1 on every other distinction. Any failing
    knot would have to contain the unheld pair. Only the remaining unwritten
    triples require an exact query for the all-zero word. Complementation
    settles the all-one word. Each written knot excludes both by definition.
    """
    validate_groups(knots, width)
    written = set(knots)
    shared_ab = {(a, b) for a, b, _ in knots}
    shared_ac = defaultdict(set)
    shared_bc = defaultdict(set)
    groups = [set(), set(), set()]
    for a, b, c in knots:
        shared_ac[a].add(c)
        shared_bc[b].add(c)
        for group, value in zip(groups, (a, b, c)):
            group.add(value)

    extras = []
    queries = 0
    clauses = [clause for t in knots for clause in nae(v + 1 for v in t)]
    with Minicard(bootstrap_with=clauses) as solver:
        for a, b in sorted(shared_ab):
            for c in sorted(shared_ac[a] & shared_bc[b]):
                trial = (a, b, c)
                if trial in written:
                    continue
                queries += 1
                if not solver.solve(assumptions=equal_zero(trial)):
                    extras.append(trial)

    held = sum(map(len, groups))
    rainbow = prod(map(len, groups))
    return {
        "faithful": not extras,
        "held_distinctions": held,
        "singletons_open": held,
        "pairs_free": comb(held, 2),
        "triples_with_all_words_by_group_freedom": comb(held, 3) - rainbow,
        "unwritten_rainbow_triples_with_missing_pair": rainbow - len(written) - queries,
        "unwritten_rainbow_triples_queried": queries,
        "written_NAE_triples": len(written),
        "extra_forced_NAE_triples": extras,
    }


def gate_controls():
    """Compare against direct projection for every two-by-two-by-two subset."""
    possible = tuple(product(range(2), range(2, 4), range(4, 6)))
    assignments = tuple(product((0, 1), repeat=6))
    passing = 0
    for mask in range(1 << len(possible)):
        stage = tuple(t for i, t in enumerate(possible) if mask >> i & 1)
        states = [s for s in assignments if all(len({s[x] for x in t}) == 2 for t in stage)]
        faithful = bool(states)
        for size in (1, 2, 3):
            for triple in combinations(range(6), size):
                allowed = {tuple(s[x] for x in triple) for s in states}
                expected = set(product((0, 1), repeat=size))
                if triple in stage:
                    expected -= {(0, 0, 0), (1, 1, 1)}
                faithful &= allowed == expected
        assert gate(stage, 2)["faithful"] == faithful
        passing += faithful
    return {"stages": 256, "passing": passing, "refused": 256 - passing}


def partition(upper, mode):
    if mode == "cross":
        return tuple((t,) for t in sorted(upper))
    assert mode == "pair"
    sharing = defaultdict(set)
    for triple in upper:
        for pair in combinations(triple, 2):
            sharing[pair].add(triple)
    units = []
    unseen = set(upper)
    while unseen:
        pending = [min(unseen)]
        unit = set()
        while pending:
            triple = pending.pop()
            if triple in unseen:
                unseen.remove(triple)
                unit.add(triple)
                for pair in combinations(triple, 2):
                    pending.extend(sharing[pair] & unseen)
        units.append(tuple(sorted(unit)))
    return tuple(units)


def block_pool(unit, mode):
    if mode == "cross":
        return set(unit)
    return {(a, b, c) for a, b, _ in unit for c in range(18, 27)}


def expand(blocks):
    return {tuple(3 * x + i for x, i in zip(t, offsets)) for t in blocks for offsets in BLOCK_OFFSETS}


def upper_states(upper):
    """Enumerate the states with distinction 0 set to 0, one per complement pair.

    Fix the first two groups. Every knot with equal values in those groups
    then fixes a value in the third group. Count every way to fill the rest.
    """
    bit_knots = [(1 << a, 1 << b, 1 << (c - 18)) for a, b, c in upper]
    state_representatives = []
    for prefix in range(0, 1 << 18, 2):
        forced_one = forced_zero = 0
        for bit_a, bit_b, bit_c in bit_knots:
            if prefix & bit_a:
                if prefix & bit_b:
                    forced_zero |= bit_c
            elif not (prefix & bit_b):
                forced_one |= bit_c
            if forced_zero & forced_one:
                break
        else:
            free = ((1 << 9) - 1) & ~(forced_one | forced_zero)
            subset = free
            while True:
                state_representatives.append(prefix | ((forced_one | subset) << 18))
                if not subset:
                    break
                subset = (subset - 1) & free
    return state_representatives


def audit_upper(upper, source_row):
    rows = []
    states = upper_states(upper)
    clauses = [clause for t in upper for clause in nae(v + 1 for v in t)]
    pools = {}
    with Minicard(bootstrap_with=clauses) as solver:
        for mode in ("pair", "cross"):
            units = partition(upper, mode)
            raw = [block_pool(unit, mode) for unit in units]
            k0 = [set(t for t in pool if not solver.solve(assumptions=equal_zero(t))) for pool in raw]
            raw_knots = [expand(pool) for pool in raw]
            k0_knots = [expand(pool) for pool in k0]
            assert sum(map(len, raw_knots)) == len(set.union(*raw_knots))
            pools[mode] = (units, raw_knots, k0_knots)
            rows.append({
                "mode": mode,
                "unit_sizes": list(map(len, units)),
                "raw_pool_sizes": list(map(len, raw_knots)),
                "k0_pool_sizes": list(map(len, k0_knots)),
                "raw_pool_total": sum(map(len, raw_knots)),
                "k0_pool_total": sum(map(len, k0_knots)),
                "k0_off_crossings": sum(len(pool - set(upper)) * 27 for pool in k0),
            })
        omitted = set(knots_from(source_row["knots list"])) - set(upper)
        omitted_loose = sum(solver.solve(assumptions=equal_zero(t)) for t in omitted)
    return states, pools, {
        "thinned_knots": len(upper),
        "unthinned_knots": len(source_row["knots list"]),
        "omitted_unthinned_knots_admitting_equal_values_in_thinned_input": omitted_loose,
        "upper_states": 2 * len(states),
        "gate": gate(upper, 9),
        "pools": rows,
    }


class Readings:
    """Encode each block majority directly from its eight input words."""

    def __init__(self, solver, knots):
        self.solver = solver
        self.layers = {3: tuple(range(1, 82))}
        last = 81
        for layer in (2, 1, 0):
            lower = self.layers[layer + 1]
            self.layers[layer] = tuple(range(last + 1, last + 1 + len(lower) // 3))
            for i, output in enumerate(self.layers[layer]):
                inputs = lower[3 * i:3 * i + 3]
                for word in THREE_BITS:
                    mismatch = [-v if bit else v for v, bit in zip(inputs, word)]
                    solver.add_clause(mismatch + [output if sum(word) >= 2 else -output])
            last += len(self.layers[layer])
        self.selectors = tuple(range(last + 1, last + 1 + len(knots)))
        for selector, knot in zip(self.selectors, knots):
            for clause in nae(v + 1 for v in knot):
                solver.add_clause([-selector] + clause)

    def bound(self, layer, crossing, active):
        equal = [-self.layers[layer][index] for index in crossing]
        return not self.solver.solve(assumptions=list(active) + equal)

    def bound_crossings(self, layer, list_, active):
        return sum(self.bound(layer, t, active) for t in list_)

    def upper_state_losses(self, knots, upper, states):
        projected = {parents(t) for t in knots}
        off = projected - set(upper)
        if not off:
            return 0, 0
        masks = [sum(1 << x for x in t) for t in sorted(off)]
        constant_invalid = 0
        missing = 0
        for state in states:
            if not any((state & mask) in (0, mask) for mask in masks):
                continue
            constant_invalid += 1
            values = [v if state >> i & 1 else -v for i, v in enumerate(self.layers[2])]
            missing += not self.solver.solve(assumptions=list(self.selectors) + values)
        return 2 * missing, 2 * constant_invalid


def without(active, index):
    return active[:index] + active[index + 1:]


def reading(knots, upper, states, test_minimal=False):
    upper_set = set(upper)
    with Minicard() as solver:
        tower = Readings(solver, knots)
        active = tower.selectors
        top_bound = tower.bound(0, (0, 1, 2), active)
        top_needed = None
        if top_bound:
            top_needed = sum(not tower.bound(0, (0, 1, 2), without(active, i)) for i in range(len(knots)))
        lower_crossings = tower.bound_crossings(2, upper, active)
        upper_crossings = tower.bound_crossings(1, FIRST_COVER, active)
        state_losses, constant_losses = tower.upper_state_losses(knots, upper, states)
        gate_profile = gate(knots, 27)
        result = {
            "knots": len(knots),
            "strict": top_bound and top_needed == len(knots)
            and lower_crossings == len(upper) and upper_crossings == len(FIRST_COVER),
            "top bound": top_bound,
            "knots needed at the top": top_needed,
            "crossings bound": {"1": upper_crossings, "2": lower_crossings},
            "gate": gate_profile["faithful"],
            "off the crossings": sum(parents(t) not in upper_set for t in knots),
            "states of the layer above lost": state_losses,
        }
        verify = {
            "gate": gate_profile,
            "upper_states_excluded_by_constant_lift": constant_losses,
            "upper_states_realised": 2 * len(states) - state_losses,
            "projection_equals_upper_state_set": lower_crossings == len(upper) and not state_losses,
        }
        if test_minimal:
            unbinds = 0
            gate_refusals = []
            droppable = []
            for i, knot in enumerate(knots):
                remaining = without(active, i)
                if not all(tower.bound(2, t, remaining) for t in upper):
                    unbinds += 1
                elif not solver.solve(assumptions=list(remaining) + equal_zero(knot)):
                    gate_refusals.append(knot)
                else:
                    droppable.append(knot)
            verify["single_deletion"] = {
                "unbinds_immediate_crossing": unbinds,
                "would_hollow_unwritten_knot": gate_refusals,
                "droppable": droppable,
            }
    return result, verify


def replay_kept_births(knots, unit_log, units, pools, grown_faithful):
    """Use the saved order. A faithful endpoint limits extra prefix knots.

    If an unwritten triple is hollow on a prefix, it remains hollow when
    constraints are added. With a faithful endpoint it must be a future
    birth. Test each such knot just before its own birth. This is the
    strongest prefix on which it is still unwritten.
    """
    issues = []
    gate_failures = []
    with Minicard() as solver:
        for index, knot in enumerate(knots):
            if not solver.solve(assumptions=equal_zero(knot)):
                gate_failures.append({"prefix_length": index, "forced_unwritten_knot": knot})
            for clause in nae(v + 1 for v in knot):
                solver.add_clause(clause)

    unit_outcomes = []
    offset = 0
    with Minicard() as solver:
        tower = Readings(solver, knots)
        for index, entry in enumerate(unit_log):
            unit = units[index]
            if entry["unit"] != index or entry["crossings"] != len(unit):
                issues.append(f"unit recording differs at {index}")
            if not entry["done"]:
                committed_bound = all(tower.bound(2, t, tower.selectors[:offset]) for t in unit)
                if committed_bound or index != len(unit_log) - 1:
                    issues.append(f"failed unit disagrees with committed stage at {index}")
                break
            count = entry["knots"]
            stop = offset + count
            segment = knots[offset:stop]
            end_bound = all(tower.bound(2, t, tower.selectors[:stop]) for t in unit)
            too_soon = count and all(tower.bound(2, t, tower.selectors[:stop - 1]) for t in unit)
            if len(segment) != count or not set(segment).issubset(pools[index]) or not end_bound or too_soon:
                issues.append(f"accepted births or first stop disagree at unit {index}")
            unit_outcomes.append({"unit": index, "accepted": count, "stop_prefix": stop})
            offset = stop
    if offset != len(knots):
        issues.append("committed unit sizes do not exhaust grown order")
    return {
        "births": len(knots),
        "all_prefixes_pass_gate": grown_faithful and not gate_failures,
        "prefix_gate_failures": gate_failures,
        "completed_units": unit_outcomes,
        "unit_first_stop_or_pool_errors": issues,
    }


def replay_thinning(grown, thinned, grown_faithful, binds_at_end):
    """Find an admissible deletion order to the saved list.

    All intermediates contain the thinned list, so each binds the crossings.
    Upon each deletion, only the deleted knot can become an unwritten hollow
    triple. Making every supported deletion in any order is complete because
    further deletions preserve its all-equal witness.
    """
    thinned_set = set(thinned)
    assert tuple(t for t in grown if t in thinned_set) == thinned
    active = list(range(len(grown)))
    deleted = []
    with Minicard() as solver:
        tower = Readings(solver, grown)
        while True:
            count = len(deleted)
            for index in active[::-1]:
                if grown[index] in thinned_set:
                    continue
                selector = [tower.selectors[i] for i in active if i != index]
                if solver.solve(assumptions=selector + equal_zero(grown[index])):
                    active.remove(index)
                    deleted.append(index)
            if len(deleted) == count:
                break
    return {
        "all_deletions_legal": grown_faithful and binds_at_end and len(active) == len(thinned),
        "deletion_order_indices_in_grown_list": deleted,
    }


def verify_record(row, upper, units, pool, states, check, retry):
    grown = knots_from(row["knots list"])
    upper_set = set(upper)
    read_grown, audit_grown = reading(grown, upper, states)
    unit_log = row["units"]
    seq = replay_kept_births(grown, unit_log, units, pool, read_grown["gate"])
    if any(not 1 <= entry["attempts"] <= retry for entry in unit_log):
        seq["unit_first_stop_or_pool_errors"].append("retry count outside the stated bound")
    if row["finished"] != (len(unit_log) == len(units) and all(e["done"] for e in unit_log)):
        seq["unit_first_stop_or_pool_errors"].append("completion disagrees with recorded unit stops")
    if not row["finished"] and (unit_log[-1]["done"] or unit_log[-1]["attempts"] != retry):
        seq["unit_first_stop_or_pool_errors"].append("incomplete row disagrees with last unit's retry count")
    differences = {"grown": disagreements(row["grown"], read_grown)}
    record = {
        "run": row["run"],
        "finished": row["finished"],
        "grown": read_grown,
        "grown_audit": audit_grown,
        "retained_birth_replay": seq,
        "reading_disagreements": differences,
        "off_crossings_by_completed_unit": [
            sum(parents(t) not in upper_set for t in grown[e["stop_prefix"] - e["accepted"]:e["stop_prefix"]])
            for e in seq["completed_units"]
        ],
    }
    if check != "none":
        record["every_retained_prefix_preserves_upper_states"] = not read_grown["states of the layer above lost"]
    if row["finished"]:
        thinned = knots_from(row["thinned list"])
        read_thinned, audit_thinned = reading(thinned, upper, states, test_minimal=True)
        differences["thinned"] = disagreements(row["thinned"], read_thinned)
        record.update({"thinned": read_thinned, "thinned_audit": audit_thinned})
        record["thinning_replay"] = replay_thinning(
            grown, thinned, read_grown["gate"], read_thinned["crossings bound"]["2"] == len(upper)
        )
    else:
        record["failed_unit"] = unit_log[-1]
    return record


def disagreements(record, independent):
    return {k: [record.get(k), v] for k, v in independent.items() if record.get(k) != v}


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--run", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    upper_inputs = {}
    files = []
    output = {
        "scope": "Saved height-three growth and thinning under four thinned inputs beneath P6",
        "not_run": [
            "Fresh seeded generation and rejected candidate replay",
            "Discarded attempts and final stuck attempts, whose knot orders are absent from the saved lists",
            "The original seeded thinning order, with a legal deletion order reconstructed instead",
            "Growth beneath unthinned inputs or new intervention arms",
        ],
        "gate_truth_table_control": gate_controls(),
    }
    for path in sorted(OUT.glob("h3_*.json")):
        data, digest = load(path)
        height, source, source_run, mode, order, check, retry, runs, seed = data["argv"]
        if args.seed is not None and int(seed) != args.seed:
            continue
        assert height == "3" and order == "s" and len(data["rows"]) == int(runs)
        assert set(knots_from(data["layers"]["1"])) == set(FIRST_COVER)
        upper = knots_from(data["layers"]["2"])
        key = (source, int(source_run))
        if key not in upper_inputs:
            ancestor, ancestor_sha = load(OUT.parent / source)
            source_row, = (r for r in ancestor["rows"] if r["run"] == key[1])
            assert source_row["finished"] and upper == knots_from(source_row["thinned list"])
            states, pools, audit = audit_upper(upper, source_row)
            audit.update({"source": source, "run": key[1], "sha256": ancestor_sha})
            upper_inputs[key] = (upper, states, pools, audit)
        saved_upper, states, pools, _ = upper_inputs[key]
        assert upper == saved_upper
        units, raw_pool, k0_pool = pools[mode]
        assert units == tuple(knots_from(unit) for unit in data["units"])
        records = []
        for row in data["rows"]:
            if args.run is not None and args.run != row["run"]:
                continue
            before = perf_counter()
            record = verify_record(row, upper, units, k0_pool if check == "k0" else raw_pool,
                                   states, check, int(retry))
            records.append(record)
            print(f"seed {seed}, run {row['run']}, replay seconds {perf_counter() - before:.2f}",
                  file=sys.stderr, flush=True)
        files.append({"file": path.name, "sha256": digest, "seed": int(seed), "mode": mode,
                      "check": check, "source": source, "source_run": key[1], "records": records})
    finished_prefixes = Counter()
    by_arm = defaultdict(Counter)
    totals = Counter()
    stage_errors = []
    for file in files:
        for record in file["records"]:
            arm = by_arm[f"{file['mode']} {file['check']}"]
            arm["saved_rows"] += 1
            arm["finished"] += record["finished"]
            seq = record["retained_birth_replay"]
            totals["saved_rows"] += 1
            totals["retained_birth_prefixes"] += seq["births"]
            totals["committed_unit_stops"] += len(seq["completed_units"])
            if record["finished"]:
                finished_prefixes[file["mode"]] += seq["births"]
                totals["finished_endpoint_pairs"] += 1
                totals["reconstructed_deletions"] += len(record["thinning_replay"]["deletion_order_indices_in_grown_list"])
                totals["thinned_knots_kept_only_by_gate"] += len(
                    record["thinned_audit"]["single_deletion"]["would_hollow_unwritten_knot"]
                )
            path = (file["seed"], record["run"])
            if (any(record["reading_disagreements"].values()) or not seq["all_prefixes_pass_gate"]
                    or seq["unit_first_stop_or_pool_errors"]):
                stage_errors.append(path)
            if record["finished"] and (not record["thinning_replay"]["all_deletions_legal"]
                                       or record["thinned_audit"]["single_deletion"]["droppable"]):
                stage_errors.append(path)
    output.update({
        "upper_inputs": [entry[3] for entry in upper_inputs.values()],
        "files": files,
        "summary": {"stage_errors_by_seed_and_run": stage_errors,
                    "outcomes_by_arm": dict(by_arm),
                    "totals": dict(totals),
                    "finished_births_by_unit_mode": dict(finished_prefixes),
                    "elapsed_seconds": round(perf_counter() - start, 2)},
    })
    if args.output is not None:
        args.output.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output["summary"]))


if __name__ == "__main__":
    main()
