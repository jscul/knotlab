"""Generate independently seeded free histories on the frozen 32-knot layer."""

import base64
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter
import zlib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "growth"
HISTORY_DIR = OUT / "histories"
PREVIOUS = ROOT / "experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births"
ARCHIVE = ROOT / "research/PAIR-GROW-20261203-001/out"
SOURCE = ARCHIVE / "h2_P6_r0_pair_s_k0_R20_1.json"
OLD_SOURCE = ARCHIVE / "h2_P6_r0_pair_s_k0_R20_11.json"
ISO = ARCHIVE / "iso_h2.json"
SOURCE_SHA = "ff6b0c5dd9c9243212b36334f589c06f2472e60db3eafce1d3ce85cd09bbd299"
LAYER_SHA = "aca5be93ba4df62845baf6b89607a23fc5061a5020dd486095bc8736128af93b"
ISO_SHA = "726f7a4ab1b3efedd2cf2b375f07c8ee2d25eca1bda2600bff21bf995541d6f4"
SEED = 202612040400000
COUNT = 2000
HORIZON = 600
BATCH = 24
sys.path.insert(0, str(PREVIOUS))
from determination import determine, verify_certificates
from growth import generate


def compact(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def digest(value):
    return sha256(compact(value)).hexdigest()


def file_digest(path):
    return sha256(path.read_bytes()).hexdigest()


def immutable(path, obj):
    data = compact(obj) + b"\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"different result exists at {path}")
        return
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def packed(value):
    data = compact(value)
    return base64.b64encode(zlib.compress(data, 6)).decode("ascii"), sha256(data).hexdigest()


def unpack(blob, checksum):
    data = zlib.decompress(base64.b64decode(blob, validate=True))
    if sha256(data).hexdigest() != checksum:
        raise ValueError("compressed evidence digest differs")
    return json.loads(data)


@cache
def start():
    if file_digest(SOURCE) != SOURCE_SHA or file_digest(ISO) != ISO_SHA:
        raise ValueError("source archive changed")
    archive = json.loads(SOURCE.read_bytes())
    previous_archive = json.loads(OLD_SOURCE.read_bytes())
    row = archive["rows"][0]
    base = tuple(tuple(t) for t in row["thinned list"])
    old_key, new_key = ("out/" + p.name + "#0" for p in (OLD_SOURCE, SOURCE))
    classes = json.loads(ISO.read_bytes())["classes"]
    new_class = classes.index([new_key])
    old_class = classes.index([old_key])
    if (archive["argv"][:7] != previous_archive["argv"][:7] or archive["argv"][-1] != "1"
            or previous_archive["argv"][-1] != "11" or row["run"] != 0 or not row["finished"]
            or not row["thinned"]["gate"] or not row["thinned"]["strict"] or row["thinned"]["knots needed at the top"] != 32
            or (new_class, old_class) != (105, 108) or digest(base) != LAYER_SHA or len(set(base)) != len(base) or len(base) != 32
            or {v for knot in base for v in knot} != set(range(27))):
        raise ValueError("the archived strict start or its comparator has changed")
    return {"base": base, "indexing": "32 starting knots use their archived zero-based order; later births are one-based.",
            "source": str(SOURCE.relative_to(ROOT)), "source_sha256": SOURCE_SHA, "row": 0, "run": 0,
            "source_args": archive["argv"], "old_source_args": previous_archive["argv"],
            "grown_knots": row["grown"]["knots"], "thinned": row["thinned"],
            "base_sha256": LAYER_SHA, "sorted_base_sha256": digest(sorted(base)),
            "isomorphism_source": str(ISO.relative_to(ROOT)), "isomorphism_source_sha256": ISO_SHA,
            "new_singleton_class_zero_based": new_class, "prior_singleton_class_zero_based": old_class,
            "original_names": list(range(27))}


def cases():
    for index in range(COUNT):
        yield f"h{index:04d}", {"index": index, "seed": SEED + index}


def usable(record):
    return sorted((j, entry["output"]) for entry in record["determined"] for j in entry["later_uses"])


def run(case_id, payload):
    index = payload["index"]
    seed = payload["seed"]
    if case_id != f"h{index:04d}" or not 0 <= index < COUNT or seed != SEED + index:
        raise ValueError("history outside frozen dispatch")
    base = start()["base"]
    start_time = perf_counter()
    births, stats = generate(base, "pair", 1, 0.9, seed, HORIZON)
    born = perf_counter()
    if len(births) != HORIZON or stats["accepted_batches"] != HORIZON or stats["failed_intermediate_prefixes"]:
        raise ValueError("a history was not complete under the individual-prefix gate")
    record = determine(base, births)
    verify_certificates(base, births, record)
    birth_blob, births_sha = packed(births)
    twins, twins_sha = packed(record.pop("twin_states_hex"))
    later = usable(record)
    elapsed = {"growth": born - start_time, "determination_and_compression": perf_counter() - born}
    # Timings belong to the runner. A rerun has identical scientific evidence.
    stats.pop("seconds")
    data = {"case": case_id, "index": index, "seed": seed, "base_sha256": LAYER_SHA,
            "weighting": "pair", "old_probability": 0.9, "cadence": 1, "accepted_births": HORIZON,
            "growth": stats, "births_zlib": birth_blob, "births_sha256": births_sha,
            "determination": record, "twins_zlib": twins, "twins_sha256": twins_sha,
            "uses_to_test": later}
    immutable(HISTORY_DIR / (case_id + ".json"), data)
    return {"case": case_id, "index": index, "seed": seed, "births_sha256": births_sha,
            "fresh_names_examined": record["examined"], "determined_names": len(record["determined"]),
            "later_uses": later, "seconds_by_phase": elapsed}


if __name__ == "__main__":
    if sys.argv[1:] != ["start"]:
        raise SystemExit("Use 'start' for the provenance and scripts/longrun.py for histories.")
    immutable(OUT / "start.json", start())
    print(json.dumps({k: v for k, v in start().items() if k != "base"}, indent=2))
