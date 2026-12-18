"""Grow the supplementary arm of SELVAGE-WALK-20261218-001: 16 new tapes at weight 3.754 (above the zero-drift weight).

usage: run_above.py <binary built from research/WEAVE-ROOTS-20261218-001/code/weave_roots.cpp>
The driver is WEAVE-ROOTS's, unchanged (it includes the archived accretion kernel unchanged); each case's rows pass the
archived validator and WEAVE-ROOTS's checks of the added fields.  Seeds: the big-endian first eight bytes of
SHA-256('SELVAGE-WALK-20261218-001|accretion|tape_XX'), XX = 00..15, a namespace disjoint from every earlier one.
Writes raw/above/w3754_tXX.jsonl.gz and raw/above_manifest.json.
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
sys.path.insert(0, str(REPO / 'research/WEAVE-ROOTS-20261218-001/code'))
import run as W  # noqa: E402  (WEAVE-ROOTS run.py: archived validate and check_added, unchanged)

TICKET = 'SELVAGE-WALK-20261218-001'
WEIGHT = 3754
TAPES = tuple(range(16))
SIZES = W.SIZES
WORKERS = 3
TIMEOUT = 600


def seed_for(tape):
    return int.from_bytes(hashlib.sha256(f'{TICKET}|accretion|tape_{tape:02d}'.encode()).digest()[:8], 'big')


def run_case(binary, tape):
    seed = seed_for(tape)
    out = STUDY / 'raw' / 'above' / f'w{WEIGHT}_t{tape:02d}.jsonl.gz'
    if out.exists():
        return {'weight': WEIGHT, 'tape': tape, 'status': 'present'}
    with tempfile.NamedTemporaryFile('r', suffix='.time') as timing:
        start = time.time()
        proc = subprocess.run(['/usr/bin/time', '-f', '%e %M', '-o', timing.name, binary, str(WEIGHT), str(seed),
                               ','.join(map(str, SIZES))], capture_output=True, timeout=TIMEOUT)
        wall = time.time() - start
        rss_kib = int(open(timing.name).read().split()[-1]) if proc.returncode == 0 else None
    if proc.returncode != 0:
        return {'weight': WEIGHT, 'tape': tape, 'status': 'error', 'stderr': proc.stderr.decode()[-500:]}
    raw = proc.stdout
    previous = previous_epochs = None
    for n, line in zip(SIZES, raw.splitlines(), strict=True):
        row = json.loads(line)
        W.validate(row, n, previous)
        W.check_added(row, n, previous_epochs)
        previous = row
        previous_epochs = (n, [[r['name'] for r in e['roots']] for e in row['epochs']])
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))
    tmp.rename(out)
    return {'weight': WEIGHT, 'tape': tape, 'seed': seed, 'status': 'ok', 'wall_seconds': round(wall, 2),
            'peak_rss_kib': rss_kib, 'raw_sha256': hashlib.sha256(raw).hexdigest(), 'raw_bytes': len(raw)}


def main():
    binary = sys.argv[1]
    started = datetime.now(timezone.utc).isoformat()
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(lambda t: run_case(binary, t), TAPES))
    (STUDY / 'raw' / 'above_manifest.json').write_text(json.dumps({
        'arm': 'above', 'weight': WEIGHT, 'binary_source_sha256': hashlib.sha256(
            (REPO / 'research/WEAVE-ROOTS-20261218-001/code/weave_roots.cpp').read_bytes()).hexdigest(),
        'binary_sha256': hashlib.sha256(Path(binary).read_bytes()).hexdigest(),
        'started_utc': started, 'finished_utc': datetime.now(timezone.utc).isoformat(), 'sizes': SIZES,
        'cases': results}, indent=1) + '\n')
    bad = [r for r in results if r['status'] not in ('ok', 'present')]
    print(len(results), 'cases;', len(bad), 'failed')
    for r in bad:
        print(r)


if __name__ == '__main__':
    main()
