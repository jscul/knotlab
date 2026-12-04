"""Exact geometry on the real pre-use stage of every occurrence in the sealed eligibility roster."""

import argparse
import base64
from collections import Counter
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
import zlib

from pysat.solvers import Solver

from spacing_stage import GeometryStage


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "artifacts" / HERE.parent.name / HERE.name
OUT = DATA / "spacing"
EARLIER = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
ARCHIVE = ROOT / "artifacts" / EARLIER / (EARLIER + "-E001_independent_start")
EARLIER_RESEARCH = ROOT / "research" / EARLIER


def compact(data):
    return json.dumps(data, separators=(",", ":")).encode("ascii")


def digest(data):
    return sha256(data).hexdigest()


def save(path, value, compressed=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (gzip.compress(compact(value), compresslevel=6, mtime=0) if compressed else
           (json.dumps(value, indent=2) + "\n").encode())
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(raw)
    temporary.replace(path)
    return digest(raw)


def twin_check(prefix, originals, holder):
    """Check eligibility independently of spacing by pinning opposite holders on shared starts."""
    names = sorted({v for k in prefix for v in k})
    left = {v: i for i, v in enumerate(names, 1)}
    right = {v: i + len(names) for v, i in left.items()}
    for v in originals:
        right[v] = left[v]
    clauses = [[sign * copy[v] for v in law] for copy in (left, right) for law in prefix for sign in (1, -1)]
    with Solver(name="cadical195", bootstrap_with=clauses) as solver:
        # Complementing a whole NAE state realizes the opposite direction too.
        return not solver.solve(assumptions=[left[holder], -right[holder]])


@lru_cache(maxsize=8)
def read_history(path, births_hash, history_hash):
    source = Path(path).read_bytes()
    if digest(source) != history_hash:
        raise ValueError("the history file differs from its sealed receipt")
    history = json.loads(source)
    if "births" in history:
        births = history["births"]
        raw = compact(births)
    else:
        raw = zlib.decompress(base64.b64decode(history["births_zlib"], validate=True))
        births = json.loads(raw)
    if digest(raw) != births_hash or history["births_sha256"] != births_hash:
        raise ValueError("history births do not match their sealed hash")
    return history, births


def resolve_history(relative):
    path = Path(relative)
    options = (ROOT / path, DATA / path, DATA / "growth" / path)
    return next((p for p in options if p.is_file()), options[0])


def validate_occurrence(row, base, history_hash):
    path = resolve_history(row["history_path"])
    history, births = read_history(path, row["births_sha256"], history_hash)
    use, holder = row["use"], row["holder"]
    if history["case"] != row["case"] or history["index"] != row["index"] or not (1 <= use <= len(births)):
        raise ValueError("occurrence does not identify its archived history and valid birth")
    if births[use - 1] != row["joining"] or holder not in row["joining"]:
        raise ValueError("the recorded joining birth does not use this holder")
    prefix = base + births[:use - 1]
    if prefix != row["pre_use_stage"] or digest(compact(prefix)) != row["pre_use_stage_sha256"]:
        raise ValueError("pre-use stage differs from the archived prefix")
    originals = {v for k in base for v in k}
    first = next((i for i, law in enumerate(births, 1) if holder in law), None)
    if holder in originals or first is None or not (first <= row["determined_at"] < use):
        raise ValueError("holder was not made and determined before this actual use")
    if not twin_check(prefix, originals, holder):
        raise ValueError("opposite holder values are allowed at identical starting inputs before this use")
    return first


def decisive_nonfour(pair):
    if pair["infinite"]:
        return "no_finite_bond"
    if pair["upper_distance"] is not None and pair["upper_distance"] < 4:
        return "upper_bound_below_four"
    if pair["lower_distance"] is not None and pair["lower_distance"] > 4:
        return "lower_bound_above_four"
    return None


def is_four(pair):
    return pair["lower_distance"] == pair["upper_distance"] == 4 and not pair["infinite"]


def geometry(base, prefix, holder, cap):
    begin = perf_counter()
    if len(base) != 32 or len(set(tuple(sorted(k)) for k in base)) != 32:
        raise ValueError("expected the 32 distinct original knots")
    originals = sorted({v for k in base for v in k})
    if len(originals) != 27 or holder in originals or prefix[:len(base)] != base:
        raise ValueError("expected 27 original members, the real nonoriginal holder and the intact base")
    stage = GeometryStage(prefix)
    try:
        if holder not in stage.index:
            raise ValueError("the real holder is absent from the pre-use stage")
        pairs = {v: stage.measure(holder, v, cap) for v in originals}
        knots = []
        for i, law in enumerate(base):
            record = {"index": i, "members": law}
            if all(is_four(pairs[v]) for v in law):
                record["whole_four"] = "yes"
            else:
                decisive = next((v for v in law if decisive_nonfour(pairs[v]) is not None), None)
                if decisive is None:
                    record["whole_four"] = "unresolved"
                else:
                    record.update(whole_four="no", counterexample_member=decisive,
                                  reason=decisive_nonfour(pairs[decisive]))
            knots.append(record)
        return {"prefix_sha256": digest(compact(prefix)), "prefix_knots": len(prefix),
                "holder": holder, "original_names": originals, "pairs": list(pairs.values()),
                "knots": knots, "quintet_cap_per_pair": cap,
                "certificate": {"raw_names_in_state_bit_order": stage.names,
                                "full_state_hex": [hex(s) for s in stage.reader.states],
                                "extra_constrained_subsets": [{"support": stage.raw_support(t), "missing_word": word}
                                     for t, word in sorted(stage.new_blockers.items())],
                                "projection_sat_queries": stage.reader.sat_queries},
                "seconds": round(perf_counter() - begin, 6)}
    finally:
        stage.reader.close()


def summarize(record):
    pairs = record["pairs"]
    knots = record["knots"]
    return {"whole_four_ids": [k["index"] for k in knots if k["whole_four"] == "yes"],
            "excluded_ids": [k["index"] for k in knots if k["whole_four"] == "no"],
            "unresolved_ids": [k["index"] for k in knots if k["whole_four"] == "unresolved"],
            "original_member_order": record["original_names"],
            "exact_member_distances": [p["lower_distance"] if p["status"] == "exact" else None for p in pairs],
            "other_member_bounds": [{"member": p["member"], "lower": p["lower_distance"], "upper": p["upper_distance"],
                                     "infinite": p["infinite"]} for p in pairs if p["status"] != "exact"],
            "measurement_seconds": record["seconds"]}


def calibrate():
    source_path = ARCHIVE / "growth/selection.json"
    sealed = json.loads(source_path.read_bytes())
    base, births, holder = sealed["base"], sealed["births"], sealed["holder"]
    scope9 = next(r for r in json.loads((EARLIER_RESEARCH / "milestones.json").read_bytes())["stages"]
                  if r["after_birth"] == 9)
    scope378 = json.loads((EARLIER_RESEARCH / "whole_start.json").read_bytes())
    stages = []
    for end, expected_pairs, expected_ids in ((9, scope9["pairs"], [3, 5, 6, 9, 16, 19]),
                                              (378, scope378["pairs"], [])):
        prefix = base + births[:end]
        record = geometry(base, prefix, holder, None)
        summary = summarize(record)
        expected = {p["member"]: (p["lower_distance"], p["upper_distance"], p["infinite"]) for p in expected_pairs}
        assert all((p["lower_distance"], p["upper_distance"], p["infinite"]) == expected[p["member"]]
                   for p in record["pairs"])
        assert summary["whole_four_ids"] == expected_ids and not summary["unresolved_ids"]
        if end == 378:
            assert Counter(summary["exact_member_distances"]) == {2: 7, 3: 20}
        determined = twin_check(prefix, set(record["original_names"]), holder)
        assert determined == (end == 378)
        filename = f"calibration-after-{end:03d}.json.gz"
        checksum = save(OUT / filename, record, compressed=True)
        stages.append({"after_birth": end, "next_birth": end + 1, "holder": holder,
                       "determined_by_originals": determined,
                       "certificate": filename, "certificate_sha256": checksum, **summary})
    result = {"source": str(source_path.relative_to(ROOT)), "source_sha256": digest(source_path.read_bytes()),
              "scope": "historical positive geometry after birth 9 and pre-use negative geometry before birth 379",
              "stages": stages}
    save(OUT / "calibration.json", result)
    return [(s["after_birth"], len(s["whole_four_ids"]), s["measurement_seconds"]) for s in stages]


def run(eligibility, expected, cap):
    started = perf_counter()
    raw = eligibility.read_bytes()
    roster_sha = digest(raw)
    if expected and expected != roster_sha:
        raise ValueError("eligibility file differs from the supplied sealed digest")
    data = json.loads(raw)
    base, rows = data["base"], data["eligible"]
    if data["history_count"] != 100 or len(data["histories"]) != 100 or len(data["raw_hashes"]) != 100:
        raise ValueError("the sealed eligibility roster must cover all 100 registered histories")
    if digest(compact(base)) != data["base_sha256"]:
        raise ValueError("the original layer differs from the sealed base")
    keys = [(r["case"], r["use"], r["holder"]) for r in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate eligible occurrence")
    output = []
    for row in rows:
        if row["births_sha256"] != data["raw_hashes"][row["case"]]["births_sha256"]:
            raise ValueError("the occurrence identifies a different set of births than its sealed history")
        first = validate_occurrence(row, base, data["histories"][row["history_path"]])
        if not str(row["case"]).isalnum():
            raise ValueError("history ID is not a plain alphanumeric identifier")
        common = {k: row[k] for k in ("case", "index", "use", "holder", "determined_at", "joining", "births_sha256")}
        common.update(first_appearance=first, pre_use_stage_sha256=row["pre_use_stage_sha256"])
        record = geometry(base, row["pre_use_stage"], row["holder"], cap)
        assert record["prefix_sha256"] == common["pre_use_stage_sha256"]
        filename = f"{row['case']}-birth-{row['use']:03d}-holder-{row['holder']}.json.gz"
        record.update(occurrence=common, opposite_holder_at_same_start_before_use="UNSAT")
        checksum = save(OUT / filename, record, compressed=True)
        output.append({**common, **summarize(record), "certificate": filename, "certificate_sha256": checksum})
    counts = {"histories_in_eligibility_roster": data["history_count"],
              "histories_with_eligible_uses": len({r["case"] for r in rows}),
              "eligible_uses": len(rows), "member_occurrences": 27 * len(rows),
              "original_knot_occurrences": 32 * len(rows),
              "uses_with_at_least_one_whole_four": sum(bool(r["whole_four_ids"]) for r in output),
              "whole_four_knot_occurrences": sum(len(r["whole_four_ids"]) for r in output),
              "excluded_knot_occurrences": sum(len(r["excluded_ids"]) for r in output),
              "unresolved_knot_occurrences": sum(len(r["unresolved_ids"]) for r in output),
              "all_27_pair_minima_exact_at_uses": sum(all(x is not None for x in r["exact_member_distances"])
                                                       for r in output)}
    assert counts["original_knot_occurrences"] == sum(counts[k] for k in
                ("whole_four_knot_occurrences", "unresolved_knot_occurrences", "excluded_knot_occurrences"))
    result = {"schema_version": 1, "eligibility_path": str(eligibility.resolve().relative_to(ROOT)),
              "eligibility_sha256": roster_sha, "base_sha256": digest(compact(base)), "base": base,
              "scope": "Intact prefix ending strictly before each actual eligible use; all 32 original knots at that same occurrence.",
              "determination_check": "separate copies with shared original names and opposite holder values",
              "quintet_cap_per_pair": cap, "counts": counts, "occurrences": output,
              "seconds": round(perf_counter() - started, 5)}
    save(OUT / "summary.json", result)
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    sub.add_parser("calibrate")
    measure = sub.add_parser("measure")
    measure.add_argument("--input", type=Path, default=DATA / "growth/eligibility.json")
    measure.add_argument("--expected-sha256")
    measure.add_argument("--max-quintets-per-pair", type=int)
    args = p.parse_args()
    if args.mode == "calibrate":
        print(json.dumps(calibrate()))
    else:
        if args.max_quintets_per_pair is not None and args.max_quintets_per_pair < 0:
            p.error("quintet cap must be nonnegative")
        print(json.dumps(run(args.input, args.expected_sha256, args.max_quintets_per_pair), sort_keys=True))


if __name__ == "__main__":
    main()
