"""Time physical replay on released prefixes, with zero new proposals or target reads."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from statistics import median
from subprocess import check_output
import sys
from time import perf_counter

from frame_audit import ROOT, SEAL, SOURCES, require


CODE = "302855e22f2bd07fb4302f42680576de656d3e0d"
PHYSICAL = f"experiments/WEIGHTED-PASSING-20261205-001A/WEIGHTED-PASSING-20261205-001A-E001_sampling"
CAPS = (16, 32, 64)


def physical_record(base, ledger):
    """Choose the first recorded path to the old absolute 64/512 clock."""
    routes = {"root": ()}
    for entry in ledger:
        if entry["kind"] == "raw":
            path = entry["path"]
            raw = entry["raw"]
            routes[path] += (raw,)
            if raw[1] == CAPS[-1] and raw[5] == "accepted" and raw[0] <= 512:
                return tuple(map(tuple, base)), routes[path], path
        elif entry["kind"] == "stratify":
            for child in entry["children"]:
                routes[child["path"]] = routes[entry["path"]]
        elif entry["kind"] == "resample":
            for child in entry["children"]:
                routes[child["child"]] = routes[child["parent"]]
    return None


def archived_fixture():
    for arm in ("defensive", "stratified"):
        for i in range(128):
            path = f"{SOURCES}/{arm}/root-{i}.json.gz"
            raw = check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
            family = json.loads(gzip.decompress(raw))
            if picked := physical_record(family["real_start"], family["ledger"]):
                return picked, {"arm": arm, "family": i, "file_sha256": sha256(raw).hexdigest(), "file": path}
    raise ValueError("No archived terminal lineage reaches the declared timing sizes")


def inherited_physical():
    source = f"{PHYSICAL}/stages.py"
    blob = check_output(["git", "show", f"{CODE}:{source}"], cwd=ROOT)
    require((ROOT / source).read_bytes() == blob, "The physical timing adapter changed after seal")
    sys.path.insert(0, str(ROOT / PHYSICAL))
    from stages import predecessors
    physical_reader, _, native = predecessors()
    return native.Held, physical_reader.logic.gate_book


def timed_prefix(factory, cache, base, raw, terminal):
    physical = factory(base)
    gate = cache()
    require(gate.check(base)["passes"], "The archived trial lower stage fails the native gate")
    counts = Counter()
    age = width = 0
    timings = Counter()
    for number, next_birth, pair, third, k, expected, reason in raw:
        width = physical.n
        pair, law = tuple(pair), tuple(k)
        require(pair in physical.fans and next_birth == age + 1, "A timing replay changes the native payer or accepted clock")
        now = perf_counter()
        if third in pair or law in physical.have:
            actual, why = "repeat", None
        else:
            physical.add(law)
            if physical.bad_fan((law,)):
                actual, why = "rejected", "three_held_laws"
            elif third == width:
                actual, why = "accepted", "fresh"
            else:
                began = perf_counter()
                physical_check = gate.check(tuple(physical.knots))
                timings["whole_stage_seconds"] += perf_counter() - began
                counts["word_scan"] += 1
                actual, why = ("accepted" if physical_check["passes"] else "rejected"), "word_scan"
            if actual == "rejected":
                physical.undo(width)
        timings["raw_seconds"] += perf_counter() - now
        require((actual, why) == (expected, reason), f"Native timing replay changed raw outcome {number}")
        counts[actual] += 1
        age += (actual == "accepted")
        if age == terminal:
            require(sum(counts[x] for x in ("accepted", "rejected", "repeat")) == number, "Native raw clock differs")
            return {"absolute_accepted": age, "raw": number, "width": physical.n,
                    "counts": dict(counts), "replay_seconds": timings["raw_seconds"], "whole_stage_seconds": timings["whole_stage_seconds"]}
    raise ValueError("An archived timing case ended before its registered size")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write", type=Path)
    args = cli.parse_args()
    (base, raw, path), auth = archived_fixture()
    held, bank = inherited_physical()
    trials = {}
    for n in CAPS:
        rows = [timed_prefix(held, bank, base, raw, n) for _ in range(3)]
        require(all({k: v for k, v in x.items() if not k.endswith("seconds")} ==
                    {k: v for k, v in rows[0].items() if not k.endswith("seconds")} for x in rows),
                "Repeated timings alter physical results")
        trials[n] = {"rows": rows, "median_seconds": median(x["replay_seconds"] for x in rows)}
    out = {"science_seal": SEAL, "adapter_code": CODE, "archive": auth | {"path": path},
           "growth_draws": 0, "target_reads": 0, "whole_stage_raw_timing_only": trials,
           "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}
    text = json.dumps(out, indent=2, sort_keys=True) + "\n"
    if args.write:
        args.write.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
