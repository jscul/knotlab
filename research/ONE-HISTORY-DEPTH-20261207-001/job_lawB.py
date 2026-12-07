"""Shared-runner job: every law-B case of job.py and job_scaffold.py, rerun after a loader fix.

The first runs of these cases failed at import: the stored lower's loader imports a module that itself imports a module
named `job`, which resolved to this study's job.py inside the runner. `histories/prefix.py` now reads law B from the
replays in histories/ (asserted identical to the stored tapes), so no such import happens. Same `case` and `run`.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from job import case, run, tapes  # noqa: E402,F401


def cases():
    for law, seed, ws in tapes():
        if law.startswith('B'):
            for W in ws:
                yield case(law, seed, W)
    for law, seed, ws in tapes():
        if (law, seed) in (('B47', 1), ('B139', 1)):
            for W in ws:
                yield case(law, seed, W, 'growing')
