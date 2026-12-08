"""Shared-runner job: the ready-write probe at ten checkpoints on each registered tape, one case per checkpoint.

Each case rebuilds the stage up to the previous checkpoint, tests every actual old write on three upper-born names in
its stretch, then probes every legal write joining two live depth-one outputs at the checkpoint (probe.py). Parts come
from the reader's census of the whole tape (parts/). Writes probes/<case>.json.gz.
"""
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ALL = {'main': (('A', 2, 100), ('A', 6, 100), ('A', 8, 100)), 'swaps': (('A', 2, 200), ('B47', 1, 100))}
COUNT = 10
TAPES = ALL['main']


def setup(params):
    """--param tapes=main (law A seeds 2, 6, 8 at W = 100) or tapes=swaps (seed 2 at W = 200, B47 seed 1 at W = 100)."""
    global TAPES
    TAPES = ALL[params.get('tapes', 'main')]


def cases():
    for law, seed, W in TAPES:
        for i in range(COUNT):
            yield f'{law}_s{seed}_W{W}_cp{i + 1:02d}', {'law': law, 'seed': seed, 'W': W, 'index': i}


def run(case_id, payload):
    from probe import run_case
    parts = HERE / 'parts' / f"{payload['law']}_s{payload['seed']}_W{payload['W']}.json.gz"
    out = run_case(payload['law'], payload['seed'], payload['W'], parts, payload['index'], COUNT)
    path = HERE / 'probes' / f'{case_id}.json.gz'
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(out, default=list).encode(), mtime=0))
    cp = out['checkpoint_result']
    return {'file': path.name, 'births': cp['births'], 'names': cp['names'], 'live_parts': cp['tally'].get('live_parts'),
            'compatible_pairs': cp['tally'].get('compatible_pairs', 0), 'offers': cp['legal_offers_tested'],
            'ready': len(cp['ready']), 'actual_ready': sum(len(a['ready']) for a in out['actual_writes']),
            'hazard': cp['hazard_per_raw_draw'], 'seconds': out['seconds']}
