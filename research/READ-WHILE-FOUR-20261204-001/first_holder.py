"""Measure all 32 original knots at the first fresh distinction in each frozen history."""

import argparse
import base64
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from io import BytesIO
import gzip
import json
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = HERE.name + "-E001_free_overlap"
DATA = ROOT / "artifacts" / HERE.name / FAMILY
sys.path.append(str(ROOT / "experiments" / HERE.name / FAMILY))
from spacing_stage import GeometryStage, _spacing


def compact(obj):
    return json.dumps(obj, separators=(",", ":")).encode()


def read_history(path, expected_file_hash):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected_file_hash:
        raise ValueError(f"unsealed input {path}")
    history = json.loads(raw)
    archive = zlib.decompress(base64.b64decode(history["births_zlib"], validate=True))
    if sha256(archive).hexdigest() != history["births_sha256"]:
        raise ValueError("births do not match the archive")
    return history, json.loads(archive)


def measure(payload):
    relative, file_hash, base = payload
    history, births = read_history(ROOT / relative, file_hash)
    original = {v for knot in base for v in knot}
    appearance = next((i for i, knot in enumerate(births, 1) if set(knot) - original), None)
    if appearance is None:
        return {"case": history["case"], "appearance": None}
    fresh, = set(births[appearance - 1]) - original
    if fresh != 27:
        raise ValueError("unexpected first fresh name")
    prefix = base + births[:appearance]
    stage = GeometryStage(prefix)
    try:
        pairs = {v: stage.measure(fresh, v) for v in sorted(original)}
        for item in pairs.values():
            item.pop("seconds")
        verdict = [_spacing.all_four([pairs[v] for v in knot]) for knot in base]
        exact_four = [v for v, p in pairs.items() if p["lower_distance"] == p["upper_distance"] == 4]
        whole = [i for i, x in enumerate(verdict) if x == "yes"]
        unresolved = [i for i, x in enumerate(verdict) if x == "unresolved"]
        details = {"case": history["case"], "through_birth": appearance,
                   "stage_sha256": sha256(compact(prefix)).hexdigest(), "holder": fresh,
                   "members": pairs, "name_order": stage.names,
                   "full_states": [hex(state) for state in stage.reader.states],
                   "blockers": [{"support": stage.raw_support(t), "missing": word}
                                for t, word in sorted(stage.new_blockers.items())]}
        out = DATA / "first_holder" / (history["case"] + ".json.gz")
        out.parent.mkdir(parents=True, exist_ok=True)
        buf = BytesIO()
        with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as stream:
            stream.write(compact(details))
        out.write_bytes(buf.getvalue())
        later = [i for i, k in enumerate(births, 1) if i > appearance and fresh in k]
        return {"case": history["case"], "seed": history["seed"], "holder": fresh,
                "appearance": appearance, "joining": births[appearance - 1],
                "first_later_use": min(later, default=None), "later_uses": len(later),
                "whole_four_ids": whole, "unresolved_ids": unresolved, "distance_four_members": exact_four,
                "later_eligible_uses": [r["use"] for r in history["preuse_checks"]
                                        if r["holder"] == fresh and r["eligible"]],
                "certificate": str(out.relative_to(ROOT)), "certificate_sha256": sha256(buf.getvalue()).hexdigest()}
    finally:
        stage.reader.close()


def main(workers):
    source = DATA / "growth/eligibility.json"
    ledger = json.loads(source.read_bytes())
    inputs = [(k, val, ledger["base"]) for k, val in sorted(ledger["histories"].items())]
    if len(inputs) != 100:
        raise ValueError("the sealed census is incomplete")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(measure, inputs))
    with_holder = [row for row in rows if row["appearance"] is not None]
    near = [row for row in with_holder if row["whole_four_ids"]]
    result = {"eligibility_sha256": sha256(source.read_bytes()).hexdigest(),
              "histories": len(rows), "histories_with_first_fresh_holder": len(with_holder),
              "with_whole_four_at_first_appearance": len(near),
              "with_later_use_of_same_holder": sum(row["later_uses"] > 0 for row in with_holder),
              "with_whole_four_then_later_use": sum(row["later_uses"] > 0 for row in near),
              "with_whole_four_then_eligible_use": sum(bool(row["later_eligible_uses"]) for row in near),
              "unresolved_history_knot_pairs": sum(len(row["unresolved_ids"]) for row in with_holder),
              "whole_four_count_distribution": dict(sorted(Counter(len(row["whole_four_ids"]) for row in with_holder).items())),
              "rows": rows}
    (HERE / "first_holder.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k:v for k,v in result.items() if k != "rows"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4, choices=range(1, 13))
    main(parser.parse_args().workers)
