"""Bound one sequentially stopped search to one research worker."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

spec = spec_from_file_location("one_stage_two_generations", Path(__file__).with_name("scan.py"))
study = module_from_spec(spec)
spec.loader.exec_module(study)
params = {}


def setup(values):
    params.update(values)


def cases():
    yield "locked-order", None


def run(case_id, unused):
    return study.run(params["code"])
