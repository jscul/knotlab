"""Referee R1, claim 4 follow-up: is the credited reading of each part still in the reader's support bucket?

Black-box run of the frozen reader (growing.Growing) on B47 seed 1, W = 100, to birth 843; then read its support
buckets for both outputs of the ready write (172,176,360) (parts at births 212 and 422) and look for each part's
credited reading (from parts/), oriented to either sign. Tests the advisor's unverified explanation of the reader's
depth-one credit (the credited reading pushed out of the twelve slots by smaller supports).
"""
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/jscul/p-vs-np-contact-first')
sys.path.insert(0, str(HERE))
from rlib import load_tape, base_reading  # noqa: E402
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/reader'))
from growing import Growing  # noqa: E402  (black box)

start, births, _ = load_tape('B47', 1)
lower, upper, _ = base_reading(start, births, 100)
reader = Growing(lower, 100)
parts = {e['after_prefix']: e for e in json.loads(gzip.decompress((HERE.parent / 'parts' / 'B47_s1_W100.json.gz').read_bytes()))['closings']}
snap = {}
for i, k in enumerate(upper[:843], 1):
    reader.write(k, max(k) == reader.n)
    if i in (212, 422, 843):
        for b in (212, 422):
            if b > i:
                continue
            e = parts[b]
            out = e['free']
            for s in (0, 1):
                bucket = reader.sup[(out, s)]
                snap[f'{i}:{out}={s}'] = sorted([sorted(list(x) for x in S), sup.depth, sorted(sup.low), sorted(sup.up)]
                                                for S, sup in bucket.items())
out = {}
for b in (212, 422):
    e = parts[b]
    bit = 1 - int(e['word'][-1])
    R = {(o, int(x)) for o, x in zip(e['axes'][:-1], e['word'][:-1])}
    for s in (0, 1):
        Rs = R if s == bit else {(o, 1 - x) for o, x in R}
        for at in (b, 422, 843):
            key = f'{at}:{e["free"]}={s}'
            if key in snap:
                present = any({tuple(x) for x in S} == Rs for S, *_ in snap[key])
                sizes = sorted(len(S) for S, *_ in snap[key])
                out[key] = {'credited_reading': sorted(Rs), 'present': present, 'bucket_sizes': sizes}
print(json.dumps(out, indent=1))
(HERE / 'reader_bucket_B47_843.json').write_text(json.dumps({'check': out, 'buckets': snap}, indent=1) + '\n')
