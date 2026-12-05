"""One capped continuation per longrun worker."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

spec = spec_from_file_location("registered_further", Path(__file__).with_name("further.py"))
study = module_from_spec(spec)
spec.loader.exec_module(study)
params = {}


def setup(values):
    params.update(values)


def cases():
    index = int(params["group"])
    yield f"fresh-{index}", index


def run(case_id, index):
    return study.run(index, params["code"])
