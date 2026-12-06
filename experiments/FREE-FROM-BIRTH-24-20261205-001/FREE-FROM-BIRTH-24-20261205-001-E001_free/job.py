"""Run one unsteered continuation and publish only its complete stopped record."""

from importlib.util import module_from_spec, spec_from_file_location
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "streams"
RECORD = ROOT / "research" / HERE.parent.name
DESIGN = "1a5d1821c3e9d65c6a3d7edd0b87a4aa9c227be7"
PARAMS = {}


def study_module(name):
    spec = spec_from_file_location(f"_free_from_24_job_{name}", HERE / f"{name}.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dump(path, value):
    data = json.dumps(value, separators=(",", ":"), allow_nan=False).encode()
    path.write_bytes(gzip.compress(data, mtime=0) if path.suffix == ".gz" else data)


def setup(params):
    PARAMS.update(params)


def cases():
    index = int(PARAMS["stream"])
    if index not in range(8):
        raise ValueError("Unregistered continuation")
    yield f"stream-{index}", index


def stopped(directory):
    return json.loads((directory / "stop.json").read_bytes())


def run(case_id, index):
    physical = study_module("physical")
    engine = physical.registered()
    seal = PARAMS["code"]
    engine.check_seal(DESIGN, (RECORD / "preregistration.md", HERE / "contract.json"))
    engine.check_seal(seal, tuple(HERE / name for name in ("physical.py", "reading.py", "job.py", "run.py")))
    for earlier in range(index):
        previous = stopped(OUT / f"stream-{earlier}")
        if previous["winner"] or previous["code_seal"] != seal:
            raise ValueError("The ordered cohort has already stopped or changed its frozen code")
    dest = OUT / f"stream-{index}"
    if dest.exists():
        previous = stopped(dest)
        if previous["code_seal"] != seal or previous["seed"] != physical.SEED_START + index:
            raise ValueError("Existing continuation belongs to a different run")
        return previous

    reading = study_module("reading")
    fixed = physical.fixed()
    reader = reading.start(fixed["base"], fixed["births"], fixed["events"])
    if json.dumps(reader.M, sort_keys=True) != json.dumps(fixed["mark"], sort_keys=True):
        raise ValueError("Wrong fixed source mark")
    marks = {"M": reader.M}
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=f".pending-{index}-", dir=OUT) as scratch:
        directory = Path(scratch) / "complete"
        directory.mkdir()
        ledger = None
        winner = None
        for kind in ("K", "N"):
            ledger = physical.phase(kind, index, reader.observe, parent=ledger)
            dump(directory / f"{kind}.json", ledger)
            mark = ledger["decision"]
            if not mark:
                reason = "no_" + kind
                break
            if mark["phase"] != kind or mark["birth"] != ledger["terminal_absolute_birth"]:
                raise ValueError("A marked phase advanced beyond its deciding birth")
            marks[kind] = mark
        dump(directory / "source.json.gz", reader.receipt())
        if "N" in marks:
            origin = reader.origin()
            if len(origin["births"]) != ledger["terminal_absolute_birth"]:
                raise ValueError("Transfer is disconnected from the same physical prefix")
            scorer = reading.continuation(origin)
            ledger = physical.phase("use", index, scorer.observe, parent=ledger)
            dump(directory / "use.json", ledger)
            result = scorer.receipts()
            result["payments"] = scorer.controls.receipts(include_certificates=True)
            dump(directory / "transfer.json.gz", result)
            winner = ledger["decision"]
            reason = "provisional_transfer" if winner else "no_transfer"
            if winner and winner["birth"] != ledger["terminal_absolute_birth"]:
                raise ValueError("Physical generator continued after a provisional transfer")
        stop = {"stream": index, "seed": ledger["seed"], "start": physical.BIRTH_OFFSET,
                "end": ledger["terminal_absolute_birth"], "new_births": ledger["terminal_local_birth"],
                "new_offers": len(ledger["raw"]), "marks": marks, "winner": winner, "stop": reason,
                "stage_sha256": ledger["stage_sha256"], "code_seal": seal, "design_seal": DESIGN}
        dump(directory / "stop.json", stop)
        directory.rename(dest)
    return stop
