"""Join independent crossing and deletion readings, compare the saved census, and check counterexample states."""
import argparse
import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from z3 import AtLeast, Bool, Not, Or, Solver, is_true, sat, unsat

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_text())


def concrete_levels(state):
    levels = [state]
    while len(levels[-1]) > 3:
        prev = levels[-1]
        levels.append([sum(prev[i:i + 3]) >= 2 for i in range(0, len(prev), 3)])
    return levels


def equal(state, triple):
    return len({state[i] for i in triple}) == 1


def counterexample_states(knots, index, crossings):
    """Fresh unguarded formula for one omission. Check all certificates against bit lists."""
    bottom = [Bool(f"b{i}") for i in range(81)]
    above = [[*bottom]]
    for _ in range(3):
        prev = above[-1]
        above.append([AtLeast(*prev[i:i+3], 2) for i in range(0, len(prev), 3)])
    rest = knots[:index] + knots[index+1:]
    s = Solver()
    for t in rest:
        x, y, z = [bottom[i] for i in t]
        s.add(Or(x != y, x != z))
    top = above[3]
    assert s.check(top[0] == top[1], top[1] == top[2]) == unsat
    states = []
    for crossing in crossings:
        a, b, c = (above[1][i] for i in crossing)
        assert s.check(a == b, b == c) == sat
        m = s.model()
        bits = [is_true(m.eval(bit, model_completion=True)) for bit in bottom]
        readings = concrete_levels(bits)
        assert equal(bits, knots[index]) and all(not equal(bits, t) for t in rest)
        assert equal(readings[1], crossing) and len(set(readings[-1])) == 2
        states.append("".join(str(int(v)) for v in bits))
    return states


def bucket(row):
    f = row["file"]
    if row["study"].startswith("PAIR-GROW"):
        return "grown/single-crossing" if "_cross_s_" in f else "grown/shared-pair"
    pieces = f.removeprefix("h3_").removesuffix(".json").rsplit("_", 2)
    return "/".join(pieces[:2])


def summarize(pilot):
    start = time.perf_counter()
    replay = load(HERE / "replay.json")
    census = load(HERE / "census.json")
    published = load(HERE.parent / "out" / "completion.json")
    joins = {(r["file"], r["run"]): r for r in published["thinned layers"]}
    where_names = ["in no need set", "in need sets of crossings without one",
                   "in the need set of a crossing with a completion"]
    counts = defaultdict(Counter)
    byfile = {f["file"]: f for f in replay["inputs"]}
    cases = []
    raw = {}
    witness_rows = []
    check_plus = []
    restricted = defaultdict(lambda: Counter(completed_crossing_observations=0,
                                            completed_crossings_sharing_no_pair=0,
                                            need_memberships=0, spare_need_memberships=0))
    keys = set()
    for row in replay["rows"]:
        key = (row["file"], row["run"])
        if pilot and not (key[0].endswith("_R20_21.json") and key[1] == 0):
            continue
        keys.add(key)
        file = key[0]
        group = bucket(row)
        if file not in raw:
            raw[file] = load(HERE.parents[1] / row["study"] / "out" / file)
        source = raw[file]["rows"][key[1]]
        assert source["run"] == key[1] and not row["stored_differences"]
        knots = row["knots"]
        spare = set(range(len(knots))) - set(row["top_needs"])
        crossing_reads = row["crossings"]["2"]
        upper = [x["crossing"] for x in crossing_reads]
        layer_kind = census["above_by_source_file"][file]
        layer = census["layers_above"][layer_kind]
        completed = set(map(tuple, layer["completed_triples"]))
        comp_witnesses = dict(zip(map(tuple, layer["completed_triples"]),
                                  layer["witnesses_in_completed_order"], strict=True))
        need_by_knot = defaultdict(list)
        for u in crossing_reads:
            assert u["bound"]
            for i in u["needs"]:
                need_by_knot[i].append(u["crossing"])
        counts[group].update({"finished": 1, "strict": int(row["readings"]["strict"]),
                              "strict_up_to_forced": int(row["strict_up_to_forced_knots"]),
                              "spare": len(spare), "knots": len(knots),
                              "spare_needed_for_crossing": len(spare.intersection(need_by_knot)),
                              "lose_states": int(bool(row["realization"]["lost"]))})
        counter = Counter()
        for i in sorted(spare):
            need = need_by_knot[i]
            implicated = [u for u in need if tuple(u) in completed]
            which = where_names[2] if implicated else where_names[int(bool(need))]
            counter[which] += 1
            if implicated:
                states = counterexample_states(knots, i, implicated)
                details = []
                for u, state in zip(implicated, states):
                    sharing_two = [v for v in upper if v != u and len(set(v).intersection(u)) == 2]
                    certificate = comp_witnesses[tuple(u)]
                    bits = [int(bit) for bit in certificate]
                    assert len(set(concrete_levels(bits)[-1])) == 1
                    assert [v for v in upper if equal(bits, v)] == [u]
                    for v in upper:
                        if v == u:
                            continue
                        for d in set(u).intersection(v):
                            assert len({bits[x] for x in v if x != d}) == 2
                    details.append({"crossing": u, "sharing_two": sharing_two,
                                    "completion": certificate, "state_after_deletion": state})
                witness_rows.append({"sample": list(key), "category": group, "index": i, "deleted": knots[i],
                                     "block_triple": [d//3 for d in knots[i]], "all_need_memberships": need,
                                     "completed_crossings": details})
            if group.startswith("plainplus_"):
                assert need == [[0, 10, 24]] and [x//3 for x in knots[i]] == need[0]
        # Count opportunities under the earlier, restricted hypothesis.
        if not row["off_crossing_indices"]:
            qualified = restricted[group]
            qualified["completed_crossing_observations"] += len(completed)
            for u in crossing_reads:
                t = u["crossing"]
                if tuple(t) not in completed or any(len(set(t)&set(v)) == 2 for v in upper if v != t):
                    continue
                qualified.update({"completed_crossings_sharing_no_pair": 1,
                                  "need_memberships": len(u["needs"]),
                                  "spare_need_memberships": len(spare.intersection(u["needs"]))})
        if group.startswith("plainplus_"):
            alone = [tuple(k) for k in knots if [v//3 for v in k] == [0,10,24]]
            assert set(alone) == {tuple(knots[i]) for i in spare}
            check_plus.append(len(alone))
        counts[group].update(counter)
        old = joins[key]
        assert len(knots) == old["knots"] and len(spare) == old["spare"] and dict(counter) == old["where"]
        cases.append({"file": file, "run": key[1], "category": group,
                      "needed": len(knots) - len(spare), "spare": len(spare), "where": dict(counter),
                      "states_lost": row["realization"]["lost"]})
    if not pilot:
        assert keys == set(joins)
        assert len(witness_rows) == published["counterexamples to the argument"]
    for data in byfile.values():
        if data["study"] == HERE.parent.name:
            source, arm = data["argv"][:2]
            name = source.replace(":", "_") + "/" + arm
            if name not in counts:
                counts[name].update(finished=0, strict=0)
    for name in counts:
        if name.startswith("grown/"):
            mode = "cross" if "single" in name else "pair"
            matches = [data for data in byfile.values() if data["study"].startswith("PAIR-GROW")
                       and data["argv"][3:6] == [mode, "s", "k0"]]
        else:
            source, check = name.split("/")
            matches = [data for data in byfile.values() if data["study"] == HERE.parent.name
                       and data["argv"][0].replace(":", "_") == source and data["argv"][1] == check]
        counts[name]["attempted"] = sum(len(data["stops_from_saved_units"]) for data in matches)
    stopped = {name: [(r["run"], r["stopped_unit_size"], r["stopped_unit_attempts"])
                      for r in record["stops_from_saved_units"] if not r["finished"]]
               for name, record in byfile.items() if record["study"] == HERE.parent.name}
    histories = load(HERE / "histories.json")
    routes = load(HERE / "reachability.json")
    substitutions = load(HERE / "substitution.json")["rows"]
    exchange = load(HERE / "rename.json")
    fourth = load(HERE / "fourth_witness.json")["results"]
    return {"by_arm": dict(counts), "rows": cases, "counterexamples": witness_rows,
            "completions_and_crossings": {k: [r["with_a_completion"], r["crossings"]]
                                          for k, r in census["layers_above"].items()},
            "strict_height_three_classes": len(census["classes"]),
            "strict_height_three_completions_and_crossings": {
                k: [r["with_a_completion"], r["crossings"]] for k, r in census["strict_height_3"].items()},
            "substitution_needed_and_total": {r["layer above"]: [r["needed at the top"], r["substitution knots"]]
                                              for r in substitutions},
            "renaming": {"privacy_by_group_order": next(r["private units and knots by new group order"]
                                                        for r in exchange["privacy"] if r["layer above"] == "plain:P6"),
                         "bounded_seeded_rows_matching": sum(r["matches transported grown and thinned lists"]
                                                           for r in exchange["bound growth and thinning"]),
                         "raw_first_pool_sizes": [exchange["pool"][key][0] for key in
                                                  ["raw candidates per original unit", "raw candidates per renamed unit"]]},
            "fourth_height_fixed_cover": {"substitutions": len(fourth), "strict": sum(r["strict"] for r in fourth),
                                          "found_spare": sum("first spare knot" in r for r in fourth),
                                          "sampled_growth": "not run"},
            "restricted_hypothesis_by_arm_on_crossings_only": dict(restricted),
            "only_children_of_added_knot_are_spare": check_plus,
            "stopped_without_a_thinning": {k:v for k,v in stopped.items() if v},
            "all_joined_rows_match_source_census": True,
            "saved_histories": {"rows": len(histories["rows"]),
                                "retained_births": sum(r["retained_births"] for r in histories["rows"]),
                                "completed_units": sum(r["completed_units"] for r in histories["rows"]),
                                "legal_deletions": sum(len(r["legal_deletion_order_zero_based"]) for r in histories["rows"])},
            "legal_strict_orders": [{"source": r["source"], "births": r["knots"],
                                     "units": len(r["unit_stops"])} for r in routes["routes"]],
            "timing": {"each_process_mib_cap": 1536, "omp_threads": 1,
                       "reachability_pilot_seconds": 0.027, "reachability_estimated_seconds_under": 1,
                       "reachability_seconds": routes["seconds"],
                       "histories_pilot_seconds": 0.018, "histories_estimated_seconds_under": 2,
                       "histories_seconds": histories["seconds"],
                       "join_pilot_scope": "One thinned layer with three counterexamples",
                       "join_estimated_seconds_under": 2},
            "counterexample_seconds_including_join": round(time.perf_counter()-start, 3)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    result = summarize(args.pilot)
    if not args.pilot:
        (HERE / "counts.json").write_text(json.dumps(result, indent=1) + "\n")
    print(len(result["rows"]), len(result["counterexamples"]), result["restricted_hypothesis_by_arm_on_crossings_only"],
          result["counterexample_seconds_including_join"])
