"""Exercise the actual dispatcher on known, pre-registration growth ledgers only."""
import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

p = Path(__file__).resolve().with_name("job.py")
spec = spec_from_file_location("_b371_calibration_driver", p)
job = module_from_spec(spec)
spec.loader.exec_module(job)


def run():
    out = {"growth": job.growth.pilot(), "payment": job.module("paid").calibrate()}
    archived = job.growth.B370_ARTIFACTS
    with TemporaryDirectory(dir=job.ROOT, prefix=".two-arm-calibration-") as directory:
        job.OUT = Path(directory)
        for arm, group in (("paid", 6), ("deep", 0)):
            donor = job.original.read(archived / f"donors/group-{group}.json")
            real = job.original.read(archived / f"later/group-{group}.json")
            base = tuple(map(tuple, donor["base"]))
            def replay(prior, cap, observer, path):
                record = job.original._stream(base, real["seed"], cap, observer, previous=prior)
                end = record["terminal_birth"]
                assert job.original.encode(record["births"]) == job.original.encode(real["births"][:end])
                assert job.original.encode(record["raw"]) == job.original.encode(real["raw"][:len(record["raw"])])
                job.original.write_record(path, record)
                return record
            job.growth.run_enrollment = lambda a, i, *, donor, observer, path: replay(None, 64, observer, path)
            job.growth.run_later = lambda a, i, *, donor, enrollment, observer, path: replay(
                enrollment, min(real["terminal_birth"], enrollment["terminal_birth"]+96), observer, path)
            started = perf_counter()
            enrollment = job.enroll(arm, group, donor)
            assert enrollment["selected"]
            later = job.later(arm, group, donor)
            out[arm + "_dispatch"] = {"archived_group": group, "formation_birth": enrollment["births"],
                "control": enrollment["selected"], "terminal_birth": later["terminal_birth"],
                "decision": later["decision"], "coverage": later["coverage"], "seconds": perf_counter()-started}
    return out


if __name__ == "__main__":
    print(json.dumps(run()))
