"""Run one cohort of WEAVE-ROOTS-20261218-001: every (weight, tape) case, three workers.

usage: run.py <binary> discovery|heldout
Writes research/WEAVE-ROOTS-20261218-001/raw/<cohort>/w<weight>_t<tape>.jsonl.gz and a manifest.
Each case's rows pass the archived validator of the registered fields plus checks of the added ones.
"""
import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
REPO = STUDY.parents[1]
sys.path.insert(0, str(REPO / 'experiments/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/'
                       'FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A-E001_fine_weights'))
from job import validate  # the archived validator of the registered fields, unchanged

TICKET = 'WEAVE-ROOTS-20261218-001'
WEIGHTS = (3747, 3748, 3749)
SIZES = (250000, 1000000, 4000000, 16000000)
COHORTS = {'discovery': tuple(range(0, 16)), 'heldout': tuple(range(16, 64))}
EDGES = (3, 64, 512, 4096, 32768, 262144, 2097152, 16777216)
WORKERS = 3
TIMEOUT = 600


def seed_for(tape):
    return int.from_bytes(hashlib.sha256(f'{TICKET}|accretion|tape_{tape:02d}'.encode()).digest()[:8], 'big')


def check_ball(ball, n, s):
    counts = [ball['counts'][k] for k in sorted(ball['counts'], key=int)]
    assert counts == sorted(counts) and counts[0] == s and counts[-1] <= n
    assert ball['exhausted'] == (counts[-1] == n)
    assert ball['reached'] == max(map(int, ball['counts']))
    for key in ('min_birth', 'max_birth', 'min_selvage_at_birth', 'median_selvage_at_birth', 'min_from_seed',
                'max_from_seed', 'own_shell', 'mean_seed_shell'):
        assert len(ball[key]) == len(ball['min_birth'])


def check_added(row, n, previous_epochs):
    for root in row['seed_single']:
        check_ball(root['ball'], n, 1)
    check_ball(row['seed_set_ball'], n, 3)
    assert [g['name'] for g in row['grown_balls']][:2] == row['grown_names']
    for k, epoch in enumerate(row['epochs']):
        lo, hi = EDGES[k], EDGES[k + 1]
        assert (epoch['lo'], epoch['hi']) == (lo, hi)
        assert len(epoch['roots']) == min(8, max(0, min(hi, n) - lo))
        for root in epoch['roots']:
            assert lo <= root['name'] < min(hi, n)
            check_ball(root['ball'], n, 1)
        # a completed epoch keeps the same eight roots at every later size
        if previous_epochs is not None and hi <= previous_epochs[0]:
            assert [r['name'] for r in epoch['roots']] == previous_epochs[1][k]
    for label, test in (('late_narrow', lambda r: r['selvage_at_birth'] < 128), ('late_wide', lambda r: r['selvage_at_birth'] >= 2048)):
        assert len(row[label]) <= 8
        for root in row[label]:
            assert 1048576 <= root['name'] < n and test(root)
            check_ball(root['ball'], n, 1)
    assert sum(row['drift_bins']['writes']) == row['knots'] - 1
    lv = row['selvage_from_seed']
    assert lv == sorted(lv) and lv[-1] <= row['seed_set']['eccentricity']


def run_case(binary, weight, tape):
    seed = seed_for(tape)
    out = STUDY / 'raw' / ('discovery' if tape < 16 else 'heldout') / f'w{weight}_t{tape:02d}.jsonl.gz'
    if out.exists():
        return {'weight': weight, 'tape': tape, 'status': 'present'}
    with tempfile.NamedTemporaryFile('r', suffix='.time') as timing:
        start = time.time()
        proc = subprocess.run(['/usr/bin/time', '-f', '%e %M', '-o', timing.name, binary, str(weight), str(seed),
                               ','.join(map(str, SIZES))], capture_output=True, timeout=TIMEOUT)
        wall = time.time() - start
        rss_kib = int(open(timing.name).read().split()[-1]) if proc.returncode == 0 else None
    if proc.returncode != 0:
        return {'weight': weight, 'tape': tape, 'status': 'error', 'stderr': proc.stderr.decode()[-500:]}
    raw = proc.stdout
    previous = None
    previous_epochs = None
    for n, line in zip(SIZES, raw.splitlines(), strict=True):
        row = json.loads(line)
        validate(row, n, previous)
        check_added(row, n, previous_epochs)
        previous = row
        previous_epochs = (n, [[r['name'] for r in e['roots']] for e in row['epochs']])
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))
    tmp.rename(out)
    return {'weight': weight, 'tape': tape, 'seed': seed, 'status': 'ok', 'wall_seconds': round(wall, 2),
            'peak_rss_kib': rss_kib, 'raw_sha256': hashlib.sha256(raw).hexdigest(), 'raw_bytes': len(raw)}


def main():
    binary, cohort = sys.argv[1], sys.argv[2]
    cases = [(w, t) for t in COHORTS[cohort] for w in WEIGHTS]
    started = datetime.now(timezone.utc).isoformat()
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(lambda c: run_case(binary, *c), cases))
    manifest = STUDY / 'raw' / f'{cohort}_manifest.json'
    old = json.loads(manifest.read_text()) if manifest.exists() else {'cases': []}
    keep = {(c['weight'], c['tape']): c for c in old['cases']}
    for r in results:
        if r['status'] != 'present':
            keep[r['weight'], r['tape']] = r
    manifest.write_text(json.dumps({'cohort': cohort, 'binary_source_sha256': hashlib.sha256(
        (HERE / 'weave_roots.cpp').read_bytes()).hexdigest(), 'started_utc': started,
        'finished_utc': datetime.now(timezone.utc).isoformat(), 'sizes': SIZES,
        'cases': sorted(keep.values(), key=lambda c: (c['tape'], c['weight']))}, indent=1) + '\n')
    bad = [r for r in results if r['status'] not in ('ok', 'present')]
    print(cohort, len(results), 'cases;', len(bad), 'failed')
    for r in bad:
        print(r)


if __name__ == '__main__':
    main()
