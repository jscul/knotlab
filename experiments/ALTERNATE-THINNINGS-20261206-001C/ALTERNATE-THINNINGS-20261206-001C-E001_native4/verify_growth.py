"""Recheck the recorded native offers using the original PAIR-GROW loop and a separate SAT backend."""

from argparse import ArgumentParser
from contextlib import redirect_stdout
from gzip import decompress
import io
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from pysat.solvers import Cadical153, Minisat22

from height import digest, fingerprint, origin, pairgrow, write


def clauses(rows):
    for row in rows:
        yield [v + 1 for v in row]
        yield [-v - 1 for v in row]


def quick_gate(rows):
    """Use an independent pair-incidence search and solver on the same decisive all-zero words."""
    written = set(rows)
    pairs = {p for row in rows for p in combinations(row, 2)}
    third = {r[-1] for r in rows}
    with Cadical153(bootstrap_with=clauses(rows)) as sat:
        return all(sat.solve(assumptions=[-a-1, -b-1, -c-1])
                   for a, b in sorted(pairs) if b < 162
                   for c in sorted(third) if (a, c) in pairs and (b, c) in pairs and (a, b, c) not in written)


def literal_endpoint(rows, upper):
    written = set(rows)
    held = sorted({v for t in rows for v in t})
    closed = []
    projected_checks = coarse_checks = 0
    with Minisat22(bootstrap_with=clauses(rows)) as sat:
        for width in (1, 2, 3):
            for group in combinations(held, width):
                for word in product((0, 1), repeat=width):
                    old_all_equal = width == 3 and group in written and len(set(word)) == 1
                    found = sat.solve(assumptions=[v + 1 if b else -v - 1 for v, b in zip(group, word, strict=True)])
                    assert found != old_all_equal
                    projected_checks += 1
        for crossing in upper:
            tests = product(*(combinations((3*v, 3*v+1, 3*v+2), 2) for v in crossing))
            found = False
            for local in tests:
                coarse_checks += 1
                if sat.solve(assumptions=[-v - 1 for twosome in local for v in twosome]):
                    found = True
                    break
            if not found:
                closed.append(crossing)
    return {"literal_singleton_pair_triple_queries": projected_checks, "coarse_zero_majority_queries": coarse_checks,
            "coarse_bound_knots": closed, "all_written_ternary_tables_recovered": True}


def verify(path):
    started = perf_counter()
    cpu_started = process_time()
    record = json.loads(decompress(path.read_bytes()))
    upper, _, _ = origin()
    assert digest(record["offer_trace"]) == record["offer_trace_sha256"]
    stage_end = record["snapshots"][-1]
    if record["outcome"] == "raw_offer_ceiling":
        raise ValueError("The independent full original loop is reserved for a native terminal stop")
    units = pairgrow.components(upper)
    pools = [pairgrow.unit_pool(unit, 4, "pair") for unit in units]
    engine = pairgrow.Layer(4, upper, units, pools, "k0", None)
    pos = 0

    def check_next(rows):
        nonlocal pos
        expected, permitted, missing = record["offer_trace"][pos]
        assert tuple(expected) == rows[-1]
        result = quick_gate(rows)
        assert result == permitted
        if not permitted:
            with Minisat22(bootstrap_with=clauses(rows)) as sat:
                assert tuple(missing) not in rows
                assert not sat.solve(assumptions=[-v-1 for v in missing])
                assert not sat.solve(assumptions=[v+1 for v in missing])
        pos += 1
        return result

    native_gate = pairgrow.G.gate_fast
    pairgrow.G.gate_fast = check_next
    try:
        with redirect_stdout(io.StringIO()):
            knots, log, done, _ = pairgrow.grow_layer(engine, Random(record["seed"]), None, "s", record["retry"])
    finally:
        pairgrow.G.gate_fast = native_gate
    assert done == record["completed_native_layer"] and pos == record["raw_offers"]
    assert tuple(knots) == tuple(map(tuple, stage_end["physical_roster"]))
    expected_log = [{k: row[k] for k in ("unit", "crossings", "done", "knots", "refused")} | {"attempts": len(row["attempts"])}
                    for row in record["unit_history"]]
    assert log == expected_log
    endpoints = literal_endpoint(knots, upper)
    assert len(endpoints["coarse_bound_knots"]) == stage_end["coarse_bindings"]["3"]["bound_knots"]
    return {"source": fingerprint(path), "raw_offers_recovered": pos, "all_native_unit_logs_recovered": True,
            "all_refused_words_confirmed_in_both_signs": record["refused"], "growth_loop": "archived PAIR-GROW",
            "proposal_gate": "CaDiCaL153", "endpoint_gate_and_majorities": "MiniSat22 without auxiliary majorities",
            "retained_physical_sha256": digest(knots), "endpoint": endpoints,
            "elapsed_seconds": perf_counter() - started, "CPU_seconds": process_time() - cpu_started}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = verify(args.source)
    sha = write(args.output, result)
    print(json.dumps({"sha256": sha, "raw_offers_recovered": result["raw_offers_recovered"],
                      "elapsed_seconds": result["elapsed_seconds"], "CPU_seconds": result["CPU_seconds"]}))


if __name__ == "__main__":
    main()
