"""Dispatch one whole preregistered tape to a service within the runner's memory ceiling."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matched_job


def setup(params):
    matched_job.TAPES = (int(params['tape']),)
    assert matched_job.TAPES[0] in (0,1)
    matched_job.setup(params)


def cases():
    yield from matched_job.cases()


run = matched_job.run
