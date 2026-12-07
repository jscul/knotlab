"""Read retained full assignments with the original independent C++ word reader."""

from argparse import ArgumentParser
from ctypes import POINTER, c_int64, c_uint64, byref
from importlib.util import module_from_spec, spec_from_file_location
import json
from time import perf_counter

import numpy as np
from pysat.solvers import Cadical195

from alternative_menu import HERE, ROOT, read, stages


path = ROOT / "experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py"
spec = spec_from_file_location("original_upper_kernel_for_price_audit", path)
original = module_from_spec(spec)
spec.loader.exec_module(original)


def direct(stage, array):
    n = array.shape[1]
    columns = original._columns(array)
    held = np.array(sorted((a * n + b) * n + c for a, b, c in stage), dtype=np.int64)
    first_missing = np.empty((1, 2), dtype=np.int64)
    cursor = c_int64(0)
    missing = original.prepare().uncovered(
        n, columns.shape[1], columns.ctypes.data_as(POINTER(c_uint64)),
        held.ctypes.data_as(POINTER(c_int64)), len(held), 0, 1,
        first_missing.ctypes.data_as(POINTER(c_int64)), byref(cursor),
    )
    assert not missing and cursor.value == -1, (missing, cursor.value)


def states(hex_values, n, stage):
    numbers = [int(h, 16) for h in hex_values]
    array = np.array([[(s >> i) & 1 for i in range(n)] for s in numbers], dtype=np.uint8)
    for a, b, c in stage:
        assert np.all((array[:, a] ^ array[:, b]) | (array[:, a] ^ array[:, c]))
    return array


def check(pilot):
    start = perf_counter()
    summary = {}
    panel = read(HERE / "alternative_menu.json")
    for size in ((47,) if pilot else (47, 139)):
        proofs = read(HERE / f"alternative_witnesses_{size}.json.gz")
        for age, stage, payer, intended, _ in stages(size):
            row, = [r for r in panel["rows"] if (r["lower_names"], r["age"]) == (size, age)]
            n = row["current_names"]
            pool = states(proofs[str(age)]["legal_old_full_states"], n, stage)
            a, b = payer
            for z in [intended, *row["other_legal_old_thirds"]]:
                knot = tuple(sorted((a, b, z)))
                permitted = (pool[:, a] ^ pool[:, b]) | (pool[:, a] ^ pool[:, z])
                direct((*stage, knot), pool[permitted.astype(bool)])
                if pilot:
                    return {"pilot_seconds": perf_counter() - start}
            fresh_stage = (*stage, (*payer, n))
            assert row["fresh_alternative_legal"]
            direct(fresh_stage, states(proofs[str(age)]["fresh_full_states"], n + 1, fresh_stage))
            for z, reason in row["gate_refused_old_thirds"].items():
                knot = tuple(sorted((*payer, int(z))))
                clauses = list(original.clauses((*stage, knot)))
                vals = [v + 1 if b == "1" else -v - 1
                        for v, b in zip(reason["triple"], reason["missing_word"], strict=True)]
                assert reason["triple"] != list(knot) or len(set(reason["missing_word"])) > 1
                with Cadical195(bootstrap_with=clauses) as sat:
                    assert not sat.solve(assumptions=vals)
            summary[f"{size}-{age}"] = {
                "all_legal_old_full_covers": 1 + row["L"],
                "fresh_full_cover": 1, "independent_unsat_refusals": len(row["gate_refused_old_thirds"]),
            }
    return {"stages": summary, "seconds": perf_counter() - start}


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    result = check(pilot)
    if not pilot:
        (HERE / "alternative_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result if pilot else result["seconds"])
