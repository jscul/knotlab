"""Replay the PAIR-GROW k0 law at its original labels and time one new height-four lower."""

from argparse import ArgumentParser
from collections import Counter
from gzip import compress
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
from subprocess import check_output
import sys
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "ALTERNATE-THINNINGS-20261206-001C"
ARTIFACTS = ROOT / "artifacts" / TICKET / HERE.name
PREREG = ROOT / "research" / TICKET / "preregistration.md"
ARCHIVE = ROOT / "research/PAIR-GROW-20261203-001"
SUPPLY = "GROWN-LOWER-SUPPLY-20261206-001B"
COARSE = ROOT / "artifacts" / SUPPLY / (SUPPLY + "-E001_size_and_supply") / "growth-2.json"
COARSE_SHA = "0360fec0a8966d7670780b22b4aa8315705e39c4c339524c7753f4329df44092"
COARSE_PHYSICAL_SHA = "3cb98e997690e329aa3227c4fb1142af302a20d2b758e912a1619367421ad481"
J_DONOR = ROOT / "artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json"
CALIBRATION_FOUR = ARCHIVE / "out/h4_h3_h2_P6_r0_pair_s_k0_R20_11_r0_pair_s_k0_R20_21_r0_pair_s_k0_R20_61.json"
SEED_DOMAIN = "ALTERNATE-THINNINGS-20261206-001|native4"
SEED = int.from_bytes(sha256(SEED_DOMAIN.encode("ascii")).digest()[:8], "big")
THRESHOLDS = (80, 120)
RETRY = 20
OFFER_CAP = 80_000


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(ARCHIVE))
try:
    import pairgrow as pairgrow
finally:
    sys.path.remove(str(ARCHIVE))

replay = load_module("pairgrow_exact_tripartite_replay", ARCHIVE / "referee-R1/replay.py")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def fingerprint(path):
    path = Path(path).resolve()
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest()}


def write(path, receipt):
    name = Path(path)
    blob = (json.dumps(receipt, separators=(",", ":"), allow_nan=False) + "\n").encode()
    if name.suffix == ".gz":
        blob = compress(blob, mtime=0)
    name.parent.mkdir(parents=True, exist_ok=True)
    scratch = name.with_name("." + name.name + ".writing")
    with scratch.open("xb") as file:
        file.write(blob)
    try:
        name.hardlink_to(scratch)
    finally:
        scratch.unlink()
    return sha256(blob).hexdigest()


def authorize(release, sources):
    commit = check_output(["git", "rev-parse", "--verify", f"{release}^{{commit}}"], cwd=ROOT).decode().strip()
    for path in (PREREG, HERE / "contract.json", *sources):
        stored = check_output(["git", "show", f"{commit}:{path.relative_to(ROOT)}"], cwd=ROOT)
        require(stored == path.read_bytes(), f"Frozen file changed: {path}")
    contract = json.loads((HERE / "contract.json").read_text())
    require(contract["ticket"] == TICKET and contract["status"] == "Frozen", "No frozen native-four contract")
    return commit


def origin():
    source = COARSE.read_bytes()
    require(sha256(source).hexdigest() == COARSE_SHA, "Registered coarse receipt changed")
    record = json.loads(source)
    require(record["outcome"] == "complete" and record["stream"] == 2, "Expected the independently drawn complete coarse layer")
    stage, = [row for row in record["snapshots"] if row["target_sizes"] == ["thinned"]]
    names = stage["physical_name_for_original_index"]
    physical = tuple(tuple(names[n] for n in knot) for knot in stage["roster"])
    require(len(names) == 80 and set(range(81)) - set(names) == {18} and len(physical) == 165,
            "Coarse physical numbering or roster size changed")
    require(digest(physical) == stage["physical_roster_sha256"] == COARSE_PHYSICAL_SHA,
            "Physical coarse roster changed")
    older = j_base(record)
    return physical, {2: older, 3: physical}, fingerprint(COARSE) | {
        "snapshot": "thinned", "physical_sha256": COARSE_PHYSICAL_SHA, "predecessor": fingerprint(J_DONOR)}


def j_base(record):
    donor = json.loads(J_DONOR.read_text())
    upper = tuple(map(tuple, donor["base"]))
    require(donor["group"] == 0 and donor["outcome"] == "selected" and len(upper) == 31
            and digest(upper) == donor["base_sha256"] == record["coarse_sha256"], "The registered 27-name J donor changed")
    return upper


def roster(rows, targets, raw_index, units, tower, selectors, height, layers):
    names = tuple(sorted({name for row in rows for name in row}))
    compact = {name: i for i, name in enumerate(names)}
    bound = {}
    live = [selectors[row] for row in rows]
    for level, knots in sorted(layers.items()):
        bound[level] = {"bound_knots": sum(tower.bound(tower.lits(level, knot), live) for knot in knots),
                        "coarse_knots": len(knots)}
    fine_width = 3 ** height
    return {"targets": tuple(targets), "committed_after_raw_offer": raw_index, "completed_units": units,
            "n": len(names), "fine_group_counts": tuple(sum(v // fine_width == group for v in names) for group in range(3)),
            "physical_name_for_original_index": names, "physical_roster": tuple(rows), "physical_roster_sha256": digest(rows),
            "base": tuple(tuple(compact[v] for v in row) for row in rows),
            "coarse_bindings": bound, "top_bound": tower.bound(tower.top, live),
            "terminal_whole_stage_gate": replay.gate(rows, fine_width)}


def grow(height, upper, layers, seed, *, cap, thresholds=(), unit_limit=None, progress=False):
    """Draw exactly the archived sorted pair-unit proposal law, with an explicit raw ceiling."""
    started = perf_counter()
    cpu_start = process_time()
    width = 3 ** height
    upper_gate = replay.gate(upper, width // 3)
    require(upper_gate["faithful"], "The fixed crossing-only k0 pool requires a faithful coarse roster")
    units = pairgrow.components(upper)
    # Every unwritten typed triple on the coarse stage admits 000. Only written
    # coarse triples can pass the original k0 static test; each contributes all 27 children.
    pools = [tuple(sorted(triple for a, b, c in unit
                          for triple in product(pairgrow.members(a), pairgrow.members(b), pairgrow.members(c))))
             for unit in units]
    universe = sorted(t for pool in pools for t in pool)
    tower = pairgrow.tied.Tower(universe, height, layers)
    selectors = dict(zip(universe, tower.sel, strict=True))
    majority_lits = [tuple(tower.lits(height - 1, knot) for knot in unit) for unit in units]
    setup_seconds = perf_counter() - started
    setup_cpu = process_time() - cpu_start

    rng = Random(seed)
    committed, committed_live, snapshots, offers, log = [], [], [], [], []
    unseen = list(thresholds)
    gate_cost = majority_cost = 0.0
    gate_queries = majority_tests = 0
    reason = "completed_all_units"
    examined = len(units) if unit_limit is None else min(len(units), unit_limit)
    success = committed_at = 0
    for index, (unit, pool, lits) in enumerate(zip(units[:examined], pools, majority_lits)):
        unit_started = perf_counter()
        first = len(offers)
        refused = 0
        attempts = []
        done = capped = False
        while len(attempts) < RETRY and not done and not capped:
            local, local_live, tried, already = [], [], set(), set()
            trial_first = len(offers)
            changed = True
            while True:
                if changed:
                    query_started = perf_counter()
                    live = committed_live + local_live
                    done = all(tower.bound(values, live) for values in lits)
                    majority_cost += perf_counter() - query_started
                    majority_tests += 1
                    if done:
                        break
                options = [t for t in pool if t not in tried and t not in already]
                if not options:
                    break
                if len(offers) == cap:
                    capped = True
                    break
                trial = rng.choice(options)
                query_started = perf_counter()
                reading = replay.gate(committed + local + [trial], width)
                gate_cost += perf_counter() - query_started
                gate_queries += reading["unwritten_rainbow_triples_queried"]
                changed = bool(reading["faithful"])
                missing = reading["extra_forced_NAE_triples"]
                offers.append((trial, changed, missing[0] if missing else None))
                if changed:
                    local.append(trial)
                    local_live.append(selectors[trial])
                    already.add(trial)
                    tried.clear()
                else:
                    refused += 1
                    tried.add(trial)
            attempts.append({"first_raw_index_exclusive": trial_first, "last_raw_index_inclusive": len(offers),
                             "accepted_count": len(local), "committed": done, "capped": capped})
        unit_record = {"unit": index, "crossings": len(unit), "pool_size": len(pool), "done": done,
                       "attempts": attempts, "knots": len(local), "refused": {"gate": refused} if refused else {},
                       "raw_offers": len(offers) - first, "seconds": perf_counter() - unit_started}
        log.append(unit_record)
        if done:
            success += 1
            committed_at = len(offers)
            committed.extend(local)
            committed_live.extend(local_live)
            available = len({v for triple in committed for v in triple})
            reached = [goal for goal in unseen if goal <= available]
            if reached:
                unseen = unseen[len(reached):]
                snapshots.append(roster(committed, reached, len(offers), success, tower, selectors, height, layers))
        if progress:
            print(json.dumps({"phase": "growth", "unit": index, "done": done, "retry_attempts": len(attempts),
                              "committed_knots": len(committed), "total_raw_offers": len(offers),
                              "seconds": round(perf_counter() - started, 3)}), flush=True)
        if not done:
            reason = "raw_offer_ceiling" if capped else "native_unit_retry_limit"
            break
    else:
        if examined < len(units):
            reason = "archived_calibration_units_only"
    terminal = digest(committed)
    if snapshots and snapshots[-1]["physical_roster_sha256"] == terminal:
        snapshots[-1]["targets"] += ("terminal",)
    else:
        snapshots.append(roster(committed, ("terminal",), committed_at, success, tower, selectors, height, layers))
    snapshots[-1]["observation_raw_offer_count"] = len(offers)
    snapshots[-1]["terminal_completed_units"] = success
    assert all(snapshot["terminal_whole_stage_gate"]["faithful"] for snapshot in snapshots)
    if reason == "completed_all_units":
        assert snapshots[-1]["coarse_bindings"][height-1]["bound_knots"] == len(upper)
    # A failed attempt may contain accepted local births; only complete units stay in the lower.
    counts = Counter(ok for _, ok, _ in offers)
    return {"height": height, "width_per_group": width, "ambient_names": width * 3,
            "unused_coarse_positions": sorted(set(range(width)) - {v for knot in upper for v in knot}),
            "seed": seed, "offer_cap": cap, "retry": RETRY, "unit_count": len(units), "committed_units": success,
            "coarse_sha256": digest(upper), "coarse_gate": upper_gate, "unit_sizes": tuple(map(len, units)),
            "pool_size": len(universe), "outcome": reason, "completed_native_layer": reason == "completed_all_units",
            "unreached_checkpoints": unseen, "unit_history": log, "snapshots": snapshots,
            "raw_offers": len(offers), "accepted_local_including_discarded": counts[True], "refused": counts[False],
            "offer_trace": offers, "offer_trace_sha256": digest(offers),
            "unthinned": True, "elapsed_seconds": perf_counter() - started,
            "CPU_seconds": process_time() - cpu_start, "setup_seconds": setup_seconds, "setup_CPU_seconds": setup_cpu,
            "seconds_in_gate": gate_cost, "gate_literal_queries": gate_queries, "seconds_in_majority": majority_cost,
            "majority_passes_tested": majority_tests, "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}


def compact_archive_calibration(data, known, label, cap):
    result = data["snapshots"][-1]
    expected = tuple(map(tuple, known["knots list"]))
    assert result["physical_roster"] == expected
    assert result["terminal_whole_stage_gate"]["faithful"] == known["grown"]["gate"]
    assert result["top_bound"] == known["grown"]["top bound"]
    archived_log = tuple((r["unit"], r["crossings"], r["attempts"], r["done"], r["knots"], r["refused"])
                         for r in known["units"][:cap])
    new_log = tuple((r["unit"], r["crossings"], len(r["attempts"]), r["done"], r["knots"], r["refused"])
                    for r in data["unit_history"])
    assert new_log == archived_log
    return {k: v for k, v in data.items() if k not in {"offer_trace", "snapshots", "unit_history"}} | {
        "archive": label, "archive_unit_history_matches": True, "archive_committed_roster_matches": True,
        "archived_outcome": known["finished"], "read": result}


def calibrate(target):
    if target == "native3":
        source = json.loads(COARSE.read_text())
        upper = j_base(source)
        data = grow(3, upper, {2: upper}, source["seed"], cap=OFFER_CAP)
        terminal = data["snapshots"][-1]
        assert terminal["physical_roster"] == tuple(map(tuple, source["all_retained_raw_knots"]))
        assert data["raw_offers"] == source["total_proposals"] and data["completed_native_layer"]
        original_trace = tuple((i, t, ok) for i, t, ok in raw_native_trace(data))
        assert digest(original_trace) == source["proposals_sha256"]
        return {k: v for k, v in data.items() if k not in {"offer_trace", "snapshots", "unit_history"}} | {
            "archive": fingerprint(COARSE), "archive_whole_proposal_digest_matches": True,
            "archive_committed_roster_matches": True, "archive_offer_count_matches": True}
    closed = json.loads(CALIBRATION_FOUR.read_text())
    layers = {int(h): tuple(map(tuple, knots)) for h, knots in closed["layers"].items()}
    tested_units = 6 if target == "archived4-first6" else 7
    data = grow(4, layers[3], layers, 61, cap=OFFER_CAP, unit_limit=tested_units)
    return compact_archive_calibration(data, closed["rows"][0], fingerprint(CALIBRATION_FOUR), tested_units)


def raw_native_trace(data):
    retained = 0
    for unit in data["unit_history"]:
        for attempt in unit["attempts"]:
            accepted = 0
            for knot, ok, _ in data["offer_trace"][attempt["first_raw_index_exclusive"]:attempt["last_raw_index_inclusive"]]:
                yield retained + accepted + 1, knot, ok
                accepted += ok
            if attempt["committed"]:
                retained += accepted


def production(release):
    upper, layers, source = origin()
    require(set(range(81)) - {x for row in upper for x in row} == {18}, "Incorrect ambient physical input")
    data = grow(4, upper, layers, SEED, cap=OFFER_CAP, thresholds=THRESHOLDS, progress=True)
    assert all(54 not in row and 55 not in row and 56 not in row for row, _, _ in data["offer_trace"])
    return data | {"source": source, "seed_domain": SEED_DOMAIN, "release": release,
                   "implementation": fingerprint(Path(__file__))}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("native3", "archived4-first6", "archived4-full", "native4"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--release")
    args = parser.parse_args()
    if args.mode == "native4":
        require(args.release is not None, "A sealed release is required before drawing the prospective seed")
        result = production(authorize(args.release, (Path(__file__),)))
    else:
        result = calibrate(args.mode)
    receipt = write(args.output, result)
    print(json.dumps({"receipt_sha256": receipt, "mode": args.mode, "outcome": result["outcome"],
                      "offers": result["raw_offers"], "seconds": result["elapsed_seconds"]}, sort_keys=True))


if __name__ == "__main__":
    main()
