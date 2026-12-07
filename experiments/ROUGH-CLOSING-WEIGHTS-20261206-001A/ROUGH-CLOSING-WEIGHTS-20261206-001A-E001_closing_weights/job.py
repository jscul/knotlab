"""One matched weighted growth per shared-runner case. Ordered prefixes are generated on request."""

from base64 import b64decode, b64encode
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
EXE = HERE / "weighted_accretion"
SIZES = (1953, 3906, 7813, 15625, 31250, 62500, 125000, 250000, 500000, 1000000)
TAPE_COUNT = 16
WEIGHTS = (100, 200, *range(360, 391, 2), 800)
ROOTS = 2


def seed_for(tape):
    source = f"ROUGH-CLOSING-WEIGHTS-20261206-001A|accretion|tape_{tape:02d}"
    return int.from_bytes(sha256(source.encode()).digest()[:8], "big")


def setup(params):
    global SIZES, ROOTS, EXE
    unknown = set(params) - {"sizes", "roots", "executable"}
    if unknown:
        raise ValueError(f"Unknown parameters: {sorted(unknown)}")
    sizes = tuple(map(int, params["sizes"].split(","))) if "sizes" in params else SIZES
    if not sizes or sizes[0] < 3 or list(sizes) != sorted(set(sizes)):
        raise ValueError("Name checkpoints must be strictly increasing and start at three or more")
    SIZES = sizes
    ROOTS = int(params.get("roots", ROOTS))
    EXE = Path(params.get("executable", EXE)).resolve(strict=True)


def cases():
    for tape in range(TAPE_COUNT):
        for weight in WEIGHTS:
            yield f"tape_{tape:02d}_weight_{weight:03d}", {
                "tape": tape,
                "weight_hundredths": weight,
                "seed": seed_for(tape),
                "sizes": SIZES,
                "roots": ROOTS,
            }


def invoke(weight_hundredths, seed, sizes, roots=ROOTS, prefix=False, exe=EXE):
    ratio = str(Fraction(weight_hundredths, 100))
    command = [
        str(exe), "--weight", ratio, "--seed", str(seed),
        "--names", ",".join(map(str, sizes)), "--roots", str(roots),
    ]
    if prefix:
        command.append("--prefix")
    return subprocess.run(command, capture_output=True, check=True).stdout


def validate(row, names):
    assert names == row["names"]
    assert row["names"] + row["knots"] == 1 + row["pairs"]
    assert row["pairs"] - row["twice_held_pairs"] == row["selvage_names"] == row["fresh_offers"]
    assert row["closed_names"] + row["selvage_names"] == names
    assert 0 <= row["old_offers"] <= row["fresh_offers"]
    assert sum(row["closed_incident"].values()) == row["closed_names"]
    assert sum(row["selvage_incident"].values()) == row["selvage_names"]
    assert row["selvage_depth_shells"][0] == row["selvage_names"]
    assert sum(row["selvage_depth_shells"]) == names
    assert row["seed_union_shells"][0] == 3
    assert sum(row["seed_union_shells"]) == names
    assert len(row["seed_union_shells"]) == 1 + row["seed_union_radius"]
    assert row["seed_union_radius"] <= row["parent_route_max"]
    assert all(sum(root["shells"]) == names and root["shells"][0] == 1 for root in row["roots"])


def run(_case_id, payload):
    raw = invoke(payload["weight_hundredths"], payload["seed"], payload["sizes"], payload["roots"], exe=EXE)
    lines = raw.splitlines()
    for line, size in zip(lines, payload["sizes"], strict=True):
        validate(json.loads(line), size)
    return {
        **payload,
        "accretion_cpp_sha256": sha256((HERE / "accretion.cpp").read_bytes()).hexdigest(),
        "metrics_jsonl_sha256": sha256(raw).hexdigest(),
        "metrics_jsonl_gzip_base64": b64encode(gzip.compress(raw, compresslevel=6, mtime=0)).decode("ascii"),
    }


def read_metrics(record):
    raw = gzip.decompress(b64decode(record["metrics_jsonl_gzip_base64"], validate=True))
    assert sha256(raw).hexdigest() == record["metrics_jsonl_sha256"]
    return [json.loads(line) for line in raw.splitlines()]
