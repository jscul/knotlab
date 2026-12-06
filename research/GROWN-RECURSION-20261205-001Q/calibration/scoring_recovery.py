"""Rebuild the sealed Q group-0 uniform prefix without generating a raw offer."""

from hashlib import sha256
import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q = HERE.parent.name
JOB = ROOT / "experiments" / Q / f"{Q}-E001_weighting/job.py"
PREFIX = "02d216afda8e7b67bb3f2b8e4ddafbb5573c6d53"
DONORS = "6b95f14a5cb0f56db8aac657922b59f1aa87fc54"
spec = spec_from_file_location("q_serialization_recovery", JOB)
job = module_from_spec(spec)
spec.loader.exec_module(job)


def main():
    job.enforce_budget()
    started = perf_counter()
    engine = job.physical_module().registered()
    donor_file = job.donor_path(job.ARTIFACTS, 0)
    engine.check_seal(DONORS, (donor_file,))
    donor = engine.read(donor_file)
    _, source, receiving = job.readers()
    reader = source.Source(donor["base"])
    directory = job.stop_path(job.ARTIFACTS, 0, "uniform").parent
    recovery = job.rehydrate(engine, reader, directory, PREFIX)
    r, m = recovery["R"], recovery["M"]
    assert reader.R != r["decision"] and engine.digest(reader.R) == engine.digest(r["decision"])
    assert r["terminal_birth"] == 31 and m["terminal_birth"] == 19 and len(r["raw"]) == 56
    assert r["donor_sha256"] == engine.digest(donor)
    origin = reader.origin()
    receiver = receiving.Receiver(origin)
    staged = job.pricing.DualMenus("use", receiver, receiver.age + 47, engine.digest)
    assert receiver.age == 31 and list(staged.entries) == [32]
    report = {"scope": "sealed-prefix reader and first receiving menu only", "prefix_seal": PREFIX, "donors_seal": DONORS,
              "input_files": recovery["refs"], "M": m["decision"], "R": r["decision"],
              "literal_native_marker_json_digest": engine.digest(r["decision"]),
              "live_reader_marker_json_digest": engine.digest(reader.R),
              "historical_draws_in_rebuilt_prefix": len(r["raw"]), "new_raw_draws": 0,
              "selected_receiving_origin_sha256": recovery["reader_origin_sha256"],
              "untouched_next_proposal_rng_sha256": r["checkpoint"]["rng_state_sha256"],
              "untouched_next_gate_bank_sha256": r["checkpoint"]["gate_bank_sha256"],
              "first_receiving_pre_offer_menu_sha256": staged.entries[32]["menu_sha256"],
              "implementation_sha256": sha256(JOB.read_bytes()).hexdigest(),
              "seconds": perf_counter() - started}
    (HERE / "scoring_recovery.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("input_files", "M", "R")}, indent=2))


if __name__ == "__main__":
    main()
