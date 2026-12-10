"""Shared-runner job for the counting-once study: ladders at 12 to 30 names (three seeds) and the global sampler at 30.
Each case runs its script in its own process."""
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CFG = {}


def setup(params):
    CFG.update(params)


def cases():
    for n in (12, 15, 18, 21, 24, 27, 30):
        for seed in (1, 2, 3):
            yield f'ladder:{n}:{seed}', {'n': n, 'seed': seed}
    yield 'global:30', {'n': 30, 'seed': 1}


def run(case_id, payload):
    out = HERE / 'runs' / 'files' / (case_id.replace(':', '_') + '.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    if case_id.startswith('ladder'):
        subprocess.run([sys.executable, '-B', str(HERE / 'ladder.py'), str(payload['n']), '1000', '60', '50', '40',
                        str(payload['seed']), str(out)], check=True, cwd=ROOT, capture_output=True)
        d = json.loads(out.read_text())
        return {k: d[k] for k in ('n', 'seed', 'log2_family', 'peak_m', 'log2_stars', 'log2_one_name', 'seconds')}
    subprocess.run([sys.executable, '-B', str(HERE / 'global_run.py'), str(payload['n']), '400000', str(payload['seed']),
                    str(out)], check=True, cwd=ROOT, capture_output=True)
    return json.loads(out.read_text())
