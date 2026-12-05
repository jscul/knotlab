"""Run exactly one predeclared free continuation against its fixed references."""
from contextlib import ExitStack
import gzip
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECORD = ROOT / "research" / HERE.parent.name
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
sys.path.insert(0, str(HERE))
import branches
import controls
import lifetime
import score

DESIGN = "873bcf74cea96d022086d8f93a98c5e36af6b811"
params = {}


def setup(values):
    params.update(values)


def cases():
    group = int(params["group"])
    if group not in branches.GROUPS:
        raise ValueError("Unregistered seed index")
    yield f"free-{group}", group


def compressed(path, value):
    data = json.dumps(value, separators=(",", ":"), allow_nan=False).encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(gzip.compress(data, mtime=0))


def run(case_id, group):
    start = perf_counter()
    code = params["code"]
    engine = branches.registered()
    files = [HERE / name for name in ("branches.py", "controls.py", "lifetime.py", "score.py", "job.py")]
    engine.check_seal(code, files)
    source = branches.origin()
    bundle = controls.fixed_origin()
    if source["stage"] != bundle["stage"] or source["donor"] != bundle["donor"]:
        raise ValueError("The physical and comparison histories disagree at enrollment")
    ledger = OUT / "physical" / f"group-{group}.json"
    ledger.parent.mkdir(parents=True, exist_ok=True)
    paid = controls.Controls(source)
    measures = score.Scorer(bundle, paid)
    with ExitStack() as resources:
        openings = lifetime.Lifetime(source, resources)

        def observe(age, knot, stage, *, offer):
            openings.update(age, knot, offer["held_pair"])
            return measures.observe(age, knot, stage, offer=offer)

        run_record = branches.run(group, observe, ledger, design=DESIGN, code=code, source=source)
        result = measures.receipts()
        result["lifetime"] = openings.receipt()
        result["payments"] = paid.receipts(include_certificates=True)
    result.update(group=group, seed=branches.SEED_START + group, seconds=round(perf_counter()-start, 3))
    assert run_record["terminal_absolute_birth"] == result["end"] == result["lifetime"]["through"]
    assert bool(run_record["decision"]) == bool(result["decision"])
    compressed(OUT / "readings" / f"group-{group}.json.gz", result)
    return {"group": group, "end": result["end"], "decision": result["decision"],
            "seconds": result["seconds"], "raw_draws": len(run_record["raw"])}
