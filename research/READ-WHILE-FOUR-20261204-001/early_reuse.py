"""Post-census, timing-selected look at the first genuinely used fresh name."""

import argparse
from datetime import datetime, timezone
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = HERE.name + "-E001_free_overlap"
sys.path.insert(0, str(ROOT / "experiments" / HERE.name / FAMILY))
from spacing_cases import compact, digest, geometry, read_history, resolve_history, save, summarize


LEDGER = ROOT / "artifacts" / HERE.name / FAMILY / "growth/eligibility.json"
RECEIPT = HERE / "early_reuse.json"
LEDGER_HASH = "58ea39246cf9a92028e95d95cc2f2e05092c5b78bf17edb98cb66b953f47496b"
RULE = ("Exploratory after the primary census. In each of the original 100 histories in ascending frozen index order, "
        "choose its first fresh name, 27, and its first actual reuse after introduction. Include the history iff this "
        "reuse is by birth 40 inclusive and no more than 12 accepted births after introduction. Selection uses timing "
        "alone. On each selected prefix test every original knot immediately before reuse. Stop at the first reuse with "
        "a wholly exact-distance-four original knot, or after all timing-selected histories. Check an opposing-state "
        "pair on identical original inputs for the measured holder. Record any unresolved earlier geometry.")


def read_ledger():
    raw = LEDGER.read_bytes()
    if digest(raw) != LEDGER_HASH:
        raise ValueError("sealed primary eligibility changed")
    ledger = json.loads(raw)
    if ledger["history_count"] != 100 or len(ledger["histories"]) != 100 or ledger["eligible"]:
        raise ValueError("this comparison follows the specified zero-eligible census of 100 histories")
    return ledger


def selection(ledger):
    originals = {v for k in ledger["base"] for v in k}
    paths = {Path(p).stem: p for p in ledger["histories"]}
    rows = []
    for i in range(100):
        case = f"h{i:04d}"
        p = paths[case]
        births_sha = ledger["raw_hashes"][case]["births_sha256"]
        history, births = read_history(resolve_history(p), births_sha, ledger["histories"][p])
        assert history["case"] == case and history["index"] == i and len(births) == 600
        introduced = next((b for b, k in enumerate(births, 1) if set(k) - originals), None)
        use = None
        if introduced is not None:
            assert set(births[introduced - 1]) - originals == {27}
            use = next((b for b in range(introduced + 1, 601) if 27 in births[b - 1]), None)
        delay = use - introduced if use is not None else None
        selected = use is not None and use <= 40 and delay <= 12
        rows.append({"case": case, "index": i, "history_path": p, "births_sha256": births_sha,
                     "introduced": introduced, "first_reuse": use, "delay": delay, "selected": selected})
    return {"evidence_stage": "exploratory after primary census", "rule": RULE,
            "primary_eligibility_sha256": LEDGER_HASH, "histories": len(rows), "holder": 27,
            "histories_with_any_later_use": sum(r["first_reuse"] is not None for r in rows),
            "first_reuse_by_40": sum(r["first_reuse"] is not None and r["first_reuse"] <= 40 for r in rows),
            "first_reuse_within_12_of_introduction": sum(r["delay"] is not None and r["delay"] <= 12 for r in rows),
            "included": sum(r["selected"] for r in rows), "rows": rows}


def opposing_states(laws, original, holder):
    n = max(max(k) for k in laws) + 1
    left = list(range(1, n + 1))
    right = [x if v in original else n + x for v, x in enumerate(left)]
    clauses = [[sign * copy[v] for v in rule] for copy in (left, right) for rule in laws for sign in (1, -1)]
    with Solver(name="cadical195", bootstrap_with=clauses) as s:
        if not s.solve(assumptions=[-left[holder], right[holder]]):
            return None
        true = {lit for lit in s.get_model() if lit > 0}
    states = [sum(1 << v for v, x in enumerate(copy) if x in true) for copy in (left, right)]
    for state in states:
        assert all(len({(state >> v) & 1 for v in law}) > 1 for law in laws)
    difference = states[0] ^ states[1]
    assert not any(difference & (1 << v) for v in original) and difference & (1 << holder)
    return {"stage_knots": len(laws), "raw_states_hex": [hex(s) for s in states], "holder_values": [0, 1],
            "common_start_word_ascending_raw_names": "".join(str((states[0] >> v) & 1) for v in sorted(original)),
            "all_knots_checked_in_both_states": True}


def select():
    selected = selection(read_ledger())
    if RECEIPT.exists():
        old = json.loads(RECEIPT.read_bytes())
        if old["selection"] != selected:
            raise ValueError("previously recorded timing selection differs")
        return old
    receipt = {"selection_logged_utc_before_geometry": datetime.now(timezone.utc).isoformat(),
               "selection_sha256": digest(compact(selected)), "selection": selected,
               "status": "timing_selection_recorded_before_geometry"}
    save(RECEIPT, receipt)
    return receipt


def full_state_check(base, prefix, holder, record):
    """Cross-check the retained witness with complete states, independently of the SAT support search."""
    source = ROOT / "research/FOUR-FROM-A-GROWN-LAYER-20261204-001/independent/short_bond_audit.py"
    spec = spec_from_file_location("old_full_state_geometry", source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    originals = {v for k in base for v in k}
    early = module.exact_early_distances(prefix, holder, originals)
    four = {v for v, row in early["exact"].items() if row["distance"] == 4}
    indices = [i for i, k in enumerate(base) if set(k) <= four]
    assert indices == record["whole_four_ids"]
    pairs = {r["member"]: r for r in record["pairs"]}
    for v, r in early["exact"].items():
        assert pairs[v]["lower_distance"] == pairs[v]["upper_distance"] == r["distance"]
    # The older full-state implementation excludes every support up to size five.
    # Check each remaining size-six upper witness against the same complete states.
    _, half = module.enumerate_states(prefix, holder)
    larger = []
    for v in early["no_bond_through_five_places"]:
        p = pairs[v]
        assert p["lower_distance"] == p["upper_distance"] == 5
        names = p["bond"]["support"]
        loc = [sum(((s >> x) & 1) << j for j, x in enumerate(reversed(names))) for s in half]
        complete = set(loc) | {w ^ ((1 << len(names)) - 1) for w in loc}
        assert int(p["bond"]["allowed_mask"], 16) == sum(1 << w for w in complete)
        assert 0 < len(complete) < 1 << len(names)
        for bit in range(len(names)):
            low = (1 << bit) - 1
            assert len({((w >> (bit + 1)) << bit) | (w & low) for w in complete}) == 1 << (len(names) - 1)
        larger.append(v)
    return {"independent_reader": str(source.relative_to(ROOT)), "reader_sha256": digest(source.read_bytes()),
            "all_allowed_states": early["all_allowed_states"], "names": early["names"],
            "whole_four_ids": indices, "names_without_bond_through_size_five": larger,
            "all_27_minima_replayed": True}


def audit():
    started = perf_counter()
    if not RECEIPT.exists():
        raise ValueError("record the timing-only cohort with select before testing geometry")
    receipt = json.loads(RECEIPT.read_bytes())
    ledger = read_ledger()
    selected = receipt["selection"]
    if selected != selection(ledger) or digest(compact(selected)) != receipt["selection_sha256"]:
        raise ValueError("timing cohort differs from the sealed selection")
    base, holder = ledger["base"], selected["holder"]
    original = {v for k in base for v in k}
    cases = [r for r in selected["rows"] if r["selected"]]
    measurements = []
    winner = None
    for case in cases:
        use = case["first_reuse"]
        _, births = read_history(resolve_history(case["history_path"]), case["births_sha256"], ledger["histories"][case["history_path"]])
        prefix = base + births[:use - 1]
        record = geometry(base, prefix, holder, None)
        summary = summarize(record)
        if not summary["whole_four_ids"] and summary["unresolved_ids"]:
            raise ValueError("a prior selected occurrence cannot yet be excluded from order")
        terminal = opposing_states(base + births, original, holder)
        opposition = terminal if terminal is not None else opposing_states(prefix, original, holder)
        if opposition is None:
            raise ValueError("expected first raw reuse to remain undetermined at the pre-use prefix")
        record.update(case=case["case"], index=case["index"], introduced_at=case["introduced"], first_reuse=use,
                      actual_join=births[use - 1], delay=case["delay"], **summary,
                      opposing_states={"at": "terminal" if terminal is not None else "pre_use", **opposition})
        measurements.append(record)
        if summary["whole_four_ids"]:
            winner = case["case"]
            record["complete_state_geometry_check"] = full_state_check(base, prefix, holder, record)
            break
    receipt.update(status="complete", scored=len(measurements), not_scored_after_first_witness=len(cases) - len(measurements),
                   winner=winner, measurements=measurements, seconds=round(perf_counter() - started, 5))
    save(RECEIPT, receipt)
    return receipt


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("select", "audit"))
    mode = p.parse_args().mode
    result = select() if mode == "select" else audit()
    print(json.dumps({"phase": result["status"], "histories": result["selection"]["histories"],
                      "timing_selected": result["selection"]["included"], "scored": result.get("scored", 0),
                      "winner": result.get("winner")}))
