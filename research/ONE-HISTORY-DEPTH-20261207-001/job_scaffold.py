"""Shared-runner job: the scaffold cases of job.py run first, in a second unit beside the main census.

The main unit takes job.py's cases in order, so its growing-lower and cap cases come last; run alone they would push the
census past two hours. This job runs, in parallel, the growing lower on one tape of each law (law A seed 2, B47 seed 1)
and the four cap cases, with the same `run` as job.py. The main unit is stopped before it reaches them; its growing cases
on law A seed 6 and B139 are run only if time allows and are otherwise reported as not run.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from job import case, run, tapes  # noqa: E402,F401


def cases():
    for law, seed, ws in tapes():
        if (law, seed) in (('A', 2), ('B47', 1)):
            for W in ws:
                yield case(law, seed, W, 'growing')
    for W in (47, 100):
        yield case('A', 2, W, cap=36)
        yield case('A', 2, W, kmax_original=6)
