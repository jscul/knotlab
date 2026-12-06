"""One lower selection or one continuing, causally stopped upper history per case."""
import gzip
import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECORD = ROOT / "research" / HERE.parent.name
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name


def study_module(name):
    spec = spec_from_file_location(f"_unselected_layer_job_{name}", HERE / f"{name}.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


growth = study_module("growth")

DESIGN = "58ad3182d078d1cb22baa75b1fe819b2199fe8db"
PARAMS = {}


def setup(params):
    PARAMS.update(params)


def cases():
    mode = PARAMS["phase"]
    if mode == "lower":
        for i in growth.GROUPS:
            yield f"lower-{i}", i
    elif mode == "upper":
        i = int(PARAMS["group"])
        if i not in growth.GROUPS:
            raise ValueError("Unregistered group")
        yield f"upper-{i}", i
    else:
        raise ValueError("Unknown phase")


def path(kind, group, suffix="json"):
    return OUT / kind / f"group-{group}.{suffix}"


def read(file):
    with (gzip.open if file.suffix == ".gz" else open)(file,"rt") as source:
        return json.load(source)


def receipt(file, value):
    file.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(value, separators=(",",":"), allow_nan=False).encode()
    if file.suffix == ".gz":
        encoded = gzip.compress(encoded, mtime=0)
    with file.open("xb") as dest:
        dest.write(encoded)


def lower(group):
    dest = path("donors", group)
    dest.parent.mkdir(parents=True, exist_ok=True)
    selected = growth.select_donor(group, dest)
    return {k: selected[k] for k in ("group", "outcome", "seed", "seed_count", "base_sha256")}


def upper(group):
    source = study_module("source")
    transfer = study_module("transfer")

    engine = growth.registered()
    code = PARAMS["code"]
    engine.check_seal(code, tuple(HERE / name for name in ("source.py", "transfer.py")))
    engine.check_seal(PARAMS["donors"], tuple(path("donors",i) for i in growth.GROUPS))
    for i in range(group):
        previous = read(path("stops",i))
        if previous["stop"] == "provisional_transfer":
            raise ValueError("Sample already stopped at an earlier provisional winner")
    donor = read(path("donors", group))
    common = {"group":group, "lower_seed":donor["seed"], "stream_seed":growth.schedule(group)["growth"]["upper_seed"],
              "donor_seal":PARAMS["donors"], "code_seal":code}
    if donor["outcome"] == "exhausted":
        stop = {**common,"stop":"lower_exhausted","end":0,"draws":0,"marks":{},"winner":None}
        receipt(path("stops",group),stop)
        return stop
    base = growth.checked_base(group,donor)
    observer = source.Source(base,prepare_local=transfer.prepare_local)
    marks = {}
    ledger = None
    reason = None
    for label, mark, begin in (("formation","M",growth.enroll),("repeat","K",growth.repeat),
                               ("intermediate","N",growth.intermediate)):
        dest=path(label,group)
        dest.parent.mkdir(parents=True,exist_ok=True)
        args=(group,donor) if ledger is None else (group,donor,ledger)
        ledger=begin(*args,observer=observer.observe,path=dest)
        decision=ledger["decision"]
        if not decision:
            reason="no_"+mark
            break
        if decision["phase"] != mark or decision["birth"] != ledger["terminal_birth"]:
            raise ValueError("Growth continued beyond the causal mark")
        marks[mark]=decision
    receipt(path("sources",group,"json.gz"),observer.receipt())
    winner=None
    if "N" in marks:
        origin=observer.origin()
        assert len(origin["births"])==marks["N"]["birth"]==len(ledger["births"])
        final=transfer.observer(origin)
        dest=path("transfer",group)
        dest.parent.mkdir(parents=True,exist_ok=True)
        ledger=growth.later(group,donor,ledger,observer=final.observe,path=dest)
        measured=final.receipts()
        measured["payments"]=final.controls.receipts(include_certificates=True)
        receipt(path("targets",group,"json.gz"),measured)
        winner=ledger["decision"]
        reason="provisional_transfer" if winner else "no_transfer"
    stop={**common,"stop":reason,"end":ledger["terminal_birth"],"draws":len(ledger["raw"]),
          "stage_sha256":ledger["stage_sha256"],"marks":marks,"winner":winner}
    receipt(path("stops",group),stop)
    return stop


def run(case_id, group):
    engine=growth.registered()
    engine.check_seal(DESIGN,(RECORD/"preregistration.md",HERE/"contract.json"))
    engine.check_seal(PARAMS["code"],(HERE/"job.py",HERE/"growth.py"))
    start=perf_counter()
    summary=lower(group) if PARAMS["phase"]=="lower" else upper(group)
    return {**summary,"seconds":round(perf_counter()-start,4)}
