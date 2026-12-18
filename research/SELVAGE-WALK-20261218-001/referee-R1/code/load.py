"""Referee R1 of SELVAGE-WALK-20261218-001: load the stored histories into one compact cache (my own reader)."""
import gzip, json, pickle, sys
from pathlib import Path
import numpy as np

REPO = Path('/home/jscul/p-vs-np-contact-first')
WR = REPO / 'research/WEAVE-ROOTS-20261218-001/raw'
SW = REPO / 'research/SELVAGE-WALK-20261218-001/raw/above'
OUT = Path(__file__).resolve().parent.parent / 'outputs' / 'cache.pkl'

SETS = [('heldout', 3747, WR / 'heldout', range(16, 64)), ('heldout', 3748, WR / 'heldout', range(16, 64)),
        ('heldout', 3749, WR / 'heldout', range(16, 64)), ('above', 3754, SW, range(16)),
        ('discovery', 3747, WR / 'discovery', range(16)), ('discovery', 3748, WR / 'discovery', range(16)),
        ('discovery', 3749, WR / 'discovery', range(16))]

cache = {}
for arm, w, d, tapes in SETS:
    hs = []
    for t in tapes:
        rows = {}
        with gzip.open(d / f'w{w}_t{t:02d}.jsonl.gz', 'rt') as fh:
            for line in fh:
                r = json.loads(line)
                rows[r['names']] = r
        last = rows[16000000]
        hs.append({
            'tape': t,
            'h': {n: rows[n]['seed_set']['eccentricity'] for n in rows},
            'L': {n: rows[n]['selvage'] for n in rows},
            'knots': {n: rows[n]['knots'] for n in rows},
            'traj': np.asarray(last['selvage_trajectory_every_4096'], dtype=np.int64),
            'bmin': np.asarray(last['selvage_block_minimum_4096'], dtype=np.int64),
            'shells': np.asarray(last['seed_shells'], dtype=np.int64),
            'sfs': last['selvage_from_seed'],
            'drift': {n: {k: np.asarray(v, dtype=float) for k, v in rows[n]['drift_bins'].items()} for n in rows},
        })
    cache[(arm, w)] = hs
    print(arm, w, len(hs), flush=True)
OUT.write_bytes(pickle.dumps(cache))
print('cache written', OUT)
