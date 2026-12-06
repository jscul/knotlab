"""Shared-runner entry point for the frozen ordinary and stopped-archive batches."""

import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
from subprocess import check_output
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter

import observe
from frame_audit import ARMS, ROOT, SEAL, SOURCES, digest, require
from physical import ordinary_tape


HERE = Path(__file__).resolve().parent
SCOPE = HERE.parent.name
FAMILY = HERE.relative_to(ROOT).as_posix()
ARTIFACT = ROOT / "artifacts" / SCOPE / HERE.name
CONTRACT = f"{FAMILY}/contract.json"
SETTINGS = f"{FAMILY}/settings.json"
PREREGISTRATION = f"research/{SCOPE}/preregistration.md"
PRODUCER_CODE = ("aggregate.py", "frame_audit.py", "intervals.py", "job.py", "observe.py", "physical.py")
KINDS = ("native", "archive")
CONFIG = None


def git_bytes(revision, name):
    return check_output(["git", "show", f"{revision}:{name}"], cwd=ROOT)


def ancestral(earlier, later):
    check_output(["git", "merge-base", "--is-ancestor", earlier, later], cwd=ROOT)


def release(revision):
    return check_output(["git", "rev-parse", revision], cwd=ROOT).decode().strip()


def bind_files(seal, files):
    rows = []
    for name in files:
        blob = git_bytes(seal, name)
        require((ROOT / name).read_bytes() == blob, f"Frozen input bytes changed for {name}")
        rows.append({"seal": seal, "path": name, "sha256": sha256(blob).hexdigest()})
    return rows


def upper_seed(namespace, arm, family):
    packed = json.dumps([namespace, "ordinary-upper", arm, family], separators=(",", ":")).encode()
    return (1 << 127) | (int.from_bytes(sha256(packed).digest()[:16], "big") >> 1)


def archived_family(arm, family):
    path = f"{SOURCES}/{arm}/root-{family}.json.gz"
    blob = git_bytes(SEAL, path)
    body = json.loads(gzip.decompress(blob))
    require(body["family"] == family and body["bias"] == arm and body["lower"]["status"] == "enrolled" and body["real_start"],
            "The fixed cohort includes a different underlying lower assignment")
    ref = {"seal": SEAL, "path": path, "sha256": sha256(blob).hexdigest(),
           "selected_lower_seed": body["lower"]["selected_seed"], "lower_sha256": digest(body["real_start"])}
    return body, ref


def load_evaluate(spec):
    path = ROOT / spec["entry"]
    directory = str(path.parent)
    module_spec = spec_from_file_location("changing_readings_frozen_b_observer", path)
    module = module_from_spec(module_spec)
    sys.modules[module_spec.name] = module
    sys.path.insert(0, directory)
    try:
        module_spec.loader.exec_module(module)
    finally:
        sys.path.remove(directory)
    return module.evaluate


def setup(params):
    """Only sealed parameters and source code can open an evidence-bearing batch."""
    global CONFIG
    mode = params["mode"]
    require(mode in KINDS, "An unregistered population was selected")
    design, code = release(params["design"]), release(params["code"])
    ancestral(design, code)
    design_files = bind_files(design, (CONTRACT, SETTINGS, PREREGISTRATION))
    code_files = bind_files(code, [f"{FAMILY}/{name}" for name in PRODUCER_CODE])
    settings = json.loads(git_bytes(design, SETTINGS))
    contract = json.loads(git_bytes(design, CONTRACT))
    require(contract["status"] == "Frozen" and contract["ticket"] == SCOPE
            and contract["input_sha256"].get(SETTINGS) == design_files[1]["sha256"]
            and contract["input_sha256"].get(PREREGISTRATION) == design_files[2]["sha256"],
            "The stopwatch and source configuration must be frozen in the C contract")
    require(settings["lower_archive"] == SEAL and settings["families_per_source_arm"] == 128
            and settings["raw_cap"] == 512 and 0 < settings["accepted_cap"] <= settings["raw_cap"],
            "The new population or physical event horizon is outside the fixed frame")
    spec = settings["observer"]
    observer_seal = release(spec["seal"])
    ancestral(observer_seal, code)
    inherited = bind_files(observer_seal, spec["files"])
    require(spec["entry"] in {r["path"] for r in inherited}, "The B executable isn't among the sealed observer inputs")
    seed_labels = {upper_seed(settings["seed_namespace"], arm, n) for arm in ARMS for n in range(128)}
    require(len(seed_labels) == 256, "The new upper seed schedule repeats")
    output = Path(params.get("output", ARTIFACT)).resolve()
    require(output == ARTIFACT or ARTIFACT in output.parents, "The job may publish records only inside its own family")
    CONFIG = {"settings": settings, "mode": mode, "evaluate": load_evaluate(spec), "output": output,
              "authority": {"design": design_files, "code": code_files, "observer": inherited}}


def cases():
    require(CONFIG is not None, "Missing sealed job parameters")
    mode = CONFIG["mode"]
    for arm in ARMS:
        for family in range(128):
            yield f"{mode}-{arm}-{family:03d}", {"mode": mode, "source_arm": arm, "source_family": family}


def write_once(path, value):
    raw = (json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n").encode()
    blob = gzip.compress(raw, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as scratch:
        scratch.write(blob)
        temporary = Path(scratch.name)
    try:
        os.link(temporary, path)
    finally:
        temporary.unlink()
    return sha256(blob).hexdigest()


def frozen_native_prefix(base, reference, settings, arm, family, destination):
    seed = upper_seed(settings["seed_namespace"], arm, family)
    if not destination.is_file():
        tape = ordinary_tape(base, seed, settings["accepted_cap"], settings["raw_cap"])
        write_once(destination, {"lower": reference, "stage": tape})
    blob = destination.read_bytes()
    record = json.loads(gzip.decompress(blob))
    tape = record["stage"]
    require(record["lower"] == reference and tape["seed"] == seed and tape["base_sha256"] == reference["lower_sha256"]
            and tape["accepted_cap"] == settings["accepted_cap"] and tape["raw_cap"] == settings["raw_cap"]
            and tape["raw_sha256"] == digest(tape["raw"]) and tape["accepted_sha256"] == digest(tape["accepted_events"]),
            "A retried classifier would run on another ordinary tape")
    return tape, {"path": destination.relative_to(ROOT).as_posix(), "sha256": sha256(blob).hexdigest()}


def run(case_id, payload):
    require(CONFIG is not None, "The runner has no sealed settings")
    mode, arm, family = payload["mode"], payload["source_arm"], payload["source_family"]
    require(mode == CONFIG["mode"] and arm in ARMS and type(family) is int and family in range(128)
            and case_id == f"{mode}-{arm}-{family:03d}", "Mismatched case and frozen population")
    body, reference = archived_family(arm, family)
    settings = CONFIG["settings"]
    destination = CONFIG["output"] / mode / f"{arm}-{family:03d}.json.gz"
    began = perf_counter()
    if not destination.is_file():
        if mode == "native":
            require(max(*body["assignment"]["lower_seeds"], body["assignment"]["upper_seed"]) < (1 << 127),
                    "The labelled upper pool is no longer disjoint from its source archive")
            tape, physical_ref = frozen_native_prefix(body["real_start"], reference, settings, arm, family,
                                                      CONFIG["output"] / "ordinary_tapes" / f"{arm}-{family:03d}.json.gz")
            proof = observe.native(body["real_start"], tape, CONFIG["evaluate"], settings["observer_limits"])
        else:
            physical_ref = reference
            proof = observe.archived(body, CONFIG["evaluate"], settings["observer_limits"], settings["accepted_cap"], settings["raw_cap"])
        write_once(destination, {"case": case_id, "authority": CONFIG["authority"], "lower": reference,
                                 "physical": physical_ref, "seconds": perf_counter() - began, **proof})
    blob = destination.read_bytes()
    receipt = json.loads(gzip.decompress(blob))
    require(receipt["case"] == case_id and receipt["lower"] == reference and receipt["authority"] == CONFIG["authority"]
            and receipt["accepted_cap"] == settings["accepted_cap"] and receipt["raw_cap"] == settings["raw_cap"],
            "The runner found mismatched previously issued evidence")
    return {"case": case_id, "path": destination.relative_to(ROOT).as_posix(), "file_sha256": sha256(blob).hexdigest(),
            "verified_mass": receipt["verified_mass"], "possible_mass": receipt["possible_mass"],
            "analytic_bound": receipt["analytic_bound"], "eligible_birth_counts": receipt["eligible_birth_counts"],
            "seconds": receipt["seconds"]}
