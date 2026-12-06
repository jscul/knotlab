"""Signed literal and paid checks for the frozen sweep's surviving readings."""

from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Glucose4

from causes import spectroscopy
from job import digest, load_history, source
from paid_views import grade_eight
from views import cnf, pins


RESULTS = {}
WINNERS = ()
RAW_SHA = ""


def setup(params):
    global RESULTS, WINNERS, RAW_SHA
    path = Path(params["sweep"])
    blob = path.read_bytes()
    RAW_SHA = digest(blob)
    assert RAW_SHA == params["sweep_sha256"]
    parsed = [json.loads(line) for line in gzip.decompress(blob).splitlines()]
    assert len(parsed) == 214 and all(r["status"] == "ok" for r in parsed)
    RESULTS = {r["case"]: r["result"] for r in parsed}
    WINNERS = source()
    assert set(RESULTS) == {w["case_id"] for w in WINNERS}


def cases():
    for winner in WINNERS:
        yield winner["case_id"], winner


def verify_compound(history, panel):
    axes = panel["axes"]
    expect = [tuple(panel["before_missing"]), tuple(panel["after_missing"])]
    result = []
    for actual in (history.before, history.after):
        with Glucose4(bootstrap_with=cnf(actual)) as independent:
            holes = tuple(
                "".join(word) for word in product("01", repeat=len(axes))
                if not independent.solve(assumptions=pins(axes, word))
            )
        result.append(holes)
    assert result == expect
    assert all(sum(a != b for a, b in zip(i, j, strict=True)) > 1
               for k, i in enumerate(result[1]) for j in result[1][k + 1:])
    return {"solver": "Glucose4", "both_exact_tables_reproduced": True,
            "every_proper_projection_full": True, "pre": expect[0], "post": expect[1]}


def run(case_id, payload):
    started = perf_counter()
    measured = RESULTS[case_id]
    assert payload["receipt_sha256"] == measured["source_sha256"]
    history, _ = load_history(payload)
    assert history.first == tuple(measured["first_axes"])
    spectra, counts = spectroscopy(history, measured)
    archive = [None]
    grades = Counter()
    compound_checks = [{"swap_index": at, **verify_compound(history, panel)}
                       for at, panel in enumerate(measured["swaps"]) if len(panel.get("after_missing", ())) >= 4]
    for row in spectra:
        panel = measured["swaps"][row["swap_index"]]
        axes = tuple(panel["axes"])
        row["axes"] = axes
        for pair in row["literal"]:
            attribution = grade_eight(history, axes, pair, archive)
            pair["attribution"] = attribution
            grades[attribution["status"]] += 1
    return {"case_id": case_id, "sweep_sha256": RAW_SHA, "archived_cut_indices": [
                i for i, _ in history.cuts.values() if i is not None
            ], "spectra": spectra, "literal_union_counts": counts, "independent_compound_checks": compound_checks,
            "signed_attributions": grades, "elapsed_seconds": perf_counter() - started}
