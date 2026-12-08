"""Shared-runner job: the closing reader read to the tape's end, to list the depth-one parts a later write could join.

Uses the one-history census unchanged (research/ONE-HISTORY-DEPTH-20261207-001/census.py, frozen reader 2d8e3bb8) on
law-A histories at prefixes W = 100 (seeds 2, 6, 8) and W = 200 (seed 2, the second choice of prefix), and the law-B
tape B47 seed 1 at W = 100 (the second choice of start), frozen lower,
every birth after the prefix. Writes parts/<case>.json.gz.
"""
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'ONE-HISTORY-DEPTH-20261207-001'
CASES = (('A', 2, 100), ('A', 6, 100), ('A', 8, 100), ('A', 2, 200), ('B47', 1, 100))


def cases():
    for law, seed, W in CASES:
        yield f'{law}_s{seed}_W{W}', {'law': law, 'seed': seed, 'W': W}


def run(case_id, payload):
    sys.path.insert(0, str(OLD))
    from census import census
    out = census(payload['law'], payload['seed'], payload['W'], 'frozen')
    path = HERE / 'parts' / f'{case_id}.json.gz'
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    return {'file': path.name, 'births_read': out['births_read'], 'credited': len(out['closings']),
            'greatest_depth': max((e['depth'] for e in out['closings']), default=0), 'seconds': out['seconds']}
