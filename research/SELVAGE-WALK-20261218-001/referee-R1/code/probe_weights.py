"""Referee R1 probe (exploratory, not part of the study): grow short tapes at weights well away from 3.747-3.754 with the
archived WEAVE-ROOTS driver (built from the frozen source; binary hash equals frozen.json's) and fit the short-selvage
coefficient a of a/L and the constant b on the stored drift bins.  Seeds: first 8 bytes (big-endian) of
SHA-256('SELVAGE-WALK-20261218-001|referee-R1|w<W>|tape_<XX>').  usage: probe_weights.py <weights,comma> <tapes> <last size>"""
import gzip, hashlib, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent.parent
BIN = str(HERE / 'outputs/weave_roots')
OUT = HERE / 'outputs/probe'
OUT.mkdir(exist_ok=True)
weights = [int(w) for w in sys.argv[1].split(',')]
tapes = int(sys.argv[2])
last = int(sys.argv[3])
sizes = ','.join(str(s) for s in (250000, 1000000, 4000000, 16000000) if s <= last)


def seed(w, t):
    return int.from_bytes(hashlib.sha256(f'SELVAGE-WALK-20261218-001|referee-R1|w{w}|tape_{t:02d}'.encode()).digest()[:8], 'big')


def case(wt):
    w, t = wt
    f = OUT / f'w{w}_t{t:02d}.jsonl.gz'
    if not f.exists():
        raw = subprocess.run([BIN, str(w), str(seed(w, t)), sizes], capture_output=True, check=True, timeout=1500).stdout
        f.write_bytes(gzip.compress(raw, mtime=0))
    rows = [json.loads(l) for l in gzip.decompress(f.read_bytes()).splitlines()]
    return w, t, rows[-1]['drift_bins'], rows[-1]['selvage'], rows[-1]['seed_set']['eccentricity']


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(case, [(w, t) for w in weights for t in range(tapes)]))

rng = np.random.default_rng(3)
summary = {}
for w in weights:
    hs = [r for r in res if r[0] == w]
    Wt = np.array([np.pad(np.asarray(r[2]['writes'], float), (0, 33 - len(r[2]['writes']))) for r in hs])
    Mu = np.array([np.pad(np.asarray(r[2]['mu_sum'], float), (0, 33 - len(r[2]['mu_sum']))) for r in hs])
    def pooled(ii):
        a, b = Wt[ii].sum(0), Mu[ii].sum(0)
        with np.errstate(invalid='ignore', divide='ignore'):
            return a, np.where(a > 0, b / a, np.nan)
    wsum, mu = pooled(np.arange(len(hs)))
    boots = np.array([pooled(rng.integers(0, len(hs), len(hs)))[1] for _ in range(1000)])
    sd = np.nanstd(boots, axis=0)
    k = np.arange(33); x = np.log(2) / 2.0 ** k
    good = np.array([j for j in range(4, 33) if wsum[j] >= 1e4 and (Wt[:, j] > 0).sum() >= 8 and sd[j] > 0])
    def fit(y, idx):
        X = np.column_stack([x[idx], np.ones(len(idx))]); s = 1 / sd[idx]
        return np.linalg.lstsq(X * s[:, None], y[idx] * s, rcond=None)[0]
    beta = fit(mu, good)
    bb = np.array([fit(rep, good) for rep in boots if not np.isnan(rep[good]).any()])
    summary[w] = {'tapes': len(hs), 'bins': [int(j) for j in good], 'a': float(beta[0]),
                  'a95': [float(v) for v in np.percentile(bb[:, 0], [2.5, 97.5])], 'b_e4': float(beta[1] * 1e4),
                  'b95_e4': [float(v * 1e4) for v in np.percentile(bb[:, 1], [2.5, 97.5])],
                  'Lmu_by_bin': {int(j): round(float(mu[j] / x[j]), 4) for j in range(2, 16) if wsum[j] > 0},
                  'writes_by_bin': {int(j): int(wsum[j]) for j in range(2, 16) if wsum[j] > 0},
                  'median_final_L': float(np.median([r[3] for r in hs])), 'median_height': float(np.median([r[4] for r in hs]))}
    print(w, json.dumps(summary[w]), flush=True)
(HERE / f'outputs/probe_{sys.argv[1].replace(",", "_")}.json').write_text(json.dumps(summary, indent=1) + '\n')
