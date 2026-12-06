"""Load two independently grown, actual marked and paid histories."""

from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAMPAIGN = "GROWN-RECURSION-20261205-001"
M_REV = "9275c95c5332b90255f395e26fe80e6f66269961"
T_REV = "2f408aaa45ff4d3339aab9d3ac81edd0c0194f96"
T_ORIGIN_REV = "e87207de6a03f44e0b1b66416309f61d26861a13"
LABELS = ("layer_4_birth_80", "layer_5_birth_58")
REACHED = {LABELS[0]: 84, LABELS[1]: 59}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def bound(revision, relative):
    file = ROOT / relative
    raw = check_output(["git", "show", f"{revision}:{relative.as_posix()}"], cwd=ROOT)
    require(raw == file.read_bytes(), f"Historical bytes differ from their seal: {relative}")
    return raw, {"revision": revision, "path": relative.as_posix(), "sha256": sha256(raw).hexdigest()}


@cache
def load(revision, relative):
    _, reference = bound(revision, relative)
    spec = spec_from_file_location(f"changed_kind_{relative.parent.name}_{relative.stem}", ROOT / relative)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result, reference


def experiment(letter, family, name):
    ticket = CAMPAIGN + letter
    return Path("experiments", ticket, f"{ticket}-E001_{family}", name)


def archive(letter, family, name, revision):
    ticket = CAMPAIGN + letter
    relative = Path("artifacts", ticket, f"{ticket}-E001_{family}", name)
    raw, reference = bound(revision, relative)
    return json.loads(gzip.decompress(raw)), reference


@cache
def inputs(label):
    if label == LABELS[0]:
        module, code = load(M_REV, experiment("M", "continue", "reading.py"))
        receipt = Path("research", CAMPAIGN + "L", "next_source/source.json.gz")
        _, historical = bound(M_REV, receipt)
        tape, physical = archive("M", "continue", "rung-0/physical.json.gz", M_REV)
        origin = module.fixed()
        return module.enroll, origin, tape, (code, historical, physical), module.sat.verify_maps
    if label == LABELS[1]:
        module, code = load(T_REV, experiment("T", "continue", "observer.py"))
        source, historical = load(T_ORIGIN_REV, Path("research", CAMPAIGN + "T", "calibration/science_source.py"))
        tape, physical = archive("T", "continue", "physical.json.gz", T_REV)
        return module.Observer, source.origin(), tape, (code, historical, physical), module.prior.sat.verify_maps
    raise ValueError(f"Unknown historical source: {label}")


def load_reader(label, *, reached=False):
    make, source, tape, refs, verify = inputs(label)
    reader = make(source)
    require(reader.age == (80 if label == LABELS[0] else 58), "The immutable marked age changed")
    events = []
    if reached:
        # Replay all actual accepted events up to and including the earliest post-mark fresh name.
        reached_age = REACHED[label]
        relevant = {row["birth"]: row for row in tape["absolute_accepted_events"]}
        for age in range(reader.age + 1, reached_age + 1):
            event = relevant[age]
            knot = tuple(event["knot"])
            fresh = event["third"] == 1 + max(map(max, reader.stage))
            require(event["verdict"] == "accepted" and fresh == (age == reached_age)
                    and knot == tuple(sorted((*event["held_pair"], event["third"]))),
                    "The frozen first fresh age does not match its accepted event ledger")
            require(reader.observe(age, knot, reader.stage + (knot,), offer=event) is None,
                    "The archived fresh continuation missed a comparison")
            events.append(event)
        require(reader.born == {events[-1]["third"]: reached_age}, "The reached prefix has a different fresh name")
    history = {"id": label, "data": refs, "source_birth": source["birth"],
               "source_offer": source["events"][-1], "source_stage_sha256": source["stage_sha256"],
               "historical_payer_exception": source.get("ancestry_payment_exception"),
               "base_sha256": sha256(json.dumps(reader.base, separators=(",", ":")).encode()).hexdigest(),
               "recorded_after_mark": events}
    return reader, history, verify
