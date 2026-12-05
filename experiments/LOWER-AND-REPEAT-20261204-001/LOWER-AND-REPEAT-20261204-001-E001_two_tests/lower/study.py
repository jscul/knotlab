"""Replay selection, individual deletions, and registered private controls at birth 2035."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import actual
from comparator import digest, members, sponsors, test_roster
from private_core import private_core

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "lower"
SOURCE = (ROOT / "artifacts/FREE-FIX-JOINT-126-20261204-001/"
          "FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/stream/history.json")
EXPECTED = "516dfaaefa8629046db10d809c5076f44525cab2aa6c56de35f644288ffd7da4"
TARGETS = (0xaffd, 0x7ff5002)
Y = 126


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    canonical = json.loads(json.dumps(value))
    if path.exists():
        if json.loads(path.read_text()) != canonical:
            raise ValueError(f"replay disagrees with {path}")
        return
    with path.open("x") as fh:
        json.dump(canonical, fh, indent=2)
        fh.write("\n")


def read_source():
    payload = SOURCE.read_bytes()
    if sha256(payload).hexdigest() != EXPECTED:
        raise ValueError("immutable input SHA-256 changed")
    row = json.loads(payload)
    base = list(map(tuple, row["base"]))
    births = list(map(tuple, row["births"]))
    if (len(base) != 32 or len(births) != 2035 or births[-1] != (39, 79, 777)
            or members(base) != set(range(27)) or members(base + births) != set(range(791))):
        raise ValueError("unexpected archived event")
    return base, births[:-1], births[-1]


def selected_receipts(base, previous, join):
    relative = str(SOURCE.relative_to(ROOT))
    header = {"schema_version": 1, "source_file": relative, "source_sha256": EXPECTED,
              "holder": Y, "join": list(join)}
    f = OUT / "actual/paths.json"
    if not f.exists():
        write_json(f, {**header, **actual.choose_supports(base, previous, join, Y, TARGETS)})
    paths = json.loads(f.read_text())
    if paths["stage_before_sha256"] != digest(base + previous) or paths["source_sha256"] != EXPECTED:
        raise ValueError("real path receipt does not refer to this archived stage")
    return paths


def read_actual(base, previous, join, paths, winner):
    rank = winner["rank"]
    f = OUT / f"actual/support-{rank:02d}.json"
    if not f.exists():
        raw = actual.actual_panel(base, previous, join, Y, TARGETS, winner["support"])
        write_json(f, {**raw, "schema_version": 1, "source_file": str(SOURCE.relative_to(ROOT)),
                       "source_sha256": EXPECTED, "holder": Y, "join": list(join), "scoring": winner})
    measured = json.loads(f.read_text())
    if (measured["source_sha256"] != EXPECTED or measured["scoring"] != winner or
            measured["stage_before_sha256"] != paths["stage_before_sha256"] or
            len(measured["deletions"]) != len(base)):
        raise ValueError(f"incorrect actual panel {rank}")
    return measured


def compare_support(base, previous, join, rank, actual_panel, rebuild):
    source = base + previous
    old_width = max(members(source)) + 1
    support = actual_panel["support"]
    bins = [{name: (word >> name) & 1 for name in support} for word in TARGETS]
    ports = (Y, *join)
    seen = {}
    cores, arms, times = [], [], []
    deferred = []
    offered = 0
    for order in ("descending", "ascending"):
        core_path = OUT / f"controls/core-{rank:02d}-{order}.json"
        if not core_path.exists():
            core = private_core(source, bins, ports, shared=support + [Y], fresh_start=old_width, order=order)
            write_json(core_path, core)
        core = json.loads(core_path.read_text())
        indices = tuple(core["source_indices"])
        if (core["source_laws"] != [list(source[k]) for k in indices]
                or core["before_tables"] != actual_panel["intact_four_place_words"]["before"]
                or core["order"] != order or set(core["shared"]) != set(support + [Y])):
            raise ValueError("private core and source disagree")
        cores.append({"constructor_order": order, "source_laws": len(indices), "file": core_path.name,
                      "same_as_order": seen.get(indices), "sha256": sha256(core_path.read_bytes()).hexdigest()})
        if indices in seen:
            continue
        seen[indices] = order
        for label, retained, slug in (("full pre-use context", source, "full"), ("original lower only", base, "lower")):
            for mode, sponsor, origin in sponsors(core, retained, source, join, old_width):
                offered += 1
                arm_id = offered
                file = OUT / f"controls/arm-{rank:02d}-{arm_id:02d}.json"
                if any(row["matched"] for row in arms) and not file.exists():
                    deferred.append({"arm": arm_id, "core_order": order, "context": slug, "sponsorship": mode})
                    continue
                if rebuild or not file.exists():
                    start = perf_counter()
                    trial = test_roster(base, source, actual_panel, core, label, mode, sponsor, origin, bins)
                    timing = perf_counter() - start
                    times.append({"arm": arm_id, "seconds": round(timing, 4)})
                    trial.update(rank=rank, support=support, core_file=core_path.name,
                                 source_sha256=EXPECTED, core_order=order, arm=arm_id)
                    write_json(file, trial)
                result = json.loads(file.read_text())
                failures = [name for name, passes in result["conditions"].items() if not passes]
                arms.append({"arm": arm_id, "file": file.name, "core_order": order, "source_laws": len(indices),
                             "context": slug, "sponsor_mode": mode, "matched": result["matched"],
                             "failed_conditions": failures,
                             "wrong_sign_laws_by_bin": result["all_lower_deletions"]["wrong_sign_laws_by_bin"],
                             "before_gate": result["whole_gates"]["before"]["passes"],
                             "after_gate": result["whole_gates"]["after"]["passes"]})
                print(f"rank {rank:02d} arm {arm_id} {order} {slug} {mode} matched {result['matched']}", flush=True)
    if offered > 8:
        raise ValueError("exceeded preregistered private alternative limit")
    record = {"rank": rank, "support": support, "bins_in_source": actual_panel["bins"],
              "actual_wrong_sign_laws_by_bin": actual_panel["released_start_by_bin"],
              "real_release_count_for_matching": len(actual_panel["release_witnesses"]),
              "intact_table_sizes_before_after": {k: list(map(len, v)) for k, v in
                                                  actual_panel["intact_four_place_words"].items()},
              "cores": cores, "arms": arms, "matched_arms": [row["arm"] for row in arms if row["matched"]],
              "possible_registered_rosters": offered, "untested_after_first_match": deferred,
              "stopping_rule": "First fully matched comparator suffices on each final actual-zero support. "
                               "Previously completed secondary contexts are preserved as diagnostics."}
    write_json(OUT / f"controls/support-{rank:02d}.json", record)
    if times and not (OUT / f"controls/timing-{rank:02d}.json").exists():
        write_json(OUT / f"controls/timing-{rank:02d}.json", {"elapsed_seconds_by_completed_arm": times})
    return record


def run(*, rebuild=False):
    base, previous, join = read_source()
    paths = selected_receipts(base, previous, join)
    last = {tuple(o["support"]) for o in paths["orders"].values()}
    positive = []
    results = []
    checked = []
    for winner in paths["scoring_order"]:
        rank, support = winner["rank"], winner["support"]
        panel = read_actual(base, previous, join, paths, winner)
        released = panel["released_start_by_bin"]
        checked.append({"rank": rank, "actual_wrong_sign_laws_by_bin": released})
        if any(released):
            positive.append(rank)
            control = compare_support(base, previous, join, rank, panel, rebuild)
            results.append(control)
            if control["matched_arms"]:
                break
    if not positive:
        for winner in paths["scoring_order"]:
            rank = winner["rank"]
            if tuple(winner["support"]) in last:
                panel = json.loads((OUT / f"actual/support-{rank:02d}.json").read_text())
                results.append(compare_support(base, previous, join, rank, panel, rebuild))
    summary = {
        "archived_source_sha256": EXPECTED, "base_knots": len(base), "before_birth": 2034, "after_birth": 2035,
        "holder": Y, "joined_names": join, "target_words": [hex(word) for word in TARGETS],
        "bin_holder_masks": {"before": [3, 3], "after": [1, 2]},
        "tested_distinct_supports": len(checked), "planned_distinct_supports": len(paths["scoring_order"]),
        "positive_support_ranks": positive, "lower_knots_omitted_individually_per_rank": len(base),
        "actual_lower_panels": checked, "wrong_sign_readouts": len(checked)*len(base)*2,
        "full_pin_zero_reason": "each originally allowed complete target word satisfies every starting NAE",
        "private_comparisons": results,
        "interpretation": "The bins pin only the named original inputs. This compares conditional establishment at "
                          "the actual determining birth; it does not constitute a later free use of 126. "
                          "A numerical zero from a failed whole-stage or prefix gate is diagnostic only. "
                          "Complements supply two signed checks of one reversal-symmetric event.",
    }
    write_json(OUT / "summary.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck-arms", action="store_true", help="recalculate private checks even when receipts exist")
    args = parser.parse_args()
    run(rebuild=args.recheck_arms)
