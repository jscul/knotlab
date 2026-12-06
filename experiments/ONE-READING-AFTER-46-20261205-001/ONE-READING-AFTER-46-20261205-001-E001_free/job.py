"""Run and record one ordered free history, stopping on the first primary witness."""
import gzip
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "streams"
RECORD = ROOT / "research" / HERE.parent.name
DESIGN = "68486375293b4293f972771e646273adf8a04e66"
PARAMS = {}


def load_module(name):
    spec = spec_from_file_location(f"one_reading_after_46_{name}", HERE / f"{name}.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def setup(params):
    PARAMS.update(params)


def cases():
    index = int(PARAMS["stream"])
    if index not in range(8):
        raise ValueError("The stream index is outside the registered order")
    yield f"stream-{index}", index


def read_stop(folder):
    return json.loads((folder / "stop.json").read_bytes())


def save(path, data):
    raw = json.dumps(data, separators=(",", ":"), allow_nan=False).encode()
    path.write_bytes(gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw)


def run(case_id, index):
    physical = load_module("physical")
    engine = physical.registered()
    code = PARAMS["code"]
    engine.check_seal(DESIGN, (RECORD / "preregistration.md", HERE / "contract.json", RECORD / "replaced_29/plan.md"))
    engine.check_seal(code, tuple(HERE / file for file in ("physical.py", "reading.py", "job.py", "run.py")))
    for earlier in range(index):
        past = read_stop(OUT / f"stream-{earlier}")
        if past["winner"] is not None or past["code_seal"] != code or past["end"] != 93:
            raise ValueError("An earlier registered stream has not reached its full negative stop")
    destination = OUT / f"stream-{index}"
    if destination.exists():
        recorded = read_stop(destination)
        if recorded["code_seal"] != code or recorded["seed"] != physical.SEED_START + index:
            raise ValueError("The existing stream is from a different code seal or seed")
        return recorded
    OUT.mkdir(parents=True, exist_ok=True)
    fixed = physical.fixed()
    reader = load_module("reading").start(fixed["base"], fixed["births"], fixed["events"])
    with TemporaryDirectory(prefix=f".pending-{index}-", dir=OUT) as work:
        folder = Path(work) / "complete"
        folder.mkdir()
        tape = physical.phase(index, reader.observe)
        end = tape["terminal_absolute_birth"]
        winner = tape["decision"]
        if (winner and winner["birth"] != end) or (not winner and end != 93):
            raise ValueError("The stream did not stop at the first primary or its registered cap")
        stop = {"stream": index, "seed": tape["seed"], "start": 46, "end": end, "new_births": end-46,
                "new_offers": len(tape["raw"]), "stop": "provisional_primary" if winner else "47_birth_cap",
                "winner": winner, "stage_sha256": tape["stage_sha256"], "code_seal": code, "design_seal": DESIGN}
        save(folder / "physical.json", tape)
        save(folder / "readings.json.gz", reader.receipts())
        save(folder / "stop.json", stop)
        folder.rename(destination)
    return stop
