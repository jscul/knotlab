"""Shared-runner job for the registered held-pair law. One case is one history."""
import base64
import hashlib
import json
import sys
import time
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARTIFACTS = ROOT / "artifacts" / HERE.parent.name / HERE.name
sys.path.insert(0, str(HERE))

from determination import determine, verify_certificates
from growth import generate
from starts import starts

# Inputs are fixed across workers and do not expose readouts to the proposal RNG.
BASES = None


def setup(params):
    global BASES
    BASES = starts()


def cases():
    # Alternating order within replicas balances starts, cadences and weights
    # from the beginning. Each cell gets 250 different deterministic seeds.
    cells = [(start, cadence, b) for b in (0.6, 0.9)
             for cadence in (1, 2) for start in ("grown", "plain")]
    for rep in range(250):
        for offset in range(8):
            cell = (offset + rep) % 8
            start, cadence, b = cells[cell]
            index = 8 * rep + cell
            if (ARTIFACTS / "verified_witness.json").exists():
                return
            yield f"h{index:04d}", dict(start=start, cadence=cadence, old_probability=b,
                                        weighting="pair", seed=202612030000 + index,
                                        horizon=600, replicate=rep)


def pack(value):
    raw = json.dumps(value, separators=(",", ":")).encode("ascii")
    return base64.b64encode(zlib.compress(raw, 6)).decode("ascii"), hashlib.sha256(raw).hexdigest()


def unpack(data, digest):
    raw = zlib.decompress(base64.b64decode(data, validate=True))
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("packed evidence digest mismatch")
    return json.loads(raw)


def run(case_id, payload):
    from reading import analyze_history

    base = (BASES or starts())[payload["start"]]
    begin = time.monotonic()
    births, stats = generate(base, payload["weighting"], payload["cadence"],
                             payload["old_probability"], payload["seed"], payload["horizon"],
                             witness_count=32)
    generated = time.monotonic()
    states = stats.pop("terminal_states")
    read = analyze_history(base, births, base_size=27, terminal_states=states)
    scanned = time.monotonic()
    arbitrary = determine(base, births)
    verify_certificates(base, births, arbitrary)
    blob, birth_hash = pack(births)
    certificates, twin_hash = pack(arbitrary.pop("twin_states_hex"))
    row = dict(case=case_id, **payload, n_births=len(births), growth=stats, reading=read,
               determination=arbitrary, births_zlib=blob, births_sha256=birth_hash,
               twins_zlib=certificates, twins_sha256=twin_hash,
               seconds=dict(growth=round(generated-begin, 6),
                            read=round(scanned-generated, 6),
                            determination_and_encoding=round(time.monotonic()-scanned, 6)))
    if read["positive"] or any(x["uses_with_lower_dependent_determination"] for x in arbitrary["determined"]):
        path = ARTIFACTS / "candidates"
        path.mkdir(parents=True, exist_ok=True)
        temp = path / (case_id + ".tmp")
        temp.write_text(json.dumps(row, separators=(",", ":")) + "\n")
        temp.replace(path / (case_id + ".json"))
    return row
