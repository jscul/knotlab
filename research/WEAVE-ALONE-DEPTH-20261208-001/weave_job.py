"""Shared-runner jobs for the A454-alone study.

--param stage=parts: the reader's census on stored A454 samples (seeds 0, 1, 2 at W = 100 and seed 0 at W = 200), each to
width 1,150 (the width law A reached), writing parts/<case>.json.gz.
--param stage=probe: the ready-close probe at ten checkpoints on each of those, writing probes/<case>.json.gz.
"""
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
CASES = ((0, 100), (1, 100), (2, 100), (0, 200))
WIDTH = 1150
COUNT = 10
STAGE = 'parts'


def setup(params):
    global STAGE
    STAGE = params.get('stage', 'parts')


def cases():
    for seed, W in CASES:
        if STAGE == 'parts':
            yield f'R_s{seed}_W{W}', {'seed': seed, 'W': W}
        else:
            for i in range(COUNT):
                yield f'R_s{seed}_W{W}_cp{i + 1:02d}', {'seed': seed, 'W': W, 'index': i}


def run(case_id, payload):
    import weave
    if STAGE == 'parts':
        out = weave.census_case(payload['seed'], payload['W'], WIDTH)
        path = HERE / 'parts' / f'{case_id}.json.gz'
        summary = {'births_read': out['births_read'], 'credited': len(out['closings']),
                   'greatest_depth': max((e['depth'] for e in out['closings']), default=0), 'seconds': out['seconds']}
    else:
        parts = HERE / 'parts' / f"R_s{payload['seed']}_W{payload['W']}.json.gz"
        out = weave.probe_case(payload['seed'], payload['W'], parts, payload['index'], COUNT)
        path = HERE / 'probes' / f'{case_id}.json.gz'
        summary = {k: out[k] for k in ('births', 'names', 'offers', 'closes', 'closes_with_two_live_outputs',
                                       'ready_writes', 'chance_per_draw', 'seconds')}
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(out, default=list).encode(), mtime=0))
    return {'file': path.name, **summary}
