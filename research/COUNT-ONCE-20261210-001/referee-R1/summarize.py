"""Summaries of the referee's ladder runs (own code) against the authors' records."""
import json, glob, os
from math import log2
from statistics import median
H = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(H)
out = {}
for n in (12, 15, 18, 24, 27, 30):
    mine = {}
    for f in sorted(glob.glob(f'{H}/runs/ladder_{n}_*.json')) + sorted(glob.glob(f'{H}/runs/bank_{n}_*.json')):
        d = json.load(open(f))
        mine[os.path.basename(f)] = {'log2_family': round(d['log2_family'], 2), 'peak_m': d['peak_m'],
                                     'peak_log2N': round(d['logN'][str(d['peak_m'])], 2), 'seconds': d['seconds']}
    theirs = []
    for s in (1, 2, 3):
        p = f'{A}/runs/files/ladder_{n}_{s}.json'
        if os.path.exists(p):
            d = json.load(open(p)); theirs.append(round(d['log2_family'], 2))
    out[n] = {'referee': mine, 'authors': theirs}
    print(n, json.dumps(out[n]))
for n in (12, 18):
    for f in sorted(glob.glob(f'{H}/runs/two_{n}_*.json')):
        d = json.load(open(f))
        print('two-name pool', n, os.path.basename(f), round(d['log2_family'], 2))
json.dump(out, open(f'{H}/ladder_summary.json', 'w'), indent=1)
